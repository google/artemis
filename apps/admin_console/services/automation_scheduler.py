# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Background scheduler that turns durable automation definitions into tasks.

Three structured trigger shapes are supported:

- ``daily``    — fire at one or more wall-clock times (``HH:MM``), optionally on
  selected weekdays. ``{"times": ["03:00", "05:00"], "weekdays": [1, 2, 3]}``.
- ``interval`` — fire every N minutes. ``{"minutes": 30}``.
- ``watch``    — poll a read-only ADB probe and fire when its output matches a
  regex (zero LLM cost). ``{"probe": "notifications", "params": {...},
  "pattern": "...", "poll_seconds": 60}``.

Scheduling never competes with a running user task: every dispatch first checks
the device lease and yields ("自动化让路") until the phone is free.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta
import re
import subprocess
from typing import Any

from artemis.runtime import DeviceExecutionLock
from artemis.runtime.adb_endpoint import adb_command
from artemis.runtime.app_launcher import launch_package

try:
    from admin_console.services.automation_store import automation_store
    from admin_console.services.task_queue_service import task_queue_service
except ImportError:  # pragma: no cover - import path differs when run as a package
    from apps.admin_console.services.automation_store import automation_store
    from apps.admin_console.services.task_queue_service import task_queue_service


# Read-only probe templates mirrored from the Checker's enumerated probe table.
_PROBE_ARGS: dict[str, tuple[str, ...]] = {
    "alarms": ("dumpsys", "alarm"),
    "battery": ("dumpsys", "battery"),
    "foreground": ("dumpsys", "activity", "activities"),
    "notifications": ("dumpsys", "notification"),
    "packages": ("pm", "list", "packages"),
}
_KEY_RE = re.compile(r"^[A-Za-z0-9_.\-]{1,128}$")
_URI_RE = re.compile(r"^content://[A-Za-z0-9./_-]+$")
_SETTING_NAMESPACES = frozenset({"system", "secure", "global"})

TICK_SECONDS = 15.0
_PROBE_TIMEOUT_SECONDS = 20.0
_DEFAULT_POLL_SECONDS = 60
_DEFAULT_COOLDOWN_SECONDS = 60


def _now() -> datetime:
    return datetime.now()


def build_probe_argv(probe: str, params: dict[str, Any] | None = None) -> list[str]:
    """Build the argv for a watch probe, rejecting anything not enumerated."""
    params = dict(params or {})
    if probe in _PROBE_ARGS:
        if params:
            raise ValueError(f"Probe '{probe}' accepts no parameters.")
        return list(_PROBE_ARGS[probe])
    if probe == "setting":
        namespace, key = params.get("namespace"), params.get("key")
        if namespace not in _SETTING_NAMESPACES or not isinstance(key, str) or not _KEY_RE.match(key):
            raise ValueError("Probe 'setting' needs namespace in system|secure|global and a valid key.")
        return ["settings", "get", namespace, key]
    if probe == "content":
        uri = params.get("uri")
        if not isinstance(uri, str) or not _URI_RE.match(uri):
            raise ValueError("Probe 'content' needs a valid content:// uri.")
        return ["content", "query", "--uri", uri]
    if probe == "prop":
        key = params.get("key")
        if not isinstance(key, str) or not _KEY_RE.match(key):
            raise ValueError("Probe 'prop' needs a valid key.")
        return ["getprop", key]
    raise ValueError(f"Unknown probe '{probe}'.")


def compute_next_run(
    trigger_type: str,
    trigger_config: dict[str, Any],
    after: datetime | None = None,
) -> float | None:
    """Return the next fire time (epoch seconds) strictly after ``after``."""
    after = after or _now()
    if trigger_type == "interval":
        try:
            minutes = max(1, int(trigger_config.get("minutes", 30)))
        except (TypeError, ValueError):
            minutes = 30
        return (after + timedelta(minutes=minutes)).timestamp()

    if trigger_type == "daily":
        times = _normalized_times(trigger_config)
        if not times:
            return None
        weekdays = _normalized_weekdays(trigger_config)
        for day_offset in range(0, 8):
            day = (after + timedelta(days=day_offset)).date()
            if weekdays and day.isoweekday() not in weekdays:
                continue
            for clock in times:
                candidate = datetime.combine(day, clock)
                if candidate > after:
                    return candidate.timestamp()
        return None

    if trigger_type == "watch":
        poll = _int_setting(trigger_config, "poll_seconds", _DEFAULT_POLL_SECONDS, minimum=5)
        return (after + timedelta(seconds=poll)).timestamp()

    if trigger_type == "app_alive":
        interval = _int_setting(trigger_config, "interval_seconds", 60, minimum=30)
        return (after + timedelta(seconds=interval)).timestamp()

    if trigger_type == "notification" and trigger_config.get("keep_alive"):
        interval = _int_setting(
            trigger_config, "keep_alive_interval_seconds", 60, minimum=30
        )
        return (after + timedelta(seconds=interval)).timestamp()

    return None


def _normalized_times(trigger_config: dict[str, Any]) -> list[Any]:
    from datetime import time as _time

    times: list[Any] = []
    for raw in trigger_config.get("times", []) or []:
        match = re.match(r"^(\d{1,2}):(\d{2})$", str(raw).strip())
        if not match:
            continue
        hour, minute = int(match.group(1)), int(match.group(2))
        if 0 <= hour <= 23 and 0 <= minute <= 59:
            times.append(_time(hour=hour, minute=minute))
    return sorted(set(times))


def _normalized_weekdays(trigger_config: dict[str, Any]) -> set[int]:
    weekdays = set()
    for raw in trigger_config.get("weekdays", []) or []:
        try:
            value = int(raw)
        except (TypeError, ValueError):
            continue
        if 1 <= value <= 7:
            weekdays.add(value)
    return weekdays


def _int_setting(config: dict[str, Any], key: str, default: int, *, minimum: int = 0) -> int:
    try:
        return max(minimum, int(config.get(key, default)))
    except (TypeError, ValueError):
        return default


class AutomationScheduler:
    """Persistent asyncio loop that fires due automations."""

    def __init__(self) -> None:
        self._task: asyncio.Task | None = None
        self._in_flight: set[str] = set()
        self._last_fire_at: dict[str, float] = {}
        self._restart_history: dict[str, list[float]] = {}

    async def start(self) -> asyncio.Task:
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self._run_forever())
        return self._task

    async def stop(self) -> None:
        task = self._task
        self._task = None
        if task is not None and not task.done():
            task.cancel()
            try:
                await task
            except (asyncio.CancelledError, Exception):
                pass

    async def _run_forever(self) -> None:
        print("[Automation] Scheduler started.")
        try:
            while True:
                try:
                    await self._tick()
                except Exception as exc:  # keep the loop alive on any single failure
                    print(f"[Automation] Tick error: {exc}")
                await asyncio.sleep(TICK_SECONDS)
        except asyncio.CancelledError:
            print("[Automation] Scheduler stopped.")
            raise

    async def _tick(self) -> None:
        automations = await asyncio.to_thread(automation_store.list, True)
        now = _now()
        now_ts = now.timestamp()
        for automation in automations:
            automation_id = automation["automation_id"]
            if automation_id in self._in_flight:
                continue
            # Event-driven automations are fired by their own event source
            # (see notification_watcher); this loop only handles their optional
            # keep-alive side job.
            if automation["trigger_type"] == "notification":
                config = automation.get("trigger_config") or {}
                if config.get("keep_alive"):
                    next_run_at = automation.get("next_run_at")
                    if next_run_at is None:
                        await asyncio.to_thread(
                            automation_store.set_next_run,
                            automation_id,
                            compute_next_run("notification", config, now),
                        )
                        continue
                    if next_run_at > now_ts:
                        continue
                    await self._handle_app_alive(automation, now, keep_alive=True)
                continue
            next_run_at = automation.get("next_run_at")
            if next_run_at is None:
                # First sighting (e.g. created before the scheduler existed):
                # establish a baseline instead of firing immediately.
                next_at = compute_next_run(
                    automation["trigger_type"], automation.get("trigger_config") or {}, now
                )
                await asyncio.to_thread(automation_store.set_next_run, automation_id, next_at)
                continue
            if next_run_at > now_ts:
                continue

            if automation["trigger_type"] == "watch":
                await self._handle_watch(automation, now)
            elif automation["trigger_type"] == "app_alive":
                await self._handle_app_alive(automation, now)
            else:
                await self._handle_schedule(automation, now)

    async def _handle_schedule(self, automation: dict[str, Any], now: datetime) -> None:
        trigger_type = automation["trigger_type"]
        config = automation.get("trigger_config") or {}
        next_at = compute_next_run(trigger_type, config, now)
        fired = await self._dispatch(automation)
        if fired:
            await asyncio.to_thread(
                automation_store.record_run,
                automation["automation_id"],
                status="dispatched",
                session_id=fired,
                next_run_at=next_at,
            )
        else:
            # Device busy: keep the definition due and retry on the next tick.
            pass

    async def _handle_watch(self, automation: dict[str, Any], now: datetime) -> None:
        automation_id = automation["automation_id"]
        config = automation.get("trigger_config") or {}
        poll = _int_setting(config, "poll_seconds", _DEFAULT_POLL_SECONDS, minimum=5)
        cooldown = _int_setting(config, "cooldown_seconds", _DEFAULT_COOLDOWN_SECONDS, minimum=0)
        next_at = (now + timedelta(seconds=poll)).timestamp()

        matched = False
        try:
            output = await self._run_probe(config, automation.get("device_serial"))
            pattern = config.get("pattern") or ""
            matched = bool(pattern) and re.search(pattern, output, re.MULTILINE) is not None
        except Exception as exc:
            await asyncio.to_thread(
                automation_store.record_run,
                automation_id,
                status="probe_error",
                error=str(exc),
                next_run_at=next_at,
            )
            return

        if not matched:
            await asyncio.to_thread(automation_store.set_next_run, automation_id, next_at)
            return

        last_fire = self._last_fire_at.get(automation_id, 0.0)
        if now.timestamp() - last_fire < cooldown:
            await asyncio.to_thread(automation_store.set_next_run, automation_id, next_at)
            return

        session_id = await self._dispatch(automation)
        if session_id:
            self._last_fire_at[automation_id] = now.timestamp()
            await asyncio.to_thread(
                automation_store.record_run,
                automation_id,
                status="triggered",
                session_id=session_id,
                next_run_at=next_at,
            )
        else:
            # Matched but the device is busy; retry shortly.
            await asyncio.to_thread(automation_store.set_next_run, automation_id, next_at)

    async def _handle_app_alive(
        self, automation: dict[str, Any], now: datetime, *, keep_alive: bool = False
    ) -> None:
        """Probe watched packages with ``pidof`` and revive them when asked.

        Pure adb, no LLM. Restarts are rate limited per automation so a package
        that crashes on launch cannot turn into a launch loop, and they are
        skipped entirely while a human task holds the device.

        ``keep_alive`` runs the same probe as a side job of a notification
        automation; a healthy result stays silent so it does not overwrite the
        notification rule's own last status.
        """
        automation_id = automation["automation_id"]
        config = automation.get("trigger_config") or {}
        interval_key = "keep_alive_interval_seconds" if keep_alive else "interval_seconds"
        interval = _int_setting(config, interval_key, 60, minimum=30)
        next_at = (now + timedelta(seconds=interval)).timestamp()
        packages = [str(p).strip() for p in (config.get("packages") or []) if str(p).strip()]
        if not packages:
            if keep_alive:
                # Watching every app is the normal notification mode; there is
                # nothing concrete to keep alive.
                await asyncio.to_thread(automation_store.set_next_run, automation_id, next_at)
                return
            await asyncio.to_thread(
                automation_store.record_run,
                automation_id,
                status="config_error",
                error="no packages configured",
                next_run_at=next_at,
            )
            return

        serial = automation.get("device_serial")
        dead = [
            package
            for package in packages
            if not await asyncio.to_thread(self._is_package_alive, serial, package)
        ]
        if not dead:
            if keep_alive:
                await asyncio.to_thread(automation_store.set_next_run, automation_id, next_at)
                return
            await asyncio.to_thread(
                automation_store.record_run,
                automation_id,
                status="alive",
                next_run_at=next_at,
            )
            return

        if self._device_busy(serial):
            await asyncio.to_thread(
                automation_store.record_run,
                automation_id,
                status="deferred_busy",
                error=", ".join(f"{p}:dead" for p in dead),
                next_run_at=next_at,
            )
            return

        on_dead = str(config.get("on_dead") or "restart")
        outcomes: list[str] = []
        for package in dead:
            if on_dead != "restart":
                outcomes.append(f"{package}:dead")
                continue
            if not self._allow_restart(automation_id, config, now.timestamp()):
                outcomes.append(f"{package}:throttled")
                continue
            launched = await asyncio.to_thread(self._launch_package, serial, package)
            outcomes.append(f"{package}:{'restarted' if launched else 'restart_failed'}")

        await asyncio.to_thread(
            automation_store.record_run,
            automation_id,
            status="restarted" if all(o.endswith(":restarted") for o in outcomes) else "app_dead",
            error=", ".join(outcomes),
            next_run_at=next_at,
        )

    def _allow_restart(
        self, automation_id: str, config: dict[str, Any], now_ts: float
    ) -> bool:
        limit = _int_setting(config, "max_restarts_per_hour", 3, minimum=1)
        history = [t for t in self._restart_history.get(automation_id, []) if now_ts - t < 3600]
        if len(history) >= limit:
            self._restart_history[automation_id] = history
            return False
        history.append(now_ts)
        self._restart_history[automation_id] = history
        return True

    @staticmethod
    def _is_package_alive(serial: str | None, package: str) -> bool:
        base = ["-s", serial] if serial else []
        try:
            completed = subprocess.run(
                adb_command([*base, "shell", "pidof", package]),
                capture_output=True,
                text=True,
                timeout=_PROBE_TIMEOUT_SECONDS,
            )
        except Exception:
            # Unknown state must never trigger a restart on its own.
            return True
        return bool((completed.stdout or "").strip())

    @staticmethod
    def _launch_package(serial: str | None, package: str) -> bool:
        """Resolve the launcher activity and start it; True when adb accepted."""
        return launch_package(serial, package)

    async def _run_probe(self, config: dict[str, Any], device_serial: str | None) -> str:
        argv = build_probe_argv(str(config.get("probe") or ""), config.get("params") or {})
        base = ["-s", device_serial] if device_serial else []
        command = adb_command([*base, "shell", *argv])
        completed = await asyncio.to_thread(
            subprocess.run,
            command,
            capture_output=True,
            text=True,
            timeout=_PROBE_TIMEOUT_SECONDS,
        )
        return completed.stdout or ""

    async def _dispatch(self, automation: dict[str, Any], goal: str | None = None) -> str | None:
        """Submit the automation's goal, yielding while the device is busy."""
        automation_id = automation["automation_id"]
        device_serial = automation.get("device_serial")
        if self._device_busy(device_serial):
            return None

        self._in_flight.add(automation_id)
        try:
            result = await task_queue_service.enqueue_tasks(
                [goal or automation["goal"]],
                profile=automation.get("profile") or "flash",
                device_serial=device_serial,
                ingress="automation",
            )
        except Exception as exc:
            print(f"[Automation] Dispatch failed for {automation_id}: {exc}")
            return None
        finally:
            self._in_flight.discard(automation_id)

        tasks = result.get("tasks") or []
        if tasks:
            return str(tasks[0].get("session_id") or "")
        return ""

    async def dispatch_goal(self, automation: dict[str, Any], goal: str) -> str | None:
        """Dispatch an already-rendered goal (used by event-driven triggers)."""
        if automation["automation_id"] in self._in_flight:
            return None
        return await self._dispatch(automation, goal)

    @staticmethod
    def _device_busy(device_serial: str | None) -> bool:
        try:
            owners = DeviceExecutionLock.get_active_owners()
        except Exception:
            return False
        if not owners:
            return False
        if device_serial:
            return device_serial in owners
        return True


automation_scheduler = AutomationScheduler()
