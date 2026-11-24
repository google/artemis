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

"""Read-only view over the captured device notification stream."""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Query

try:
    from admin_console.database.connection import db_session
    from admin_console.services.notification_watcher import notification_watcher
except ImportError:  # pragma: no cover - import path differs when run as a package
    from apps.admin_console.database.connection import db_session
    from apps.admin_console.services.notification_watcher import notification_watcher


router = APIRouter(prefix="/api/notifications", tags=["notifications"])

_BASELINE_MARKER = "__baseline__"
_EXPIRED_MARKER = "__expired__"


def _row_to_dict(row: Any) -> dict[str, Any]:
    session_id = row["dispatched_session_id"]
    if session_id == _BASELINE_MARKER:
        state = "baseline"
    elif session_id == _EXPIRED_MARKER:
        state = "expired"
    elif session_id:
        state = "dispatched"
    else:
        state = "pending"
    return {
        "fingerprint": row["fingerprint"],
        "device_serial": row["device_serial"],
        "package": row["package"],
        "session_key": row["session_key"],
        "title": row["title"] or "",
        "text": row["text"] or "",
        "captured_at": row["captured_at"],
        "is_group_summary": bool(row["is_group_summary"]),
        "state": state,
        "session_id": None if state in ("baseline", "expired", "pending") else session_id,
        "automation_id": row["automation_id"],
        "automation_name": row["automation_name"] or "",
    }


@router.get("")
async def list_notifications(
    limit: int = Query(200, ge=1, le=1000),
    package: str | None = Query(None),
    state: str | None = Query(None),
    automation_id: str | None = Query(None),
):
    """Newest captured notifications, optionally filtered by app, state or rule."""
    clauses: list[str] = []
    params: list[Any] = []
    if package:
        clauses.append("n.package = ?")
        params.append(package)
    if automation_id:
        clauses.append("n.automation_id = ?")
        params.append(automation_id)
    if state == "pending":
        clauses.append("n.dispatched_session_id IS NULL")
    elif state == "dispatched":
        clauses.append(
            "n.dispatched_session_id IS NOT NULL "
            "AND n.dispatched_session_id NOT IN (?, ?)"
        )
        params.extend([_BASELINE_MARKER, _EXPIRED_MARKER])
    elif state == "baseline":
        clauses.append("n.dispatched_session_id = ?")
        params.append(_BASELINE_MARKER)
    elif state == "expired":
        clauses.append("n.dispatched_session_id = ?")
        params.append(_EXPIRED_MARKER)

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = (
        "SELECT n.fingerprint, n.device_serial, n.package, n.session_key, n.title, "
        "n.text, n.captured_at, n.is_group_summary, n.dispatched_session_id, "
        "n.automation_id, a.name AS automation_name "
        "FROM device_notifications n "
        "LEFT JOIN automations a ON a.automation_id = n.automation_id "
        f"{where} ORDER BY n.captured_at DESC LIMIT ?"
    )
    with db_session() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(query, (*params, limit)).fetchall()
    return {"notifications": [_row_to_dict(row) for row in rows]}


@router.get("/packages")
async def list_notification_packages(limit: int = Query(100, ge=1, le=500)):
    """Packages seen in the stream, most recent first, with their counts."""
    query = (
        "SELECT package, COUNT(*) AS total, MAX(captured_at) AS last_at "
        "FROM device_notifications WHERE package IS NOT NULL AND package != '' "
        "GROUP BY package ORDER BY last_at DESC LIMIT ?"
    )
    with db_session() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(query, (limit,)).fetchall()
    return {
        "packages": [
            {"package": row["package"], "total": row["total"], "last_at": row["last_at"]}
            for row in rows
        ]
    }


@router.delete("")
async def clear_notifications():
    """Drop the whole captured stream.

    The watcher's baseline is reset too, so whatever is still sitting in the
    shade is re-recorded as history on the next poll rather than firing the
    automations again.
    """
    with db_session() as conn:
        cursor = conn.execute("DELETE FROM device_notifications")
        conn.commit()
    notification_watcher.reset_baseline()
    return {"status": "cleared", "deleted": cursor.rowcount}
