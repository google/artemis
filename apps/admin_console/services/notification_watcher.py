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

"""Device notification event source.

Polls ``dumpsys notification --noredact`` (read-only, zero LLM cost) and turns
newly observed notifications into a durable event stream plus automation
triggers. Notification text is readable without root on this device class.

Limitations of the dumpsys transport, by design of the first iteration:

- It reflects the *current* notification shade, so a notification that is
  posted and dismissed between two polls is missed. The helper-based
  accessibility event stream (a later protocol version) closes that gap.
- Group summaries ("you have 3 new messages") are recorded but never trigger,
  because they carry no per-conversation text.

Everything is keyed by a content fingerprint, so a notification that survives
many polls only fires once, and a same-slot notification whose text changed
counts as a new event.
"""

from __future__ import annotations

import asyncio
import hashlib
import re
import sqlite3
import subprocess
import time
import traceback
from typing import Any

from artemis.runtime.adb_endpoint import adb_command
from artemis.runtime.device_pool import device_pool

try:
    from admin_console.database.connection import db_session
    from admin_console.services import automation_store as _automation_store_module
except ImportError:  # pragma: no cover - import path differs when run as a package
    from apps.admin_console.database.connection import db_session
    from apps.admin_console.services import automation_store as _automation_store_module

_DUMP_TIMEOUT_SECONDS = 20.0
_DEFAULT_POLL_SECONDS = 5.0
_MAX_CAPTURED_TEXT = 4000
# Messages older than this are no longer worth answering: the daemon was down,
# the device was offline, or the sender moved on long ago.
_PENDING_TTL_SECONDS = 600.0
# How far back pending rows are re-examined at all.
_FETCH_WINDOW_SECONDS = 86400.0
BASELINE_MARKER = "__baseline__"
EXPIRED_MARKER = "__expired__"

_RECORD_START_RE = re.compile(r"^\s*NotificationRecord\(")
_PKG_RE = re.compile(r"\bpkg=(\S+)")
_ID_RE = re.compile(r"\bid=(-?\d+)\b")
_TAG_RE = re.compile(r"\btag=(\S+)")
_KEY_RE = re.compile(r"\bkey=(\S+?):\s+Notification\(")
_FIELD_RE = re.compile(r"^\s*android\.(title|text|bigText)=(.+?)\s*$")
_STRING_VALUE_RE = re.compile(r"^(?:String|SpannableString|CharSequence)\s*\((.*)\)$", re.S)
_GROUP_SUMMARY_RE = re.compile(r"ranker_group")


def _clean_value(raw: str) -> str | None:
    """Unwrap ``String (foo)`` / ``SpannableString (foo)`` dump values."""
    raw = raw.strip()
    if not raw or raw == "null":
        return None
    match = _STRING_VALUE_RE.match(raw)
    value = match.group(1) if match else raw
    value = value.strip()
    return value or None


def parse_dumpsys_notifications(output: str) -> list[dict[str, Any]]:
    """Split ``dumpsys notification --noredact`` output into notification dicts.

    Only fields that are stable across Android versions are extracted: package,
    notification id/tag/key, title, text and bigText. Anything else is noise for
    our purposes.
    """
    notifications: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None

    def flush() -> None:
        if current is None:
            return
        pkg = current.get("package")
        if not pkg:
            return
        title = current.get("title") or ""
        text = current.get("text") or current.get("bigText") or ""
        key = current.get("note_key") or ""
        summary = bool(
            _GROUP_SUMMARY_RE.search(key)
            or _GROUP_SUMMARY_RE.search(str(current.get("tag") or ""))
            or "GroupSummary" in title
        )
        fingerprint_source = "|".join(
            [
                pkg,
                str(current.get("note_id") or ""),
                str(current.get("tag") or ""),
                title,
                text,
            ]
        )
        fingerprint = hashlib.sha256(fingerprint_source.encode("utf-8")).hexdigest()[:32]
        # A conversation is the package plus its title (sender nickname for
        # direct chats, group name for groups). Notifications without a title
        # fall back to their own key so unrelated system posts never merge.
        session_source = f"{pkg}|{title}" if title else f"{pkg}|{key}"
        session_key = hashlib.sha256(session_source.encode("utf-8")).hexdigest()[:16]
        notifications.append(
            {
                "fingerprint": fingerprint,
                "package": pkg,
                "session_key": session_key,
                "note_id": current.get("note_id"),
                "tag": current.get("tag"),
                "note_key": key,
                "title": title[:_MAX_CAPTURED_TEXT],
                "text": text[:_MAX_CAPTURED_TEXT],
                "is_group_summary": 1 if summary else 0,
            }
        )

    for line in output.splitlines():
        if _RECORD_START_RE.match(line):
            flush()
            current = {
                "package": (_PKG_RE.search(line) or [None, None])[1],
                "note_id": (_ID_RE.search(line) or [None, None])[1],
                "tag": (_TAG_RE.search(line) or [None, None])[1],
                "note_key": (_KEY_RE.search(line) or [None, None])[1],
                "title": None,
                "text": None,
                "bigText": None,
            }
            if current["tag"] == "null":
                current["tag"] = None
            continue
        if current is None:
            continue
        field = _FIELD_RE.match(line)
        if field:
            name = "bigText" if field.group(1) == "bigText" else field.group(1)
            current[name] = _clean_value(field.group(2))

    flush()
    return notifications


DRAFT_INSTRUCTION = (
    "\n\n约束：只把回复内容填入输入框，不要点击发送按钮；"
    "完成后停留在该会话界面，由用户自行确认后发送。"
)


class NotificationWatcher:
    """Polls the notification shade and dispatches matching automations."""

    def __init__(self, poll_seconds: float = _DEFAULT_POLL_SECONDS) -> None:
        self._poll_seconds = poll_seconds
        self._task: asyncio.Task | None = None
        self._primed: set[str] = set()
        self._in_flight: set[str] = set()
        self._no_device_warned = False

    def reset_baseline(self) -> None:
        """Forget the primed state so the next poll records the current shade
        as history instead of treating it as brand-new messages."""
        self._primed.clear()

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
        print("[Notifications] Watcher started.", flush=True)
        while True:
            try:
                await self._tick()
            except asyncio.CancelledError:
                print("[Notifications] Watcher stopped.", flush=True)
                raise
            except BaseException as exc:  # never let one bad poll kill the loop
                print(
                    f"[Notifications] Tick error: {exc!r}\n{traceback.format_exc()}",
                    flush=True,
                )
            await asyncio.sleep(self._poll_seconds)

    async def _tick(self) -> None:
        serials = await asyncio.to_thread(self._ready_serials)
        if not serials:
            if not self._no_device_warned:
                print("[Notifications] No ready device; skipping poll.", flush=True)
                self._no_device_warned = True
            return
        self._no_device_warned = False
        for serial in serials:
            try:
                await self._poll_device(serial)
            except asyncio.CancelledError:
                raise
            except BaseException as exc:
                print(
                    f"[Notifications] Poll failed for {serial}: {exc!r}\n"
                    f"{traceback.format_exc()}",
                    flush=True,
                )

    @staticmethod
    def _ready_serials() -> list[str]:
        try:
            devices = device_pool.get_ready_devices()
        except Exception:
            return []
        return [device.serial for device in devices if device.serial]

    async def _poll_device(self, serial: str) -> None:
        output = await asyncio.to_thread(self._dump_notifications, serial)
        notifications = parse_dumpsys_notifications(output)
        allowed = await asyncio.to_thread(self._allowed_packages)
        primed = serial in self._primed
        for notification in notifications:
            # Only the apps the operator actually monitors are recorded; the
            # rest of the shade never enters the event stream at all.
            if allowed is not None and notification["package"] not in allowed:
                continue
            await asyncio.to_thread(
                self._record,
                serial,
                notification,
                None if primed else BASELINE_MARKER,
            )
        self._primed.add(serial)
        await self._flush_ready_groups(serial)

    @staticmethod
    def _allowed_packages() -> set[str] | None:
        """Packages watched by an enabled notification rule.

        ``None`` means "every app": at least one rule left its app list empty,
        which the UI documents as monitoring the whole phone.
        """
        store = _automation_store_module.automation_store
        allowed: set[str] = set()
        for automation in store.list(True):
            if automation.get("trigger_type") != "notification":
                continue
            packages = (automation.get("trigger_config") or {}).get("packages") or []
            if not packages:
                return None
            allowed.update(str(p) for p in packages)
        return allowed

    @staticmethod
    def _dump_notifications(serial: str) -> str:
        command = adb_command(["-s", serial, "shell", "dumpsys", "notification", "--noredact"])
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=_DUMP_TIMEOUT_SECONDS,
        )
        return completed.stdout or ""

    @staticmethod
    def _record(serial: str, notification: dict[str, Any], marker: str | None) -> bool:
        """Insert the notification; True when it had not been seen before.

        ``marker`` pre-marks the row as already handled (the first poll after
        boot batches the existing shade as history).
        """
        now = time.time()
        with db_session() as conn:
            cursor = conn.execute(
                """
                INSERT OR IGNORE INTO device_notifications (
                    fingerprint, device_serial, package, session_key, title, text,
                    note_key, posted_at, captured_at, is_group_summary,
                    dispatched_session_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    notification["fingerprint"],
                    serial,
                    notification["package"],
                    notification["session_key"],
                    notification["title"],
                    notification["text"],
                    notification["note_key"],
                    now,
                    now,
                    notification["is_group_summary"],
                    marker,
                ),
            )
            conn.commit()
            return cursor.rowcount > 0

    @staticmethod
    def _fetch_pending(serial: str) -> list[dict[str, Any]]:
        # Deliberately wider than the pending TTL: rows past their TTL must
        # still be returned once so they can be marked expired instead of
        # sitting in "pending" forever.
        cutoff = time.time() - _FETCH_WINDOW_SECONDS
        with db_session() as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """
                SELECT fingerprint, device_serial, package, session_key, title, text,
                       captured_at
                FROM device_notifications
                WHERE device_serial = ?
                  AND dispatched_session_id IS NULL
                  AND is_group_summary = 0
                  AND session_key IS NOT NULL
                  AND captured_at > ?
                ORDER BY captured_at ASC
                LIMIT 500
                """,
                (serial, cutoff),
            ).fetchall()
        return [dict(row) for row in rows]

    async def _flush_ready_groups(self, serial: str) -> None:
        """Fire one task per conversation once it has been quiet long enough.

        A conversation is a ``(package, title)`` pair. Messages that arrive
        while the previous ones are still being answered accumulate into the
        same group, and the group only fires after ``cooldown_seconds`` of
        silence -- so a burst is answered once, like a person would.
        """
        rows = await asyncio.to_thread(self._fetch_pending, serial)
        if not rows:
            return

        grouped: dict[str, list[dict[str, Any]]] = {}
        for row in rows:
            grouped.setdefault(str(row["session_key"]), []).append(row)

        store = _automation_store_module.automation_store
        automations = await asyncio.to_thread(store.list, True)
        candidates = [a for a in automations if a.get("trigger_type") == "notification"]
        if not candidates:
            return

        now = time.time()
        for items in grouped.values():
            items.sort(key=lambda r: float(r["captured_at"]))
            first, last = items[0], items[-1]
            fingerprints = [str(i["fingerprint"]) for i in items]

            # Too old to be worth answering (daemon was down, device offline).
            if now - float(first["captured_at"]) > _PENDING_TTL_SECONDS:
                await asyncio.to_thread(self._mark_group, fingerprints, EXPIRED_MARKER)
                continue

            automation = self._match_automation(candidates, serial, items, now)
            if automation is None:
                continue

            goal = render_group_goal(automation["goal"], items)
            if (automation.get("trigger_config") or {}).get("draft_only", True):
                goal += DRAFT_INSTRUCTION

            session_id = await self._dispatch(automation, goal)
            if not session_id:
                # Device busy: keep the group pending and retry next poll.
                continue

            await asyncio.to_thread(
                self._mark_group,
                fingerprints,
                session_id,
                automation["automation_id"],
            )
            await asyncio.to_thread(
                store.record_run,
                automation["automation_id"],
                status="triggered",
                session_id=session_id or None,
                next_run_at=None,
            )

    def _match_automation(
        self,
        candidates: list[dict[str, Any]],
        serial: str,
        items: list[dict[str, Any]],
        now: float,
    ) -> dict[str, Any] | None:
        first, last = items[0], items[-1]
        haystack = "\n".join(f"{i['title']}\n{i['text']}" for i in items)
        for automation in candidates:
            if automation.get("device_serial") and automation["device_serial"] != serial:
                continue
            config = automation.get("trigger_config") or {}

            packages = config.get("packages") or []
            if packages and first["package"] not in packages:
                continue

            pattern = config.get("pattern")
            if pattern and re.search(str(pattern), haystack, re.MULTILINE) is None:
                continue

            cooldown = _cooldown_seconds(config)
            # "Reply like a person": wait for silence measured from the newest
            # message, not from the oldest one. A chatty sender keeps pushing
            # the window out until they stop.
            if now - float(last["captured_at"]) < cooldown:
                continue
            if automation["automation_id"] in self._in_flight:
                continue
            last_run = automation.get("last_run_at") or 0.0
            if now - float(last_run) < cooldown:
                continue
            return automation
        return None

    async def _dispatch(self, automation: dict[str, Any], goal: str) -> str | None:
        try:
            from admin_console.services.automation_scheduler import automation_scheduler
        except ImportError:  # pragma: no cover - package-mode import path
            from apps.admin_console.services.automation_scheduler import automation_scheduler

        return await automation_scheduler.dispatch_goal(automation, goal)

    @staticmethod
    def _mark_group(
        fingerprints: list[str], session_id: str, automation_id: str | None = None
    ) -> None:
        if not fingerprints:
            return
        placeholders = ",".join("?" for _ in fingerprints)
        with db_session() as conn:
            conn.execute(
                f"UPDATE device_notifications SET dispatched_session_id = ?, automation_id = ? "
                f"WHERE fingerprint IN ({placeholders})",
                (session_id, automation_id, *fingerprints),
            )
            conn.commit()


def render_group_goal(template: str, items: list[dict[str, Any]]) -> str:
    """Render the goal template against a whole conversation burst.

    ``{text}`` is the newest message; ``{messages}`` is the full list. When the
    template has no ``{messages}`` slot but several messages were batched, the
    list is appended so nothing is silently dropped.
    """
    if not items:
        return str(template)
    title = str(items[0].get("title") or "")
    package = str(items[0].get("package") or "")
    newest = str(items[-1].get("text") or "")
    messages = "\n".join(f"- {i['text']}" for i in items if i.get("text"))

    rendered = (
        str(template)
        .replace("{package}", package)
        .replace("{title}", title)
        .replace("{text}", newest)
        .replace("{count}", str(len(items)))
    )
    if "{messages}" in template:
        rendered = rendered.replace("{messages}", messages)
    elif len(items) > 1 and messages:
        rendered += f"\n\n对方连续发来 {len(items)} 条消息：\n{messages}"
    return rendered


def _cooldown_seconds(config: dict[str, Any]) -> float:
    try:
        return max(0.0, float(config.get("cooldown_seconds", 60)))
    except (TypeError, ValueError):
        return 60.0


notification_watcher = NotificationWatcher()
