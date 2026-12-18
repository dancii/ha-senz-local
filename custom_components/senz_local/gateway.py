"""The server a SENZ WIFI thermostat connects to instead of the cloud.

Partly based on peskyAdmin/schluter-local and
robbinjanssen/python-ojmicroline-thermostat (both MIT), see
THIRD_PARTY_NOTICES in this folder.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass
from datetime import date, datetime, timedelta
import logging
import ssl

from . import protocol
from .protobuf import FRAME_MARKER, MAX_FRAME, Message

_LOGGER = logging.getLogger(__name__)

LOGIN_TIMEOUT = 30
# The thermostat reports every minute; nothing else tells that it is gone.
IDLE_TIMEOUT = 100
# The Wi-Fi module of related thermostats can take nothing in for 30 seconds.
COMMAND_TIMEOUT = 40
SHUTDOWN_TIMEOUT = 5
# Commands count from here, away from the numbers of the thermostat in a log.
FIRST_SEQUENCE = 101


class SenzError(Exception):
    """A command that did not work; the text is meant for the user."""


@dataclass
class SenzState:
    """What the thermostat reported last."""

    name: str | None = None
    firmware: str | None = None
    floor: float | None = None
    heating: bool | None = None
    # Seen on while the thermostat heats ahead of a scheduled rise.
    preheating: bool = False
    mode: int | None = None
    manual: float | None = None
    temporary: float | None = None
    temporary_until: datetime | None = None
    boost: bool = False
    # What a boost uses unless told otherwise, as set on the thermostat.
    boost_temperature: float | None = None
    boost_minutes: int = 60
    frost: float | None = None
    # The mode that counts again after a boost or holiday.
    primary: int = protocol.MODE_SCHEDULE
    holiday_first: date | None = None
    holiday_last: date | None = None
    holiday_temperature: float | None = None
    minimum: float = protocol.DEFAULT_MIN
    maximum: float = protocol.DEFAULT_MAX


def server_context(pem: str) -> ssl.SSLContext:
    """Create the TLS settings from a file with a key and a certificate."""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.maximum_version = ssl.TLSVersion.TLSv1_2
    # All the thermostat offers is RSA key exchange with CBC suites.
    context.set_ciphers("AES256-SHA256:AES128-SHA256:@SECLEVEL=1")
    context.load_cert_chain(pem)
    return context


async def read_frame(reader: asyncio.StreamReader) -> Message:
    """Read one message. Raises ValueError if the data is not a frame."""
    if (await reader.readexactly(1))[0] != FRAME_MARKER:
        raise ValueError("not a frame")
    size = shift = 0
    while True:
        byte = (await reader.readexactly(1))[0]
        size |= (byte & 0x7F) << shift
        shift += 7
        if not byte & 0x80:
            break
        if shift > 14:
            raise ValueError("the length of a frame is too long")
    if size > MAX_FRAME:
        raise ValueError("a frame is too large")
    return Message.parse(await reader.readexactly(size))


class SenzGateway:
    """Serves one thermostat, by serial number, and sends it commands."""

    def __init__(
        self, context: ssl.SSLContext, serial: str, port: int, host: str | None = None
    ) -> None:
        """Create the gateway; it listens once start() is called."""
        self.serial = serial
        self.state = SenzState()
        self.schedule: bytes | None = None
        self._held: bytes | None = None
        self._context, self._host, self._port = context, host, port
        self._server: asyncio.Server | None = None
        self._writer: asyncio.StreamWriter | None = None
        self._tasks: set[asyncio.Task] = set()
        self._pending: dict[int, asyncio.Future[bool]] = {}
        self._sequence = FIRST_SEQUENCE - 1
        self._lock = asyncio.Lock()
        self._listeners: set[Callable[[], None]] = set()

    @property
    def available(self) -> bool:
        """Tell whether the thermostat is connected and told its state."""
        return self._writer is not None and self._held is not None

    def listen(self, listener: Callable[[], None]) -> Callable[[], None]:
        """Call a listener after every change; returns how to stop that."""
        self._listeners.add(listener)
        return lambda: self._listeners.discard(listener)

    async def start(self) -> None:
        """Start listening. Raises OSError if the port is taken."""
        self._server = await asyncio.start_server(
            self._accept,
            self._host,
            self._port,
            ssl=self._context,
            ssl_handshake_timeout=LOGIN_TIMEOUT,
            # Do not wait long for a thermostat that does not close politely.
            ssl_shutdown_timeout=SHUTDOWN_TIMEOUT,
        )

    async def stop(self) -> None:
        """Stop listening and close the connection."""
        if self._server is not None:
            self._server.close()
            self._server = None
        for task in (tasks := list(self._tasks)):
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)

    # --- Commands -----------------------------------------------------------

    async def set_schedule_mode(self) -> None:
        """Make the thermostat follow its program."""
        await self._set_state(
            lambda held: protocol.changed_state(held, protocol.MODE_SCHEDULE)
        )

    async def set_manual(self, temperature: float | None = None) -> None:
        """Hold a temperature; without one, the last manual setpoint."""
        self._check(temperature)
        await self._set_state(
            lambda held: protocol.changed_state(held, protocol.MODE_MANUAL, temperature)
        )

    async def set_off(self) -> None:
        """Switch the heating off, as the cloud does."""
        await self._set_state(
            lambda held: protocol.changed_state(held, protocol.MODE_OFF)
        )

    async def set_primary(self) -> None:
        """Go back to the program or the manual temperature."""
        await self._set_state(
            lambda held: protocol.changed_state(held, protocol.primary_mode(held))
        )

    async def set_boost(
        self, temperature: float | None = None, minutes: int | None = None
    ) -> None:
        """Hold a temperature for a while; None takes what the thermostat has."""
        if self.state.mode == protocol.MODE_HOLIDAY:
            # A boost would end the holiday for good, not return to it.
            raise SenzError("A holiday is on; end it before a boost")
        temperature = temperature or self.state.boost_temperature
        if temperature is None:
            raise SenzError("The thermostat has no boost temperature; give one")
        self._check(temperature)
        seconds = 60 * (minutes or self.state.boost_minutes)
        until = protocol.device_time() + seconds
        await self._set_state(
            lambda held: protocol.boost_state(held, temperature, until)
        )

    async def change_boost(self, temperature: float) -> None:
        """Change the temperature of the boost that is on, not its end."""
        self._check(temperature)
        end = self.state.temporary_until
        if not self.state.boost or end is None:
            raise SenzError("There is no boost to change")
        until = int((end - protocol.EPOCH).total_seconds())
        await self._set_state(
            lambda held: protocol.boost_state(held, temperature, until)
        )

    async def set_temporary(self, temperature: float, until: datetime) -> None:
        """Hold a temperature until a moment, then follow the program again."""
        self._check(temperature)
        state = self.state
        if state.primary != protocol.MODE_SCHEDULE or state.mode not in (
            protocol.MODE_SCHEDULE,
            protocol.MODE_TEMPORARY,
        ):
            raise SenzError("This only works while the thermostat follows a program")
        end = int((until - protocol.EPOCH).total_seconds())
        await self._set_state(
            lambda held: protocol.temporary_state(held, temperature, end)
        )

    async def set_holiday(
        self, first: date, last: date, temperature: float, today: date
    ) -> None:
        """Hold a temperature from the first to the last day, both included."""
        self._check(temperature)
        if last < first or last < today:
            raise SenzError("The holiday has to end after it starts, and not in the past")
        await self._set_state(
            lambda held: protocol.holiday_state(held, first, last, temperature, today)
        )

    async def clear_holiday(self) -> None:
        """End the holiday, or drop the one that is planned."""
        await self._set_state(protocol.no_holiday_state)

    def _check(self, temperature: float | None) -> None:
        low, high = self.state.minimum, self.state.maximum
        if temperature is not None and not low <= temperature <= high:
            raise SenzError(f"The temperature has to be from {low:g} to {high:g} °C")

    async def _set_state(self, change: Callable[[bytes], bytes]) -> None:
        async with self._lock:
            if self._held is None:
                raise SenzError("The thermostat is not connected")
            state = change(self._held)
            await self._send(lambda number: protocol.state_command(number, state))
            self._held = state
            self._read_state(Message.parse(state))
        self._notify()

    async def set_program(
        self, index: int, days: set[int], events: list[protocol.Event]
    ) -> None:
        """Replace the events of some days of a program."""
        low, high = self.state.minimum, self.state.maximum
        if any(not low <= event.temperature <= high for event in events):
            raise SenzError(f"Temperatures have to be from {low:g} to {high:g} °C")
        async with self._lock:
            if self.schedule is None:
                raise SenzError("The thermostat has not told its programs yet")
            schedule = self.schedule
            try:
                changed = protocol.changed_program(
                    protocol.program(schedule, index), days, events
                )
            except ValueError as error:
                raise SenzError(str(error)) from error
            selected = protocol.selected_program(schedule)
            await self._send(
                lambda number: protocol.program_command(number, changed, selected)
            )
            self.schedule = protocol.with_program(schedule, changed)
        self._notify()

    async def select_program(self, index: int) -> None:
        """Make the thermostat follow another of its programs."""
        async with self._lock:
            if self.schedule is None:
                raise SenzError("The thermostat has not told its programs yet")
            try:
                schedule = protocol.with_selected(self.schedule, index)
            except ValueError as error:
                raise SenzError(str(error)) from error
            await self._send(lambda number: protocol.selection_command(number, schedule))
            self.schedule = schedule
        self._notify()

    async def _send(self, build: Callable[[int], bytes]) -> None:
        """Send a command and wait until the thermostat accepts it."""
        writer = self._writer
        if writer is None:
            raise SenzError("The thermostat is not connected")
        self._sequence += 1
        number = self._sequence
        answer = self._pending[number] = asyncio.get_running_loop().create_future()
        try:
            async with asyncio.timeout(COMMAND_TIMEOUT):
                writer.write(build(number))
                await writer.drain()
                accepted = await answer
        except TimeoutError as error:
            raise SenzError("The thermostat did not answer in time") from error
        except OSError as error:
            raise SenzError("The thermostat disconnected") from error
        finally:
            self._pending.pop(number, None)
        if not accepted:
            raise SenzError("The thermostat refused the change")

    # --- The connection -----------------------------------------------------

    async def _accept(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        task = asyncio.current_task()
        assert task is not None
        self._tasks.add(task)
        try:
            async with asyncio.timeout(LOGIN_TIMEOUT):
                login = await read_frame(reader)
            serial = protocol.login_serial(login)
            if serial != self.serial:
                _LOGGER.warning(
                    "Refused a thermostat with serial number %s; %s is configured",
                    serial,
                    self.serial,
                )
                return
            self._replace(writer)
            writer.write(protocol.greeting(login.varint(1) or 0))
            _LOGGER.debug("The thermostat logged in")
            while True:
                async with asyncio.timeout(IDLE_TIMEOUT):
                    message = await read_frame(reader)
                self._receive(writer, message)
                await writer.drain()
        except TimeoutError:
            _LOGGER.debug("The thermostat went quiet")
        except (asyncio.IncompleteReadError, OSError) as error:
            _LOGGER.debug("The connection closed: %r", error)
        except ValueError as error:
            _LOGGER.warning("Closed a connection after a malformed message: %s", error)
        finally:
            self._tasks.discard(task)
            if self._writer is writer:
                self._replace(None)
                self._notify()
            writer.close()
            with suppress(OSError):
                await writer.wait_closed()

    def _replace(self, writer: asyncio.StreamWriter | None) -> None:
        """Take over a new connection, or none; the old one is dead."""
        old, self._writer = self._writer, writer
        # A new connection starts with a full upload, so nothing old is kept.
        self._held = self.schedule = None
        for answer in self._pending.values():
            if not answer.done():
                answer.set_exception(ConnectionResetError())
        if old is not None:
            old.close()

    def _receive(self, writer: asyncio.StreamWriter, message: Message) -> None:
        number = message.varint(1) or 0
        answer = message.varint(3)
        if answer is not None:
            waiting = self._pending.get(number)
            if waiting is not None and not waiting.done():
                waiting.set_result(answer == 1)
            return
        if number:
            writer.write(protocol.acknowledgement(number))
        try:
            self._learn(message)
        except ValueError as error:
            _LOGGER.warning("The thermostat sent something unknown: %s", error)
        self._notify()

    def _learn(self, message: Message) -> None:
        state = self.state
        if (about := message.message(17)) and (firmware := about.data(6)):
            state.firmware = firmware.decode(errors="replace")
        if info := message.message(7):
            if name := info.data(2):
                state.name = name.decode(errors="replace")
            if (low := info.varint(6)) and (high := info.varint(7)):
                state.minimum, state.maximum = low / 200, high / 200
            # Seen: a boost started on the thermostat lasts this long.
            if boost := info.varint(8):
                state.boost_minutes = boost // 60
        if (held := message.data(9)) is not None:
            self._read_state(Message.parse(held))
            self._held = held
        if report := message.message(15):
            if (floor := report.varint(1)) is not None:
                state.floor = floor / 100
            if (heating := report.varint(2)) is not None:
                state.heating = bool(heating)
            state.preheating = bool(report.varint(5))
        # Last, so that a program that is not understood leaves the rest working.
        if (schedule := message.data(8)) is not None:
            schedule = protocol.merged_schedule(self.schedule, schedule)
            protocol.read_program(
                protocol.program(schedule, protocol.selected_program(schedule))
            )
            self.schedule = schedule

    def _read_state(self, held: Message) -> None:
        state = self.state
        state.mode = held.varint(2)
        state.primary = (
            protocol.MODE_MANUAL if held.varint(6) == 0 else protocol.MODE_SCHEDULE
        )
        state.boost = False
        if hold := held.message(4):
            until = hold.varint(2)
            state.temporary_until = (
                None if until is None else protocol.EPOCH + timedelta(seconds=until)
            )
            state.boost = (
                state.mode == protocol.MODE_TEMPORARY
                and hold.varint(3) == protocol.HOLD_BOOST
            )
            if boost := hold.varint(6):
                state.boost_temperature = boost / 200
        holiday = held.message(3)
        state.holiday_first = state.holiday_last = state.holiday_temperature = None
        if holiday is not None and holiday.varint(1):
            state.holiday_first = protocol.read_date(holiday.message(2))
            if end := protocol.read_date(holiday.message(3)):
                state.holiday_last = end - timedelta(days=1)
            if setpoint := holiday.varint(4):
                state.holiday_temperature = setpoint / 200
        for number, name in ((4, "temporary"), (5, "manual"), (7, "frost")):
            hold = held.message(number)
            if hold is not None and (setpoint := hold.varint(1)) is not None:
                setattr(self.state, name, setpoint / 200)

    def _notify(self) -> None:
        for listener in list(self._listeners):
            # One entity that fails must not drop the connection for all.
            try:
                listener()
            except Exception:
                _LOGGER.exception("Could not update after a message of the thermostat")
