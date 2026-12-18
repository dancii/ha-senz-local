"""Home Assistant against a simulated thermostat that replays messages in the form of real ones."""
import asyncio, json, pathlib, ssl
from datetime import datetime
from unittest.mock import patch
import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError
from pytest_homeassistant_custom_component.common import MockConfigEntry
from custom_components.senz_local import protocol as p
from custom_components.senz_local.gateway import read_frame
from custom_components.senz_local.protobuf import Message, encode_field as f, encode_frame, set_field

REAL = json.loads((pathlib.Path(__file__).parent / "messages.json").read_text())
def real(name): return bytes.fromhex(REAL[name])
UPLOAD, PORT, ID = real("upload"), 19544, "climate.senz_thermostat"

@pytest.fixture(autouse=True)
def _enable(enable_custom_integrations, socket_enabled): yield

class Thermostat:
    def __init__(self): self.commands, self.answer = [], 1
    async def connect(self, serial=b"0000001"):
        c = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT); c.check_hostname = False; c.verify_mode = ssl.CERT_NONE
        c.maximum_version = ssl.TLSVersion.TLSv1_2; c.set_ciphers("AES256-SHA256:@SECLEVEL=0")
        self.r, self.w = await asyncio.open_connection("127.0.0.1", PORT, ssl=c)
        self.send(f(1, 6) + f(5, 1) + f(6, f(1, b"a@example.test") + f(2, serial)))
    def send(self, body): self.w.write(encode_frame(body))
    async def login(self, hass, upload=UPLOAD):
        await self.connect()
        hello = await read_frame(self.r)
        cloud = Message.parse(real("greeting"))
        assert [x.number for x in hello.fields] == [x.number for x in cloud.fields] and hello.varint(1) == 6
        for body in (real("about"), upload):
            self.send(body); ack = await read_frame(self.r)
            assert (ack.varint(1), ack.varint(3)) == (Message.parse(body).varint(1), 1)
        self.task = asyncio.create_task(self.run()); await hass.async_block_till_done()
    async def run(self):
        while True:
            m = await read_frame(self.r)
            if 3 not in m: self.commands.append(m); self.send(f(1, m.varint(1)) + f(3, self.answer))
    async def close(self):
        if hasattr(self, "task"): self.task.cancel()
        self.w.close()

async def until(hass, check):
    for _ in range(200):
        await hass.async_block_till_done()
        if check(): return
        await asyncio.sleep(0.01)
    raise AssertionError("did not happen in time")

@pytest.fixture
async def entry(hass, tmp_path):
    hass.config.config_dir = str(tmp_path); (tmp_path / ".storage").mkdir()
    await hass.config.async_set_time_zone("Europe/Stockholm")
    e = MockConfigEntry(domain="senz_local", data={"serial": "0000001", "port": PORT}); e.add_to_hass(hass)
    assert await hass.config_entries.async_setup(e.entry_id); await hass.async_block_till_done()
    yield e
    if e.state is ConfigEntryState.LOADED: assert await hass.config_entries.async_unload(e.entry_id)

@pytest.fixture
async def device(hass, entry):
    t = Thermostat(); await t.login(hass); yield t; await t.close()

def call(hass, service, domain="climate", **data):
    return hass.services.async_call(domain, service, {"entity_id": ID, **data}, blocking=True)
def at(hour, minute, day=15):
    from zoneinfo import ZoneInfo
    return patch("custom_components.senz_local.climate.dt_util.now", return_value=datetime(2026, 1, day, hour, minute, tzinfo=ZoneInfo("Europe/Stockholm")))

async def test_states_and_reconnect(hass, entry, device):
    s = hass.states.get(ID); assert s.state == "auto" and s.attributes["program"] == 3
    assert s.attributes["current_temperature"] == 20.4 and s.attributes["hvac_action"] == "idle"
    assert (s.attributes["min_temp"], s.attributes["max_temp"]) == (5, 35)
    assert hass.states.get("sensor.senz_thermostat_floor_temperature").state == "20.42"
    from homeassistant.helpers import device_registry as dr
    assert [d.sw_version for d in dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)] == ["1031B202"]
    pem = pathlib.Path(hass.config.path(".storage/senz_local.pem")); assert pem.stat().st_mode & 0o777 == 0o600
    await device.close(); await until(hass, lambda: hass.states.get(ID).state == "unavailable")
    again = Thermostat(); await again.login(hass); await until(hass, lambda: hass.states.get(ID).state == "auto"); await again.close()

async def test_target_follows_program(hass, entry, device):
    gw = entry.runtime_data
    for when, want in ((at(13, 0), 19), (at(17, 0), 22.5), (at(21, 59), 22.5), (at(22, 0), 19)):
        with when: gw._notify(); assert hass.states.get(ID).attributes["temperature"] == want
    with at(16, 50):
        device.send(f(1, 9) + f(5, 1) + f(15, f(1, 2000) + f(2, 1) + f(5, 1) + f(6, 0)))
        await until(hass, lambda: hass.states.get(ID).attributes["hvac_action"] == "preheating")
        assert hass.states.get(ID).attributes["temperature"] == 22.5

async def test_manual_and_auto(hass, entry, device):
    await call(hass, "set_temperature", temperature=21)
    m, cloud = device.commands[-1], Message.parse(real("manual_21"))
    assert [x.number for x in m.fields] == [x.number for x in cloud.fields] == [1, 5, 9]
    ours, theirs = m.message(9), cloud.message(9)
    for n in (2, 6): assert ours.varint(n) == theirs.varint(n)
    assert ours.data(5) == theirs.data(5), "same manual setpoint bytes as the cloud's 21 °C"
    s = hass.states.get(ID); assert s.state == "heat" and s.attributes["temperature"] == 21
    await call(hass, "set_hvac_mode", hvac_mode="auto")
    assert (device.commands[-1].message(9).varint(2), device.commands[-1].message(9).varint(6)) == (1, 1)
    assert hass.states.get(ID).state == "auto"
    device.answer = 2
    with pytest.raises(HomeAssistantError, match="refused"): await call(hass, "set_temperature", temperature=22)
    assert hass.states.get(ID).state == "auto"

async def test_schedule(hass, entry, device):
    get = lambda: hass.services.async_call("senz_local", "get_schedule", {"entity_id": ID}, blocking=True, return_response=True)
    before = (await get())[ID]; assert before["selected_program"] == 3
    assert before["programs"]["3"]["thu"] == [{"time": "00:00", "temperature": 19}, {"time": "17:00", "temperature": 22.5}, {"time": "22:00", "temperature": 19}]
    # The same edit as the cloud's: 09:15-17:00 on every day of program 2.
    events = [{"time": "00:00", "temperature": 17}, {"time": "09:15", "temperature": 22}, {"time": "17:00", "temperature": 17}]
    await call(hass, "set_schedule", "senz_local", program=2, days=["mon", "tue", "wed", "thu", "fri", "sat", "sun"], events=events)
    ours, theirs = device.commands[-1].message(8), Message.parse(real("program_edit")).message(8)
    assert ours.data(2) == theirs.data(2), "byte for byte the program the cloud sent"
    assert ours.varint(4) == theirs.varint(4) == 2
    after = (await get())[ID]["programs"]
    assert after["2"]["sun"] == events and after["1"] == before["programs"]["1"] and after["3"] == before["programs"]["3"]
    n = len(device.commands)
    for bad in ([{"time": "01:00", "temperature": 16}], [{"time": "00:00", "temperature": 50}], [events[0], events[2], events[1]]):
        with pytest.raises(HomeAssistantError): await call(hass, "set_schedule", "senz_local", program=2, days=["mon"], events=bad)
    assert len(device.commands) == n

async def test_strangers_and_garbage(hass, entry, device):
    other = Thermostat(); await other.connect(b"999"); assert await other.r.read() == b""; await other.close()
    c = ssl._create_unverified_context(); c.set_ciphers("AES256-SHA256:@SECLEVEL=0"); c.maximum_version = ssl.TLSVersion.TLSv1_2
    r, w = await asyncio.open_connection("127.0.0.1", PORT, ssl=c); w.write(b"GET / HTTP/1.1\r\n\r\n"); assert await r.read() == b""; w.close()
    assert hass.states.get(ID).state == "auto"

async def test_setup_form(hass, entry):
    start = lambda d: hass.config_entries.flow.async_init("senz_local", context={"source": "user"}, data=d)
    assert (await start({"serial": "abc", "port": 9533}))["errors"] == {"serial": "invalid_serial"}
    assert (await start({"serial": "5", "port": PORT}))["type"] == "abort"
    with patch("custom_components.senz_local.async_setup_entry", return_value=True):
        assert (await start({"serial": " 77 ", "port": 19999}))["data"] == {"serial": "77", "port": 19999}

async def test_select_program(hass, entry, device):
    sel = "select.senz_thermostat_program"; assert hass.states.get(sel).state == "Program 3"
    before = p.read_program(p.program(entry.runtime_data.schedule, 0))
    cloud = [Message.parse(bytes.fromhex(h)) for h in REAL["select"]]
    for theirs, option in zip(cloud, ("Program 1", "Program 3")):
        await hass.services.async_call("select", "select_option", {"entity_id": sel, "option": option}, blocking=True)
        ours = device.commands[-1]; assert [x.number for x in ours.fields] == [x.number for x in theirs.fields] == [1, 5, 8]
        a, b = ours.data(8), theirs.data(8)
        assert [x.number for x in Message.parse(a).fields] == [x.number for x in Message.parse(b).fields] == [1, 2, 2, 2, 4]
        assert p.selected_program(a) == p.selected_program(b) == int(option[-1]) - 1
        for i in (0, 2): assert p.read_program(p.program(a, i)) == p.read_program(p.program(b, i)), "same events as the cloud sends"
        assert hass.states.get(sel).state == option and hass.states.get(ID).attributes["program"] == int(option[-1])
    assert p.read_program(p.program(entry.runtime_data.schedule, 0)) == before

def flat(m, skip=()):
    """The fields of a state that the cloud's command and ours have to share."""
    out = {}
    def walk(message, path):
        for x in message.fields:
            key = f"{path}{x.number}"
            if key in ("3", "4", "5", "7", "8", "9", "3.2", "3.3"): walk(Message.parse(x.value), key + ".")
            else: out[key] = x.value
    walk(m, "")
    # 1 is the time; the cloud leaves out or the thermostat omits the others when they are off.
    return {k: v for k, v in out.items() if k not in {"1", "7.2", "8.1", "9.1", *skip}}
def same(device, name, skip=()):
    assert flat(device.commands[-1].message(9), skip) == flat(Message.parse(real(name)).message(9), skip), name
def own(hass, service, **data): return call(hass, service, "senz_local", **data)
NO_DATES = ("3.2.1", "3.2.2", "3.2.3", "3.3.1", "3.3.2", "3.3.3", "3.4")

async def start_from_recording(hass, device, state):
    """Give the simulated thermostat the state it had when it was recorded."""
    device.send(f(1, 50) + f(5, 1) + f(9, Message.parse(real(state)).data(9))); await hass.async_block_till_done(); await asyncio.sleep(0.05); await hass.async_block_till_done()

async def test_boost_and_off_like_the_cloud(hass, entry, device):
    await start_from_recording(hass, device, "wall_holiday_off")
    assert hass.states.get(ID).state == "auto" and hass.states.get(ID).attributes["preset_mode"] == "none"
    now = p.device_time()
    await own(hass, "boost", temperature=24)
    same(device, "boost_24", ("4.2", *NO_DATES)); end = device.commands[-1].message(9).message(4).varint(2)
    assert 7200 <= end - now <= 7205, "two hours, as set on the thermostat"
    a = hass.states.get(ID); assert a.state == "auto" and a.attributes["preset_mode"] == "boost" and a.attributes["temperature"] == 24
    await call(hass, "set_temperature", temperature=25)
    hold = device.commands[-1].message(9).message(4); assert (hold.varint(1), hold.varint(2)) == (5000, end), "same end"
    await call(hass, "set_preset_mode", preset_mode="none"); assert device.commands[-1].message(9).varint(2) == 1
    await own(hass, "boost", temperature=24, minutes=30)
    await call(hass, "turn_off"); same(device, "off", ("4.2", *NO_DATES))
    a = hass.states.get(ID); assert a.state == "off" and a.attributes["hvac_action"] == "off" and a.attributes["temperature"] is None
    await call(hass, "turn_on"); assert hass.states.get(ID).state == "auto"

async def test_boost_returns_to_manual(hass, entry, device):
    await call(hass, "set_temperature", temperature=21); await call(hass, "set_preset_mode", preset_mode="boost")
    assert hass.states.get(ID).state == "heat" and hass.states.get(ID).attributes["temperature"] == 27
    await call(hass, "set_preset_mode", preset_mode="none")
    a = hass.states.get(ID); assert a.state == "heat" and a.attributes["temperature"] == 21 and a.attributes["preset_mode"] == "none"

async def test_holiday_like_the_cloud(hass, entry, device):
    await start_from_recording(hass, device, "wall_boost"); await call(hass, "set_hvac_mode", hvac_mode="auto")
    with at(14, 33):
        await own(hass, "set_holiday", first_day="2026-01-15", last_day="2026-01-18", temperature=12); same(device, "holiday_now", ("4.2",))
        a = hass.states.get(ID); assert a.state == "auto" and a.attributes["preset_mode"] == "holiday" and a.attributes["temperature"] == 12
        assert (a.attributes["holiday_first_day"], a.attributes["holiday_last_day"]) == ("2026-01-15", "2026-01-18")
        with pytest.raises(HomeAssistantError): await call(hass, "set_temperature", temperature=22)
        await own(hass, "set_holiday", first_day="2026-01-20", last_day="2026-01-25", temperature=13); same(device, "holiday_planned", ("4.2",))
        a = hass.states.get(ID); assert a.attributes["preset_mode"] == "none" and a.attributes["holiday_first_day"] == "2026-01-20"
        await call(hass, "set_temperature", temperature=21)
        assert hass.states.get(ID).attributes["holiday_first_day"] == "2026-01-20", "a planned holiday survives a manual change"
        await call(hass, "set_hvac_mode", hvac_mode="auto")
        await own(hass, "clear_holiday"); same(device, "holiday_dropped", ("4.2", "5.1"))  # 5.1: the 21 °C above
        assert hass.states.get(ID).attributes["holiday_first_day"] is None
        n = len(device.commands)
        for bad in (("2026-01-18", "2026-01-17", 12), ("2026-01-02", "2026-01-14", 12), ("2026-01-18", "2026-01-19", 2)):
            with pytest.raises(HomeAssistantError): await own(hass, "set_holiday", first_day=bad[0], last_day=bad[1], temperature=bad[2])
        assert len(device.commands) == n

async def test_changes_at_the_thermostat(hass, entry, device):
    await start_from_recording(hass, device, "wall_boost"); assert hass.states.get(ID).attributes["preset_mode"] == "boost"
    await start_from_recording(hass, device, "wall_holiday"); a = hass.states.get(ID)
    assert a.attributes["preset_mode"] == "holiday" and a.attributes["temperature"] == 8 and a.attributes["holiday_last_day"] == "2026-01-18"
    await call(hass, "set_preset_mode", preset_mode="none")
    same(device, "wall_holiday_off", NO_DATES); assert hass.states.get(ID).attributes["preset_mode"] == "none"

async def test_turn_on_keeps_boost_and_holiday(hass, entry, device):
    await start_from_recording(hass, device, "wall_boost"); n = len(device.commands)
    await call(hass, "turn_on"); assert len(device.commands) == n and hass.states.get(ID).attributes["preset_mode"] == "boost"
    await start_from_recording(hass, device, "wall_holiday"); a = hass.states.get(ID)
    assert a.attributes["preset_modes"] == ["none", "boost", "holiday"]
    await call(hass, "turn_on"); assert len(device.commands) == n and hass.states.get(ID).attributes["preset_mode"] == "holiday"
    with pytest.raises(HomeAssistantError, match="holiday"): await own(hass, "boost", temperature=24)
    with pytest.raises(HomeAssistantError, match="holiday"): await call(hass, "set_preset_mode", preset_mode="boost")
    assert len(device.commands) == n
    await call(hass, "set_preset_mode", preset_mode="none"); assert hass.states.get(ID).attributes["preset_modes"] == ["none", "boost"]

async def test_schedule_with_one_program(hass, entry, device):
    gw = entry.runtime_data; before = {i: p.read_program(p.program(gw.schedule, i)) for i in range(3)}
    # A schedule with only program 2 in it, now selected: the other two must stay known.
    device.send(f(1, 51) + f(5, 1) + f(8, f(1, p.device_time()) + f(2, p.program(gw.schedule, 1)) + f(4, 1)))
    await until(hass, lambda: hass.states.get("select.senz_thermostat_program").state == "Program 2")
    assert {i: p.read_program(p.program(gw.schedule, i)) for i in range(3)} == before
    assert hass.states.get(ID).state == "auto" and hass.states.get(ID).attributes["program"] == 2

async def test_temporary_change(hass, entry, device):
    with at(13, 8): await own(hass, "set_temporary", temperature=21)
    held = device.commands[-1].message(9); hold = held.message(4)
    # As the thermostat reported it itself after a change on its display: until 17:00, kind 2.
    want = int((datetime(2026, 1, 15, 16, tzinfo=p.UTC) - p.EPOCH).total_seconds())
    assert (held.varint(2), held.varint(6)) == (2, 1) and (hold.varint(1), hold.varint(2), hold.varint(3)) == (4200, want, 2)
    before = Message.parse(UPLOAD).message(9).message(4); assert hold.varint(6) == before.varint(6), "the boost temperature stays"
    a = hass.states.get(ID); assert a.state == "auto" and a.attributes["temporary_change"] and a.attributes["temperature"] == 21
    assert a.attributes["preset_mode"] == "none" and a.attributes["temporary_until"] == "2026-01-15T17:00:00+01:00"
    await call(hass, "set_hvac_mode", hvac_mode="auto"); assert not hass.states.get(ID).attributes["temporary_change"]
    with at(22, 30): await own(hass, "set_temporary", temperature=21)
    assert hass.states.get(ID).attributes["temporary_until"].startswith("2026-01-16T"), "the next change is tomorrow"
    await call(hass, "set_hvac_mode", hvac_mode="auto")
    device.send(f(1, 9) + f(5, 1) + f(15, f(1, 2000) + f(2, 1) + f(5, 1) + f(6, 0)))
    await until(hass, lambda: hass.states.get(ID).attributes["hvac_action"] == "preheating")
    with at(16, 50): await own(hass, "set_temporary", temperature=24)
    assert hass.states.get(ID).attributes["temporary_until"] == "2026-01-15T22:00:00+01:00", "past the event it already heats for"
    await call(hass, "set_temperature", temperature=21); n = len(device.commands)
    with at(13, 8), pytest.raises(HomeAssistantError, match="program"): await own(hass, "set_temporary", temperature=22)
    assert len(device.commands) == n and hass.states.get(ID).state == "heat"

async def test_program_with_one_temperature(hass, entry, device):
    await own(hass, "set_schedule", program=3, days=p_days(), events=[{"time": "00:00", "temperature": 20}])
    n = len(device.commands)
    with pytest.raises(HomeAssistantError, match="one temperature"): await own(hass, "set_temporary", temperature=22)
    assert len(device.commands) == n
def p_days(): return ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]

async def test_return_time(hass, entry, device, hass_storage):
    gw = entry.runtime_data; attr = lambda: hass.states.get(ID).attributes
    async def minute():
        gw._notify(); await hass.async_block_till_done(); await asyncio.sleep(0.05); await hass.async_block_till_done()
    with at(14, 33):
        with pytest.raises(HomeAssistantError, match="passed"): await own(hass, "set_holiday", first_day="2026-01-15", last_day="2026-01-15", temperature=12, return_time="14:00")
        await own(hass, "set_holiday", first_day="2026-01-15", last_day="2026-01-18", temperature=12, return_time="16:00")
        await hass.async_block_till_done()
        assert attr()["holiday_return_time"] == "16:00" and hass_storage["senz_local.0000001"]["data"]["time"] == "16:00:00"
    n = len(device.commands)
    for day, hour, m in ((15, 16, 1), (18, 15, 59)):
        with at(hour, m, day): await minute()
    assert len(device.commands) == n and attr()["preset_mode"] == "holiday"
    # It also counts after a restart of Home Assistant, and while the thermostat refuses.
    assert await hass.config_entries.async_reload(entry.entry_id); await hass.async_block_till_done(); gw = entry.runtime_data
    again = Thermostat(); again.answer = 2; holiday = device.commands[-1].data(9)
    with at(15, 0, 18):
        await again.login(hass, set_field(UPLOAD, 9, holiday)); await until(hass, lambda: attr().get("preset_mode") == "holiday")
        assert attr()["holiday_return_time"] == "16:00"
    with at(16, 0, 18): await minute()
    assert len(again.commands) == 1 and attr()["preset_mode"] == "holiday"
    again.answer = 1
    with at(16, 1, 18): await minute(); await minute()
    assert len(again.commands) == 2 and attr()["preset_mode"] == "none" and attr()["holiday_return_time"] is None
    assert again.commands[-1].message(9).message(3).varint(1) == 0 and hass_storage["senz_local.0000001"]["data"] == {}
    # Another holiday, or none, drops the time.
    with at(14, 33):
        await own(hass, "set_holiday", first_day="2026-01-15", last_day="2026-01-18", temperature=12, return_time="16:00")
        await own(hass, "set_holiday", first_day="2026-01-15", last_day="2026-01-18", temperature=13); assert attr()["holiday_return_time"] is None
        await own(hass, "set_holiday", first_day="2026-01-15", last_day="2026-01-18", temperature=12, return_time="16:00")
        await own(hass, "clear_holiday"); assert attr()["holiday_return_time"] is None
    await again.close()

async def test_card(hass, entry, device, hass_client_no_auth):
    from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL
    url = next(u for u in hass.data[DATA_EXTRA_MODULE_URL].urls if "senz" in u)
    answer = await (await hass_client_no_auth()).get(url); assert answer.status == 200 and "javascript" in answer.headers["Content-Type"]
    assert "senz-local-card" in await answer.text()
    a = hass.states.get(ID).attributes; assert a["boost_temperature"] == 27 and a["boost_minutes"] > 0
    one = a["schedule_id"]; await own(hass, "set_schedule", program=1, days=["sun"], events=[{"time": "00:00", "temperature": 19.5}])
    two = hass.states.get(ID).attributes["schedule_id"]; assert one != two
    await hass.services.async_call("select", "select_option", {"entity_id": "select.senz_thermostat_program", "option": "Program 1"}, blocking=True)
    assert hass.states.get(ID).attributes["schedule_id"] == two, "another program is not another schedule"
