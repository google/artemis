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

"""Persistence for automations (scheduled / event-triggered agent tasks).

Unlike the in-memory task queue, automation *definitions* survive a daemon
restart so a daily job or a device watcher keeps firing after a reboot.
"""

from __future__ import annotations

import json
import time
from typing import Any
import uuid

try:
    from admin_console.database.connection import db_session
except ImportError:  # pragma: no cover - import path differs when run as a package
    from apps.admin_console.database.connection import db_session


TRIGGER_TYPES = ("daily", "interval", "watch", "notification", "app_alive")


def _row_to_dict(row: Any) -> dict[str, Any]:
    config: Any = {}
    raw_config = row["trigger_config"]
    if raw_config:
        try:
            config = json.loads(raw_config)
        except (ValueError, TypeError):
            config = {}
    return {
        "automation_id": row["automation_id"],
        "name": row["name"] or "",
        "enabled": bool(row["enabled"]),
        "trigger_type": row["trigger_type"],
        "trigger_config": config,
        "goal": row["goal"] or "",
        "profile": row["profile"] or "flash",
        "device_serial": row["device_serial"],
        "last_run_at": row["last_run_at"],
        "last_run_session_id": row["last_run_session_id"],
        "last_status": row["last_status"],
        "last_error": row["last_error"],
        "next_run_at": row["next_run_at"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


class AutomationStore:
    """CRUD over the ``automations`` table."""

    def list(self, enabled_only: bool = False) -> list[dict[str, Any]]:
        query = "SELECT * FROM automations"
        if enabled_only:
            query += " WHERE enabled = 1"
        query += " ORDER BY created_at ASC"
        with db_session() as conn:
            rows = conn.execute(query).fetchall()
        return [_row_to_dict(row) for row in rows]

    def get(self, automation_id: str) -> dict[str, Any] | None:
        with db_session() as conn:
            row = conn.execute(
                "SELECT * FROM automations WHERE automation_id = ?", (automation_id,)
            ).fetchone()
        return _row_to_dict(row) if row is not None else None

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        now = time.time()
        automation_id = str(payload.get("automation_id") or f"auto_{uuid.uuid4().hex[:12]}")
        with db_session() as conn:
            conn.execute(
                """
                INSERT INTO automations (
                    automation_id, name, enabled, trigger_type, trigger_config,
                    goal, profile, device_serial, next_run_at, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    automation_id,
                    payload.get("name") or "",
                    1 if payload.get("enabled", True) else 0,
                    payload["trigger_type"],
                    json.dumps(payload.get("trigger_config") or {}),
                    payload.get("goal") or "",
                    payload.get("profile") or "flash",
                    payload.get("device_serial"),
                    payload.get("next_run_at"),
                    now,
                    now,
                ),
            )
            conn.commit()
        return self.get(automation_id)  # type: ignore[return-value]

    def update(self, automation_id: str, payload: dict[str, Any]) -> dict[str, Any] | None:
        current = self.get(automation_id)
        if current is None:
            return None
        fields: dict[str, Any] = {
            "name": payload.get("name", current["name"]),
            "enabled": 1 if payload.get("enabled", current["enabled"]) else 0,
            "trigger_type": payload.get("trigger_type", current["trigger_type"]),
            "trigger_config": json.dumps(
                payload.get("trigger_config", current["trigger_config"]) or {}
            ),
            "goal": payload.get("goal", current["goal"]),
            "profile": payload.get("profile", current["profile"]),
            "device_serial": payload.get("device_serial", current["device_serial"]),
            "next_run_at": payload.get("next_run_at", current["next_run_at"]),
            "updated_at": time.time(),
        }
        with db_session() as conn:
            conn.execute(
                """
                UPDATE automations SET
                    name = :name,
                    enabled = :enabled,
                    trigger_type = :trigger_type,
                    trigger_config = :trigger_config,
                    goal = :goal,
                    profile = :profile,
                    device_serial = :device_serial,
                    next_run_at = :next_run_at,
                    updated_at = :updated_at
                WHERE automation_id = :automation_id
                """,
                {**fields, "automation_id": automation_id},
            )
            conn.commit()
        return self.get(automation_id)

    def delete(self, automation_id: str) -> bool:
        with db_session() as conn:
            cursor = conn.execute(
                "DELETE FROM automations WHERE automation_id = ?", (automation_id,)
            )
            conn.commit()
        return cursor.rowcount > 0

    def set_next_run(self, automation_id: str, next_run_at: float | None) -> None:
        with db_session() as conn:
            conn.execute(
                "UPDATE automations SET next_run_at = ?, updated_at = ? WHERE automation_id = ?",
                (next_run_at, time.time(), automation_id),
            )
            conn.commit()

    def record_run(
        self,
        automation_id: str,
        *,
        status: str,
        session_id: str | None = None,
        error: str | None = None,
        next_run_at: float | None = None,
    ) -> None:
        with db_session() as conn:
            conn.execute(
                """
                UPDATE automations SET
                    last_run_at = ?,
                    last_run_session_id = ?,
                    last_status = ?,
                    last_error = ?,
                    next_run_at = ?,
                    updated_at = ?
                WHERE automation_id = ?
                """,
                (
                    time.time(),
                    session_id,
                    status,
                    error,
                    next_run_at,
                    time.time(),
                    automation_id,
                ),
            )
            conn.commit()


automation_store = AutomationStore()
