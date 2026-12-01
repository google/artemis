"""Per-attempt Playwright browser, with no persistent user profile or ADB dependency."""

import base64
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import os
import sys
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit
from xml.etree.ElementTree import Element, SubElement, tostring

from pydantic import BaseModel, ConfigDict, Field, field_validator

from artemis.drivers.base import BaseDeviceDriver, ScreenData


class BrowserConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")
    headless: bool = True
    url: str = Field(max_length=2048)
    engine: Literal["chromium", "firefox", "webkit"] = "chromium"
    width: int = Field(default=1440, ge=320, le=3840)
    height: int = Field(default=900, ge=240, le=2160)

    @field_validator("url")
    @classmethod
    def valid_url(cls, value):
        parsed = urlsplit(value)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username
            or parsed.password
        ):
            raise ValueError("Use an HTTP(S) URL without embedded credentials")
        return value

    @classmethod
    def from_env(cls):
        return cls.model_validate_json(os.environ["ARTEMIS_BROWSER_CONFIG"])


def browser_slots():
    return [s.strip() for s in os.getenv("ARTEMIS_BROWSER_SLOTS", "").split(",") if s.strip()]


def headed_slots():
    slots = [
        s.strip() for s in os.getenv("ARTEMIS_BROWSER_HEADED_SLOTS", "").split(",") if s.strip()
    ]
    if not set(slots) <= set(browser_slots()):
        raise ValueError("Headed slots must be included in ARTEMIS_BROWSER_SLOTS")
    return slots


def slot_headless(serial):
    return serial not in headed_slots()


def slot_available(serial):
    return slot_headless(serial) or sys.platform != "linux" or bool(os.getenv("DISPLAY"))


def configured_browser(serial):
    return bool(serial and serial in browser_slots())


@lru_cache(maxsize=1)
def installed_engines():
    # The inventory is also called from async routes. Keep the sync Playwright probe
    # off their loop; installation changes require an engine restart.
    def inspect():
        try:
            from playwright.sync_api import sync_playwright

            with sync_playwright() as p:
                return [
                    name
                    for name in ("chromium", "firefox", "webkit")
                    if Path(getattr(p, name).executable_path).is_file()
                ]
        except Exception:
            return []

    with ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(inspect).result()


class BrowserDriver(BaseDeviceDriver):
    def __init__(self, serial, options=None, context=None):
        self.serial = serial
        self.execution_context = context
        self.options = options or BrowserConfig.from_env()
        self.playwright = self.browser = self.context = self.page = None
        self.events = []

    @property
    def device_id(self):
        return self.serial

    @property
    def screen_size(self):
        return self.options.width, self.options.height

    def record(self, kind, message):
        # Bounded diagnostics; request/response bodies, headers and cookies are never collected.
        if len(self.events) < 200:
            self.events.append({"kind": kind, "message": str(message)[:1000]})

    def bind_page(self, page):
        page.on("pageerror", lambda error: self.record("page_error", error))
        page.on(
            "console",
            lambda message: (
                self.record("console", message.text) if message.type == "error" else None
            ),
        )
        page.on(
            "requestfailed",
            lambda req: self.record(
                "request_failed", f"{req.method} {urlsplit(req.url).path}: {req.failure}"
            ),
        )
        page.on(
            "response",
            lambda res: (
                self.record("http_error", f"{res.status} {urlsplit(res.url).path}")
                if res.status >= 400
                else None
            ),
        )
        # Native dialogs otherwise block all subsequent actions. Default dismissal is
        # explicit evidence; tests needing acceptance configure the next dialog action.
        page.on("dialog", self.handle_dialog)

    async def handle_dialog(self, dialog):
        self.record("dialog", f"{dialog.type}: {dialog.message}")
        mode, text = getattr(self, "next_dialog", ("dismiss", ""))
        self.next_dialog = ("dismiss", "")
        if mode == "accept":
            await dialog.accept(text)
        else:
            await dialog.dismiss()

    async def connect(self):
        if self.context is not None:
            if not self.browser.is_connected() or self.page.is_closed():
                raise RuntimeError("Browser session was lost; a new attempt is required")
            return
        from playwright.async_api import async_playwright

        self.playwright = await async_playwright().start()
        try:
            self.browser = await getattr(self.playwright, self.options.engine).launch(
                headless=self.options.headless
            )
            self.context = await self.browser.new_context(
                viewport={"width": self.options.width, "height": self.options.height},
                accept_downloads=False,
            )
            self.context.set_default_timeout(10000)
            self.context.set_default_navigation_timeout(30000)
            self.context.on("page", self.bind_page)
            self.page = await self.context.new_page()
            await self.page.goto(self.options.url, wait_until="domcontentloaded")
        except BaseException:
            await self.disconnect()
            raise

    async def disconnect(self):
        if self.execution_context and self.execution_context.data_engine:
            from artemis.utils.notes import save_note_content

            try:
                save_note_content(
                    self.execution_context.data_engine.base_dir,
                    "browser_diagnostics",
                    "\n".join(f"{e['kind']}: {e['message']}" for e in self.events),
                )
            except OSError:
                pass  # A failed diagnostic write must not leak the browser process.
        try:
            if self.context:
                await self.context.close()
        finally:
            try:
                if self.browser:
                    await self.browser.close()
            finally:
                if self.playwright:
                    await self.playwright.stop()
                self.page = self.context = self.browser = self.playwright = None

    async def get_screen_data(self, skip_settling=False):
        await self.connect()
        image = await self.page.screenshot(type="png", animations="disabled")
        # A read-only DOM snapshot supplies the same bounding boxes used by visual
        # fallback actions. Native semantic locators are preferred for normal forms.
        elements = await self.page.locator("body").evaluate("""body => Array.from(body.querySelectorAll('a,button,input,textarea,select,[role],label,h1,h2,h3,p')).map(e => {
          const r=e.getBoundingClientRect(); return {text:(e.getAttribute('aria-label')||e.innerText||e.getAttribute('placeholder')||'').slice(0,500),
          resource_id:e.getAttribute('data-testid')||e.id||'', class:e.tagName,
          bounds:`[${Math.round(r.x)},${Math.round(r.y)}][${Math.round(r.right)},${Math.round(r.bottom)}]`,
          center:[Math.round(r.x+r.width/2),Math.round(r.y+r.height/2)],
          clickable:String(e.matches('a,button,input,select,textarea,[role="button"]')),
          focused:String(e===document.activeElement),visible:r.width>0&&r.height>0&&r.bottom>0&&r.y<innerHeight};
        }).filter(e=>e.visible).slice(0,400)""")
        tree = Element("browser", url=self.page.url, title=await self.page.title())
        for element in elements:
            SubElement(tree, "node", {k: str(v) for k, v in element.items() if k != "center"})
        return ScreenData(
            screenshot_bytes=image,
            screenshot_base64=base64.b64encode(image).decode(),
            ui_hierarchy_xml=tostring(tree, encoding="unicode"),
            ui_elements=elements,
            width=self.options.width,
            height=self.options.height,
            platform="browser",
        )

    async def tap(self, x, y, duration_ms=100, times=1, delay_ms=100):
        await self.connect()
        await self.page.mouse.click(x, y, click_count=times, delay=delay_ms)
        return True

    async def long_press(self, x, y, duration_ms=1000):
        await self.connect()
        await self.page.mouse.click(x, y, delay=duration_ms)
        return True

    async def swipe(self, start_x, start_y, end_x, end_y, duration_ms=800):
        await self.connect()
        await self.page.mouse.move(start_x, start_y)
        await self.page.mouse.down()
        try:
            await self.page.mouse.move(end_x, end_y, steps=20)
        finally:
            await self.page.mouse.up()
        return True

    async def swipe_direction(self, direction, duration_ms=800):
        await self.connect()
        delta = {"up": (0, 600), "down": (0, -600), "left": (600, 0), "right": (-600, 0)}[
            str(direction)
        ]
        await self.page.mouse.wheel(*delta)
        return True

    async def input_text(self, text, clear_existing=True):
        await self.connect()
        await self.page.locator(":focus").fill(
            text
        ) if clear_existing else await self.page.keyboard.insert_text(text)
        return True

    async def press_key(self, key):
        await self.connect()
        keys = {"enter": "Enter", "delete": "Backspace", "back": "Escape"}
        await self.page.keyboard.press(keys.get(str(key), str(key)))
        return True

    async def get_current_package(self):
        await self.connect()
        return self.page.url

    async def launch_app(self, package_name):
        raise NotImplementedError("Use browser_action navigate with an HTTP(S) URL")

    async def stop_app(self, package_name):
        raise NotImplementedError("Browser lifecycle belongs to the execution attempt")

    async def execute_shell(self, command, timeout_seconds=15):
        raise NotImplementedError("Browser sessions cannot execute device shell commands")

    async def start_video_recording(self, output_dir=None):
        raise NotImplementedError("Browser reports capture step screenshots")

    async def stop_video_recording(self):
        return None
