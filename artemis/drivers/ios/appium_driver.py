"""iOS driver. Install Kraken's packages/ios-device into this engine environment."""

import asyncio
import base64
import os
import xml.etree.ElementTree as ET
from pathlib import Path

from artemis.drivers.base import BaseDeviceDriver, ScreenData


def configured_ios(serial):
    return bool(serial and serial == os.getenv("IOS_UDID"))


def client_for(serial):
    if not configured_ios(serial):
        raise ValueError("iPhone UDID is not explicitly configured in this engine")
    try:
        from kraken_ios import AppiumDevice
    except ImportError as exc:
        raise RuntimeError(
            "Install Kraken packages/ios-device in the execution engine environment"
        ) from exc
    return AppiumDevice(serial)


def probe_ios(serial):
    client = client_for(serial)
    try:
        client.attach()
        if client.request("GET", "/appium/device/is_locked"):
            raise RuntimeError("iPhone is locked; unlock it before execution")
        return client.info()
    finally:
        client.close()


class IOSAppiumDriver(BaseDeviceDriver):
    def __init__(self, device_id):
        self._device_id = device_id
        self.client = client_for(device_id)
        self._frame = None

    @property
    def device_id(self):
        return self._device_id

    @property
    def screen_size(self):
        return (self._frame["width"], self._frame["height"]) if self._frame else (0, 0)

    async def connect(self):
        await asyncio.to_thread(self.client.attach)

    async def disconnect(self):
        self.client.close()  # The node owns the session; never delete it here.

    async def get_screen_data(self, skip_settling=False):
        await self.connect()
        frame = await asyncio.to_thread(self.client.screenshot)
        xml = await asyncio.to_thread(self.client.source)
        geometry = await asyncio.to_thread(self.client.geometry)
        if geometry["viewport"] != frame["viewport"]:
            raise RuntimeError("iPhone rotated during observation; capture a new frame")
        sx, sy = frame["width"] / geometry["width"], frame["height"] / geometry["height"]
        elements = []
        root = ET.fromstring(xml)
        for item in root.iter():
            a = item.attrib
            if not all(k in a for k in ("x", "y", "width", "height")):
                continue
            if a.get("visible") == "false":
                continue
            x, y = (
                (float(a["x"]) - geometry.get("x", 0)) * sx,
                (float(a["y"]) - geometry.get("y", 0)) * sy,
            )
            w, h = float(a["width"]) * sx, float(a["height"]) * sy
            elements.append(
                {
                    "resource_id": a.get("name", ""),
                    "text": a.get("label") or a.get("value", ""),
                    "class": a.get("type", item.tag),
                    "bounds": f"[{round(x)},{round(y)}][{round(x + w)},{round(y + h)}]",
                    "clickable": a.get("enabled", "false"),
                    "visible": a.get("visible", "true"),
                    "focused": a.get("focused", "false"),
                }
            )
        self._frame = frame
        return ScreenData(
            screenshot_bytes=base64.b64decode(frame["png"]),
            screenshot_base64=frame["png"],
            ui_hierarchy_xml=xml,
            ui_elements=elements,
            width=frame["width"],
            height=frame["height"],
            platform="ios",
        )

    async def _input(self, payload):
        await self.connect()
        await asyncio.to_thread(self.client.execute, payload)
        return True

    async def tap(self, x, y, duration_ms=100, times=1, delay_ms=100):
        if not self._frame:
            await self.get_screen_data()
        width, height = self.screen_size
        for i in range(times):
            await self._input(
                {
                    "kind": "tap",
                    "x": x / width,
                    "y": y / height,
                    "viewport": self._frame["viewport"],
                    "hold_ms": duration_ms,
                }
            )
            if i + 1 < times:
                await asyncio.sleep(delay_ms / 1000)
        return True

    async def long_press(self, x, y, duration_ms=1000):
        return await self.tap(x, y, duration_ms=duration_ms)

    async def swipe(self, start_x, start_y, end_x, end_y, duration_ms=800, hold_ms=0):
        if not self._frame:
            await self.get_screen_data()
        width, height = self.screen_size
        return await self._input(
            {
                "kind": "swipe",
                "x": start_x / width,
                "y": start_y / height,
                "x2": end_x / width,
                "y2": end_y / height,
                "duration_ms": duration_ms,
                "hold_ms": hold_ms,
                "viewport": self._frame["viewport"],
            }
        )

    async def swipe_direction(self, direction, duration_ms=800):
        if not self._frame:
            await self.get_screen_data()
        direction = getattr(direction, "value", direction)
        points = {
            "up": (0.5, 0.8, 0.5, 0.2),
            "down": (0.5, 0.2, 0.5, 0.8),
            "left": (0.8, 0.5, 0.2, 0.5),
            "right": (0.2, 0.5, 0.8, 0.5),
        }[direction]
        width, height = self.screen_size
        return await self.swipe(
            *(round(p * (width if i % 2 == 0 else height)) for i, p in enumerate(points)),
            duration_ms=duration_ms,
        )

    async def perform_gesture(self, phases):
        from artemis.mcp.gestures import validate_phases

        phases = validate_phases(phases)
        if not self._frame:
            await self.get_screen_data()
        geometry = await asyncio.to_thread(self.client.geometry)
        if geometry["viewport"] != self._frame["viewport"]:
            raise RuntimeError("iPhone orientation changed; capture a new frame")

        def point(p):
            return {
                "x": round(p[0] / 1000 * (geometry["width"] - 1) + geometry.get("x", 0)),
                "y": round(p[1] / 1000 * (geometry["height"] - 1) + geometry.get("y", 0)),
            }

        if phases[0].get("kind") == "long_press_drag":
            p = phases[0]
            if p.get("control_points"):
                raise NotImplementedError(
                    "iOS supports straight continuous drags; Bezier paths are not enabled"
                )
            actions = [
                {"type": "pointerMove", "duration": 0, "origin": "viewport", **point(p["start"])},
                {"type": "pointerDown", "button": 0},
                {"type": "pause", "duration": p.get("hold_ms", 1000)},
                {
                    "type": "pointerMove",
                    "duration": p["duration_ms"],
                    "origin": "viewport",
                    **point(p["end"]),
                },
                {"type": "pause", "duration": p.get("release_delay_ms", 0)},
            ]
        else:
            if any(
                len(p["pointers"]) != 1 or p["pointers"][0].get("control_points") for p in phases
            ):
                raise NotImplementedError(
                    "iOS currently supports one continuous touch pointer without Bezier controls"
                )
            actions = [
                {
                    "type": "pointerMove",
                    "duration": 0,
                    "origin": "viewport",
                    **point(phases[0]["pointers"][0]["path"][0]),
                },
                {"type": "pointerDown", "button": 0},
            ]
            for phase in phases:
                path = phase["pointers"][0]["path"]
                if len(path) == 1:
                    actions.append({"type": "pause", "duration": phase["duration_ms"]})
                else:
                    for i, p in enumerate(path[1:]):
                        duration = phase["duration_ms"] // (len(path) - 1)
                        if i == len(path) - 2:
                            duration += phase["duration_ms"] % (len(path) - 1)
                        actions.append(
                            {
                                "type": "pointerMove",
                                "duration": duration,
                                "origin": "viewport",
                                **point(p),
                            }
                        )
        actions.append({"type": "pointerUp", "button": 0})
        await asyncio.to_thread(self.client.actions, actions)
        return {
            "success": True,
            "status": "completed",
            "release_confirmed": True,
            "platform": "ios",
        }

    async def input_text(self, text, clear_existing=True):
        await self.connect()
        if clear_existing:
            element = await asyncio.to_thread(self.client.request, "GET", "/element/active")
            eid = element["element-6066-11e4-a52e-4f735466cecf"]
            await asyncio.to_thread(self.client.request, "POST", f"/element/{eid}/clear", {})
        return await self._input({"kind": "text", "text": text})

    async def press_key(self, key):
        return await self._input({"kind": "key", "key": str(getattr(key, "value", key)).upper()})

    async def launch_app(self, package_name):
        return await self._input(
            {"kind": "device_command", "command": "app launch " + package_name}
        )

    async def stop_app(self, package_name):
        return await self._input(
            {"kind": "device_command", "command": "app terminate " + package_name}
        )

    async def get_current_package(self):
        await self.connect()
        return (await asyncio.to_thread(self.client.mobile, "activeAppInfo")).get("bundleId")

    async def execute_shell(self, command, timeout_seconds=15):
        raise NotImplementedError("iOS does not provide Android shell commands; use device actions")

    async def start_video_recording(self, output_dir: Path | None = None):
        raise NotImplementedError(
            "iOS preview is not an execution recording; step screenshots are available"
        )

    async def stop_video_recording(self):
        return None
