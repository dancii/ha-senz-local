# Local control for SENZ WIFI thermostats (unofficial)

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![Release](https://img.shields.io/github/v/release/dancii/ha-senz-local)](https://github.com/dancii/ha-senz-local/releases)
[![Validate](https://github.com/dancii/ha-senz-local/actions/workflows/validate.yml/badge.svg)](https://github.com/dancii/ha-senz-local/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/github/license/dancii/ha-senz-local)](LICENSE)

A Home Assistant integration and dashboard card for the Raychem SENZ WIFI floor heating thermostat.
The thermostat talks to Home Assistant on your own network instead of the manufacturer's cloud.

> **Unofficial community project.** Not affiliated with or endorsed by Chemelex, nVent, Pentair or OJ Electronics.
> RAYCHEM and SENZ are trademarks of their respective owners, used here only to say which thermostat
> this works with.

| Compact card (phone) | Editing a program |
|---|---|
| ![Compact card](images/compact.png) | ![Editing a program as warm periods](images/program.png) |

![Large card with a graph](images/large.png)

## Why I built this

One morning my internet suddenly stopped working (it's always DNS...) and there I was, unable to control my AC. This made me take the decision to make this with the rest of the smart home stuff I have at home off the cloud.

So I (who am I kidding, Claude did 100% of the coding, I was just following orders when to press which button [insert "What is my purpose?" "You pass butter." meme here]) built this local server that replaces the cloud one.

## Read this first

- **You need a router that can redirect traffic.** The thermostat has no setting for another server, so
  the router has to catch its connection on the way out to the internet and send it to Home Assistant
  instead (destination NAT). Many simple routers can only forward ports from the internet into your
  network, which is not enough. Check that yours can redirect traffic that comes from your own network.
- **The manufacturer's app and cloud stop working for this thermostat** while the redirect is on. Remove
  the redirect and they work again.
- **Do not rely on this for frost protection or as a safety limit.** Keep the floor limits set on the
  thermostat itself. There is no warranty; see [LICENSE](LICENSE).
- **Home Assistant 2026.10.4 or newer, set to °C.** The card and the actions take temperatures in °C.
- It was developed and tested with one thermostat on firmware 1031B202. If you have another firmware,
  please [open an issue](https://github.com/dancii/ha-senz-local/issues) and say whether it works.

## How it works

```mermaid
flowchart LR
  T["SENZ thermostat"] -- "TLS, port 9533" --> R["Your router"]
  R -- "redirect (destination NAT)" --> HA["Home Assistant<br/>senz_local"]
  R -. "no longer reached" .-> C[("Manufacturer cloud")]
```

The thermostat has no setting for which server to use. It always connects to the manufacturer's cloud at
`www.pentairthermalwifi.com`, port 9533, and keeps that connection open. This integration takes the cloud's
place: it runs a small TLS server inside Home Assistant that speaks the same protocol, and your router
redirects the thermostat's connection to it.

It is not a proxy; nothing is passed on to the cloud. The thermostat reports its state about once a minute
over that connection and Home Assistant sends its commands back over the same one, so changes show up
without polling. Apart from the thermostat looking up the cloud's name in DNS, nothing goes over the
internet.

## Install

### 1. The integration

**With HACS:** HACS → ⋮ → *Custom repositories* → add `https://github.com/dancii/ha-senz-local` with type
*Integration*, then download it and restart Home Assistant. Or use this button:

[![Open this repository in HACS in your Home Assistant.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=dancii&repository=ha-senz-local&category=integration)

**By hand:** copy `custom_components/senz_local` to the `custom_components` folder next to your
`configuration.yaml` and restart Home Assistant.

### 2. Add the thermostat

*Settings → Devices & services → Add integration → SENZ WIFI Local (unofficial)*, or use this button:

[![Add the integration to your Home Assistant.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=senz_local)

Enter the serial number of the thermostat (digits only) and keep port 9533. Only the thermostat with that
serial number can connect. If you don't know the number, enter any number and do step 3. When the
thermostat connects, *Settings → System → Logs* shows *Refused a thermostat with serial number …*; delete
the integration and add it again with that number.

### 3. Redirect the thermostat in your router

First give the thermostat and Home Assistant fixed IP addresses, for example with a DHCP reservation, so
the rules below keep pointing at the right devices. Then your network has to do three things:

1. **Redirect.** When the thermostat opens a connection to port 9533 somewhere on the internet, the router
   sends it to Home Assistant instead. Routers call this destination NAT (DNAT), a NAT redirect or port
   redirection. It is not ordinary port forwarding, which lets traffic in from the internet; this rule is
   for traffic going out from your own network.
2. **Allow.** The firewall lets the thermostat reach Home Assistant on TCP port 9533.
3. **Send the answers back the same way.** This only matters if the thermostat and Home Assistant are on
   the same network. Then the router also has to replace the thermostat's address with its own (source
   NAT, often called hairpin NAT or NAT reflection). Otherwise Home Assistant answers the thermostat
   directly, the thermostat does not recognize the answer and the connection fails.

The redirect rule, in general terms:

| Setting | Value |
|---|---|
| Applies to | traffic from the **internal** network the thermostat is on |
| Protocol | TCP |
| Source | the IP address of the thermostat |
| Destination | any address, port 9533 |
| Send to | the IP address of Home Assistant, port 9533 |

- **All of this stays inside your network. Never open port 9533 to the internet.**
- The thermostat keeps its old connection until that ends. Switch it off and on to make it reconnect; it
  can take a few minutes to show up.

> [!NOTE]
> The thermostat still looks up `www.pentairthermalwifi.com` before it connects, so without internet it may
> not be able to reconnect. A local DNS server that answers for that name should solve this; it is not tested.

### 4. Add the card

Reload the page (in the Home Assistant app: close and reopen it), edit a dashboard, choose *Add card* and pick
**SENZ floor thermostat**. No dashboard resource is needed. In YAML:

```yaml
type: custom:senz-local-card
entity: climate.senz_thermostat
name: Bathroom floor    # optional
layout: auto            # optional: auto, compact or large
```

`auto` shows the compact card on screens narrower than 700 pixels and the large card on wider ones.

## What you can do

- Set the temperature, switch the heating off and on.
- Boost: a temperature for 30 minutes to 4 hours.
- Choose one of the three programs, and edit their times and temperatures for each day.
- Plan, start and end a holiday, with an optional return time.

| Entity | What it does |
|---|---|
| Climate | `auto` follows the program, `heat` holds a temperature, `off` stops heating. Presets `boost`, and `holiday` while one is on. |
| Select | Which of the three programs the thermostat follows |
| Sensor | The floor temperature, for history and statistics |

Actions for automations: `senz_local.set_temporary`, `boost`, `set_holiday`, `clear_holiday`,
`set_schedule` and `get_schedule`. Their fields are explained under *Developer tools → Actions*.

## Good to know

- While the thermostat follows its program, − and + on the card change the temperature until the next
  program event. In manual mode, during a boost or during a holiday they change that temperature instead.
  The climate entity's own temperature setting holds a temperature until you change it.
- A boost cannot start during a holiday, because the thermostat would not return to the holiday after it.
- *Turn on* only does something when the heating is off; it never ends a boost or a holiday.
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

## Troubleshooting

**The entities stay unavailable.** They are unavailable until the thermostat connects, which can take a few
minutes after the redirect is on.

- Switch the thermostat off and on, so that it drops its old connection to the cloud.
- Check the router: the destination NAT rule is on the thermostat's network with its IP address as source,
  the firewall lets the connection through, and, if the thermostat and Home Assistant are on the same
  network, the router also replaces the source address (hairpin NAT).
- Look in *Settings → System → Logs*. *Refused a thermostat with serial number …* means the serial number
  you entered is not the one the thermostat sends: delete the integration and add it again with the number
  from the log.
- Turn on debug logging (below) and switch the thermostat off and on again. *The thermostat logged in*
  means the connection works. Nothing from `senz_local` at all means the connection never reaches Home
  Assistant, so look at the router again.

**The integration keeps retrying with "Cannot listen on port 9533".** Another program on the Home
Assistant machine uses that port. Stop it, or add the thermostat with another port and redirect to that
port in the router.

**Debug logging:** *Settings → Devices & services → SENZ WIFI Local (unofficial) → ⋮ → Enable debug
logging*. When you turn it off again, Home Assistant downloads the log. You can also see it under
*Settings → System → Logs*.

## Uninstall and go back to the cloud

1. Remove the card from your dashboards.
2. Remove the destination NAT rule and switch the thermostat off and on. It connects to the cloud again and
   the manufacturer's app works as before.
3. *Settings → Devices & services → SENZ WIFI Local (unofficial) → ⋮ → Delete*.
4. Remove it in HACS, or delete `custom_components/senz_local`, and restart Home Assistant.
5. If you like, delete the certificate, `.storage/senz_local.pem`. It is kept in case you add the
   thermostat again; everything else is removed with the integration.

## Reporting a problem

[Open an issue](https://github.com/dancii/ha-senz-local/issues) and include:

- the firmware of the thermostat (on its device page in Home Assistant), your Home Assistant version and
  the version of this integration
- what you did, what you expected and what happened
- a debug log

**The log can contain the serial number of your thermostat and IP addresses. Replace them before you post
it.**

## Contributing

Reports from other thermostats and firmware are just as welcome as pull requests. Before you open a pull
request, run the tests:

```sh
pip install pytest-homeassistant-custom-component home-assistant-frontend
python -m pytest tests -o asyncio_mode=auto
```

GitHub Actions runs them on every push and pull request, together with Home Assistant's hassfest and the
HACS check. `tests/messages.json` has the form of real messages, with invented names, dates, times and
temperatures.

## Credits and license

[MIT](LICENSE). Partly based on [schluter-local](https://github.com/peskyAdmin/schluter-local) and
[python-ojmicroline-thermostat](https://github.com/robbinjanssen/python-ojmicroline-thermostat), with icons
from [Material Design Icons](https://pictogrammers.com/library/mdi/). Their licenses are in
[THIRD_PARTY_NOTICES](custom_components/senz_local/THIRD_PARTY_NOTICES). Written with the help of Claude.
