# Local control for SENZ WIFI thermostats (unofficial)

A Home Assistant integration and dashboard card for the Raychem SENZ WIFI floor heating thermostat.
The thermostat talks to Home Assistant on your own network instead of to the manufacturer's cloud.

> **Unofficial community project.** Not affiliated with or endorsed by Chemelex, nVent or OJ Electronics.
> RAYCHEM and SENZ are trademarks of their respective owners, used here only to say which thermostat
> this works with.

## Why I built this

One morning my internet suddenly stopped working (it's always DNS...) and there I was, unable to control my AC. This made me take the decision to make this with the rest of the smart home stuff I have at home off the cloud.

So I (who am I kidding, Claude did 100% of the coding, I was just following orders when to press which button [Insert "What is my purpose? You pass butter meme]) built this local server that replaces the cloud one.

| Phone | Editing a program |
|---|---|
| ![Compact card](images/compact.png) | ![Editing a program as warm periods](images/program.png) |

![Large card with a graph](images/large.png)

## Read this first

- **You need a router that can redirect traffic.** The thermostat has no setting for another server, so
  the router has to send its connection to Home Assistant (destination NAT). OPNsense, pfSense, OpenWrt,
  UniFi and MikroTik class routers can do this; many routers from internet providers cannot.
- **The manufacturer's app and cloud stop working for this thermostat** while the redirect is on. Remove
  the redirect and they work again.
- **Do not rely on this for frost protection or as a safety limit.** Keep the floor limits set on the
  thermostat itself. There is no warranty, see [LICENSE](LICENSE).
- It was developed and tested with one thermostat, firmware 1031B202, and Home Assistant 2026.10.4. If
  you have another firmware, please tell whether it works.

## Install

### 1. The integration

**With HACS:** HACS → ⋮ → *Custom repositories* → add `https://github.com/dancii/ha-senz-local` with type
*Integration*, then download it and restart Home Assistant.

**By hand:** copy `custom_components/senz_local` to the `custom_components` folder next to your
`configuration.yaml` and restart Home Assistant.

### 2. Add the thermostat

*Settings → Devices & services → Add integration → SENZ WIFI Local (unofficial)*. Enter the serial number
of the thermostat and keep port 9533. Only a thermostat with that serial number is let in.

### 3. Redirect the thermostat in your router

Give the thermostat and Home Assistant fixed IP addresses. Then add one destination NAT rule. In OPNsense
this is under *Firewall → NAT*; other routers call it DNAT or port redirection.

| Field | Value |
|---|---|
| Interface | the **internal** network the thermostat is on |
| Protocol | TCP |
| Source | the IP address of the thermostat |
| Destination | any, port 9533 |
| Redirect to | the IP address of Home Assistant, port 9533 |

- **This rule stays inside your network. Never open port 9533 to the internet.**
- The firewall also has to allow the thermostat to reach Home Assistant on port 9533.
- If both are on the **same** network, also let the router replace the source address (source NAT or
  "hairpin NAT"). Otherwise the answers do not pass the router and the connection fails.
- The thermostat keeps its old connection until that ends. Switch it off and on to make it reconnect; it
  can take a few minutes to show up.

The thermostat still looks up `www.pentairthermalwifi.com` before it connects, so without internet it may
not be able to reconnect. A local DNS server that answers for that name should solve this; it is not tested.

### 4. Add the card

Reload the page (in the app: close and open it), edit a dashboard, choose *Add card* and pick
**SENZ floor thermostat**. No dashboard resource is needed. In YAML:

```yaml
type: custom:senz-local-card
entity: climate.senz_thermostat
name: Bathroom floor    # optional
layout: auto            # optional: auto, compact or large
```

`auto` shows the compact card below 700 pixels of screen width and the large one from there.

## What you can do

- Set the temperature, switch the heating off and on.
- Boost: a temperature for 30 minutes to 4 hours.
- Choose one of the three programs, and edit their times and temperatures for each day.
- Plan, start and end a holiday, with an optional return time.

| Entity | |
|---|---|
| Climate | `auto` follows the program, `heat` holds a temperature, `off` stops heating. Presets `boost` and, while one is on, `holiday`. |
| Select | the program |
| Sensor | the floor temperature |

Actions for automations: `senz_local.set_temporary`, `boost`, `set_holiday`, `clear_holiday`,
`set_schedule` and `get_schedule`. Their fields are explained under *Developer tools → Actions*.

## Good to know

- − and + on the card change the temperature until the next program event. The climate entity itself holds
  a temperature until you change it.
- The thermostat only knows whole holiday days. Home Assistant ends the holiday at the return time; if it
  is not running then, the thermostat should end it after the last day.
- Changing a program while the thermostat holds a manual temperature can make it return to its program.
- Not confirmed yet: that a planned holiday starts by itself, and that a program chosen on the thermostat
  itself shows up before it reconnects.

## Certificate and security

You do not have to set up a certificate. The thermostat only talks over an encrypted connection (TLS 1.2), so
the integration makes its own self-signed certificate at the first start and keeps it in
`.storage/senz_local.pem`. Every installation has its own.

The thermostat does not check who issued the certificate, which is what makes local control possible. It also
means that it cannot tell who it is talking to, so keep it on a network you trust, or on one of its own. The
integration only lets in the serial number you entered; that is a filter, not a password. If a firmware update
ever starts to check the certificate, this integration stops working.

## Develop

```sh
pip install pytest-homeassistant-custom-component home-assistant-frontend
python -m pytest tests -o asyncio_mode=auto
```

`tests/messages.json` has the form of real messages, with invented names, dates, times and temperatures.

## Credits and license

[MIT](LICENSE). Partly based on [schluter-local](https://github.com/peskyAdmin/schluter-local) and
[python-ojmicroline-thermostat](https://github.com/robbinjanssen/python-ojmicroline-thermostat), with icons
from [Material Design Icons](https://pictogrammers.com/library/mdi/). Their licenses are in
[THIRD_PARTY_NOTICES](custom_components/senz_local/THIRD_PARTY_NOTICES). Written with the help of Claude.
