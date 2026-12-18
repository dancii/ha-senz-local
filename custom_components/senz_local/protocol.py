"""What a SENZ WIFI thermostat says and expects on port 9533.

Seen on firmware 1031B202. It is the protobuf protocol of OJ Microline's WG4
series with other contents. Hold setpoints and limits are in 1/200 °C, schedule
events and the floor temperature in 1/100 °C.

Partly based on peskyAdmin/schluter-local and
robbinjanssen/python-ojmicroline-thermostat (both MIT), see
THIRD_PARTY_NOTICES in this folder.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from typing import NamedTuple

from .protobuf import Message, encode_field, encode_frame, set_field, set_repeated

MODE_SCHEDULE = 1
MODE_TEMPORARY = 2
MODE_MANUAL = 3
MODE_HOLIDAY = 4
# What the cloud sends to switch the heating off.
MODE_OFF = 5
# From python-ojmicroline-thermostat; never seen here, so it is only read.
MODE_FROST = 6
HOLD_BOOST = 1
HOLD_UNTIL_EVENT = 2

SLOTS = 7
EPOCH = datetime(2000, 1, 1, tzinfo=UTC)
# Until the thermostat has told its own limits.
DEFAULT_MIN, DEFAULT_MAX = 5.0, 35.0


class Event(NamedTuple):
    """An event of a day: minutes since midnight and a temperature in °C."""

    minute: int
    temperature: float


def device_time() -> int:
    """Return now the way the thermostat counts: seconds since 2000, UTC."""
    return int((datetime.now(tz=UTC) - EPOCH).total_seconds())


def login_serial(message: Message) -> str | None:
    """Return the serial number of a login; None for another message."""
    login = message.message(6)
    serial = None if login is None else login.data(2)
    return None if serial is None else serial.decode(errors="replace")


def greeting(sequence: int) -> bytes:
    """Answer a login like the cloud does."""
    return encode_frame(
        encode_field(1, sequence)
        + encode_field(3, 1)
        + encode_field(4, 1)
        + encode_field(12, encode_field(1, device_time()))
        + encode_field(18, 1)
    )


def acknowledgement(sequence: int) -> bytes:
    """Acknowledge a message of the thermostat."""
    return encode_frame(encode_field(1, sequence) + encode_field(3, 1))


def primary_mode(held: bytes) -> int:
    """Return the mode that counts again after a boost or holiday (9.6)."""
    return MODE_MANUAL if Message.parse(held).varint(6) == 0 else MODE_SCHEDULE


def changed_state(held: bytes, mode: int, temperature: float | None = None) -> bytes:
    """Return the thermostat's own state with a new mode and manual setpoint."""
    old = Message.parse(held)
    state = set_field(set_field(held, 1, device_time()), 2, mode)
    if mode == MODE_MANUAL and temperature is not None:
        state = set_field(
            state, 5, set_field(old.data(5) or b"", 1, round(temperature * 200))
        )
    if mode in (MODE_SCHEDULE, MODE_MANUAL):
        state = set_field(state, 6, 1 if mode == MODE_SCHEDULE else 0)
    if old.varint(2) == MODE_HOLIDAY and mode != MODE_HOLIDAY:
        # Seen at the thermostat: ending a holiday also switches it off in 9.3.
        state = set_field(state, 3, set_field(old.data(3) or b"", 1, 0))
    return state


def boost_state(held: bytes, temperature: float, until: int) -> bytes:
    """Return the state for a boost until a moment in device time."""
    hold = Message.parse(held).data(4) or b""
    # 9.4.3 tells a boost (1) from a change until the next event (2); 9.4.6
    # keeps the temperature for the next boost.
    for number, value in (
        (1, round(temperature * 200)),
        (2, until),
        (3, HOLD_BOOST),
        (6, round(temperature * 200)),
    ):
        hold = set_field(hold, number, value)
    return set_field(changed_state(held, MODE_TEMPORARY), 4, hold)


def temporary_state(held: bytes, temperature: float, until: int) -> bytes:
    """Return the state for a change until the next event of the program.

    The thermostat reports this after a change on its own display; the cloud was
    never seen to command it.
    """
    hold = Message.parse(held).data(4) or b""
    for number, value in (
        (1, round(temperature * 200)),
        (2, until),
        (3, HOLD_UNTIL_EVENT),
    ):
        hold = set_field(hold, number, value)
    return set_field(changed_state(held, MODE_TEMPORARY), 4, hold)


def _encode_date(day: date) -> bytes:
    return encode_field(1, day.year) + encode_field(2, day.month) + encode_field(3, day.day)


def read_date(value: Message | None) -> date | None:
    """Return a date; None if it is not there or not a date."""
    if value is None:
        return None
    try:
        return date(value.varint(1) or 0, value.varint(2) or 0, value.varint(3) or 0)
    except ValueError:
        return None


def holiday_state(
    held: bytes, first: date, last: date, temperature: float, today: date
) -> bytes:
    """Return the state for a holiday, which starts now or is planned."""
    if first <= today:
        mode = MODE_HOLIDAY
    else:
        mode = Message.parse(held).varint(2) or MODE_SCHEDULE
        if mode == MODE_HOLIDAY:
            mode = primary_mode(held)
    holiday = (
        encode_field(1, 1)
        + encode_field(2, _encode_date(first))
        # The thermostat stores the day after the last one.
        + encode_field(3, _encode_date(last + timedelta(days=1)))
        + encode_field(4, round(temperature * 200))
    )
    return set_field(changed_state(held, mode), 3, holiday)


def no_holiday_state(held: bytes) -> bytes:
    """Return the state without a holiday, also one that is still planned."""
    old = Message.parse(held)
    mode = old.varint(2) or MODE_SCHEDULE
    state = changed_state(held, primary_mode(held) if mode == MODE_HOLIDAY else mode)
    return set_field(state, 3, set_field(old.data(3) or b"", 1, 0))


def state_command(sequence: int, state: bytes) -> bytes:
    """Command a state. Without a schedule: one can end manual mode."""
    return encode_frame(
        encode_field(1, sequence) + encode_field(5, 1) + encode_field(9, state)
    )


def program_command(sequence: int, program: bytes, selected: int) -> bytes:
    """Command one changed program, next to the index of the selected one."""
    schedule = (
        encode_field(1, device_time())
        + encode_field(2, program)
        + encode_field(4, selected)
    )
    return encode_frame(
        encode_field(1, sequence) + encode_field(5, 1) + encode_field(8, schedule)
    )


def selection_command(sequence: int, schedule: bytes) -> bytes:
    """Command a whole schedule; seen from the cloud to select a program."""
    return encode_frame(
        encode_field(1, sequence) + encode_field(5, 1) + encode_field(8, schedule)
    )


def with_selected(schedule: bytes, index: int) -> bytes:
    """Return the thermostat's own schedule with another program selected."""
    program(schedule, index)
    return set_field(set_field(schedule, 1, device_time()), 4, index)


def _programs(schedule: bytes) -> list[bytes]:
    return [f.value for f in Message.parse(schedule).fields if f.number == 2]


def _index(program: bytes) -> int:
    return Message.parse(program).varint(2) or 0


def programs(schedule: bytes) -> dict[int, bytes]:
    """Return the encoded programs of a schedule by index, in order."""
    return {index: value for value in _programs(schedule) if (index := _index(value)) < 3}


def merged_schedule(old: bytes | None, new: bytes) -> bytes:
    """Return the whole schedule after a message that may hold only some programs."""
    if old is None:
        return new
    changed = {_index(value): value for value in _programs(new)}
    if len(changed) >= 3:
        return new
    known = {_index(value) for value in _programs(old)}
    schedule = set_repeated(
        old,
        2,
        [changed.get(_index(value), value) for value in _programs(old)]
        + [value for index, value in changed.items() if index not in known],
    )
    if (selected := Message.parse(new).varint(4)) is not None:
        schedule = set_field(schedule, 4, selected)
    return schedule


def selected_program(schedule: bytes) -> int:
    """Return the index (0-2) of the program the thermostat follows."""
    return Message.parse(schedule).varint(4) or 0


def program(schedule: bytes, index: int) -> bytes:
    """Return an encoded program. Raises ValueError if it is not there."""
    for value in _programs(schedule):
        if _index(value) == index:
            return value
    msg = f"The thermostat has no program {index + 1}"
    raise ValueError(msg)


def with_program(schedule: bytes, changed: bytes) -> bytes:
    """Return a schedule with one program replaced."""
    index = _index(changed)
    return set_repeated(
        schedule,
        2,
        [changed if _index(value) == index else value for value in _programs(schedule)],
    )


def read_program(value: bytes) -> dict[int, list[Event]]:
    """Return the active events of each day, 0 for Monday to 6 for Sunday."""
    days: dict[int, list[Event]] = {}
    for field in Message.parse(value).fields:
        if field.number != 1:
            continue
        day = Message.parse(field.value)
        events = []
        for slot in (f.value for f in day.fields if f.number == 2):
            event = Message.parse(slot)
            clock = event.message(1)
            if event.varint(3) and clock is not None:
                minute = (clock.varint(1) or 0) * 60 + (clock.varint(2) or 0)
                events.append(Event(minute, (event.varint(2) or 0) / 100))
        days[(day.varint(1) or 1) - 1] = sorted(events)
    return days


def check_events(events: list[Event]) -> None:
    """Raise ValueError for events that no day of the thermostat was seen with."""
    minutes = [event.minute for event in events]
    if not 1 <= len(events) <= SLOTS:
        msg = f"A day needs 1 to {SLOTS} events"
        raise ValueError(msg)
    if minutes[0] != 0:
        msg = "The first event of a day has to be at 00:00"
        raise ValueError(msg)
    if minutes != sorted(set(minutes)) or minutes[-1] >= 24 * 60:
        msg = "The events have to be in order, each at another time"
        raise ValueError(msg)


def _slot(event: Event | None) -> bytes:
    hour, minute = divmod(event.minute, 60) if event else (0, 0)
    clock = encode_field(1, hour) + encode_field(2, minute) + encode_field(3, 0)
    return (
        encode_field(1, clock)
        + encode_field(2, round(event.temperature * 100) if event else 0)
        + encode_field(3, 1 if event else 0)
    )


def changed_program(value: bytes, days: set[int], events: list[Event]) -> bytes:
    """Return a program with other events on some days, as the cloud writes them."""
    check_events(events)
    slots = [_slot(event) for event in events]
    slots += [_slot(None)] * (SLOTS - len(slots))
    changed, found = [], set()
    for field in Message.parse(value).fields:
        if field.number != 1:
            continue
        number = (Message.parse(field.value).varint(1) or 1) - 1
        if number in days:
            found.add(number)
            changed.append(set_repeated(field.value, 2, slots))
        else:
            changed.append(field.value)
    if found != days:
        msg = "The program of the thermostat does not have all of these days"
        raise ValueError(msg)
    return set_repeated(value, 1, changed)


def event_at(value: bytes, weekday: int, minute: int) -> Event | None:
    """Return the event that counts at a moment of the week."""
    days = read_program(value)
    for back in range(7):
        for event in reversed(days.get((weekday - back) % 7, [])):
            if back or event.minute <= minute:
                return event
    return None


def next_change(value: bytes, weekday: int, minute: int) -> tuple[int, Event] | None:
    """Return how many days ahead and what the next other temperature is."""
    now = event_at(value, weekday, minute)
    days = read_program(value)
    for ahead in range(8):
        for event in days.get((weekday + ahead) % 7, []):
            later = ahead or event.minute > minute
            if later and now and event.temperature != now.temperature:
                return ahead, event
    return None


def event_after(value: bytes, weekday: int, minute: int) -> Event | None:
    """Return the first later event with another temperature than now."""
    change = next_change(value, weekday, minute)
    return None if change is None else change[1]
