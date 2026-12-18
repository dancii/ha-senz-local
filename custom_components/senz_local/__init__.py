"""Local control of a Raychem SENZ WIFI thermostat, without its cloud.

Partly based on peskyAdmin/schluter-local and
robbinjanssen/python-ojmicroline-thermostat (both MIT), see
THIRD_PARTY_NOTICES in this folder.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
import hashlib
import os
from pathlib import Path
import ssl

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PORT, EVENT_HOMEASSISTANT_STOP, Platform
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import config_validation as cv, device_registry as dr
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType

from .const import CONF_SERIAL, DOMAIN
from .gateway import SenzGateway, server_context

PLATFORMS = [Platform.CLIMATE, Platform.SELECT, Platform.SENSOR]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

CARD = Path(__file__).parent / "senz-local-card.js"
CARD_URL = f"/{DOMAIN}/{CARD.name}"

type SenzConfigEntry = ConfigEntry[SenzGateway]


def _context(path: Path) -> ssl.SSLContext:
    """Return the TLS settings; the first time, make a certificate.

    The thermostat accepts any certificate, so a self-signed one will do.
    """
    if not path.exists():
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "senz-local")])
        now = datetime.now(tz=UTC)
        certificate = (
            x509.CertificateBuilder()
            .subject_name(name)
            .issuer_name(name)
            .public_key(key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(days=1))
            .not_valid_after(now + timedelta(days=36500))
            .sign(key, hashes.SHA256())
        )
        pem = key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.TraditionalOpenSSL,
            serialization.NoEncryption(),
        ) + certificate.public_bytes(serialization.Encoding.PEM)
        new = path.with_suffix(".new")
        new.unlink(missing_ok=True)
        with os.fdopen(os.open(new, os.O_WRONLY | os.O_CREAT, 0o600), "wb") as file:
            file.write(pem)
        new.replace(path)
    return server_context(str(path))


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Offer the dashboard card, so that no resource has to be added."""
    content = await hass.async_add_executor_job(CARD.read_bytes)
    await hass.http.async_register_static_paths(
        [StaticPathConfig(CARD_URL, str(CARD), cache_headers=True)]
    )
    # Browsers keep the file; another content gets another address.
    add_extra_js_url(hass, f"{CARD_URL}?v={hashlib.sha256(content).hexdigest()[:12]}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: SenzConfigEntry) -> bool:
    """Start listening for the thermostat."""
    path = Path(hass.config.path(".storage", "senz_local.pem"))
    context = await hass.async_add_executor_job(_context, path)
    gateway = SenzGateway(context, entry.data[CONF_SERIAL], entry.data[CONF_PORT])
    try:
        await gateway.start()
    except OSError as error:
        raise ConfigEntryNotReady(
            f"Cannot listen on port {entry.data[CONF_PORT]}: {error}"
        ) from error
    entry.runtime_data = gateway
    # Also runs when the setup below fails, so the port is free for a retry.
    entry.async_on_unload(gateway.stop)

    async def stop(_: Event) -> None:
        await gateway.stop()

    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, stop))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    devices = dr.async_get(hass)

    @callback
    def show_firmware() -> None:
        # The thermostat tells its firmware only after it has connected.
        if not (firmware := gateway.state.firmware):
            return
        for device in dr.async_entries_for_config_entry(devices, entry.entry_id):
            if device.sw_version != firmware:
                devices.async_update_device(device.id, sw_version=firmware)

    entry.async_on_unload(gateway.listen(show_firmware))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: SenzConfigEntry) -> bool:
    """Stop listening; the gateway stops with the other unload callbacks."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: SenzConfigEntry) -> None:
    """Forget the return time of a holiday; the certificate stays for others."""
    await Store(hass, 1, f"{DOMAIN}.{entry.data[CONF_SERIAL]}").async_remove()
