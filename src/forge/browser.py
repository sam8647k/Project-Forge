"""Browser contract and optional Playwright adapter."""
from typing import Protocol
from forge.config import Settings
from forge.models import StepResult


class BrowserAgent(Protocol):
    async def start(self) -> None: ...
    async def open_chat(self) -> str: ...
    async def submit(self, prompt: str) -> StepResult: ...
    async def new_chat(self) -> str: ...
    async def close(self) -> None: ...


class PlaywrightBrowser:
    """Persistent user-owned browser context. No quota or access-control evasion."""
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._playwright = None
        self._context = None
        self._page = None
        self._conversation_id = "browser-session"

    async def start(self) -> None:
        required = (self.settings.site_input_selector, self.settings.site_send_selector,
                    self.settings.site_response_selector)
        if not all(required):
            raise RuntimeError("Configure input, send, and response selectors before live browser use")
        try:
            from playwright.async_api import async_playwright
        except ImportError as exc:
            raise RuntimeError("Install the browser extra: pip install -e '.[browser]'") from exc
        self._playwright = await async_playwright().start()
        self._context = await self._playwright.chromium.launch_persistent_context(
            user_data_dir=self.settings.browser_profile, headless=self.settings.browser_headless,
            args=["--disable-notifications"])
        self._page = self._context.pages[0] if self._context.pages else await self._context.new_page()
        await self._page.goto(self.settings.target_url, wait_until="domcontentloaded")

    async def open_chat(self) -> str:
        if self._page is None:
            raise RuntimeError("Browser not started")
        # Never submit into whichever old conversation happened to be left in the profile.
        if not self.settings.site_new_chat_selector:
            raise RuntimeError("Configure FORGE_SITE_NEW_CHAT_SELECTOR to guarantee a fresh conversation")
        return await self.new_chat()

    async def submit(self, prompt: str) -> StepResult:
        if self._page is None:
            raise RuntimeError("Browser not started")
        input_box = self._page.locator(self.settings.site_input_selector).first
        send_button = self._page.locator(self.settings.site_send_selector).first
        response = self._page.locator(self.settings.site_response_selector).last
        await input_box.wait_for(state="visible", timeout=self.settings.step_timeout_seconds * 1000)
        previous_text = await response.inner_text() if await response.count() else ""
        await input_box.fill(prompt)
        await send_button.click()
        try:
            await response.wait_for(state="visible", timeout=self.settings.step_timeout_seconds * 1000)
            await self._page.wait_for_function(
                """({selector, previous}) => {
                    const nodes = document.querySelectorAll(selector);
                    if (!nodes.length) return false;
                    const text = nodes[nodes.length - 1].innerText || '';
                    return text.trim().length > 0 && text !== previous;
                }""",
                arg={"selector": self.settings.site_response_selector, "previous": previous_text},
                timeout=self.settings.step_timeout_seconds * 1000)
            # Basic settling interval; production adapter should detect streaming completion explicitly.
            await self._page.wait_for_timeout(1000)
            text = (await response.inner_text()).strip()
        except Exception as exc:
            raise TimeoutError("Timed out waiting for response; verify site selectors and streaming behavior") from exc
        low = text.casefold()
        return StepResult(text=text, conversation_id=self._conversation_id,
            usage_exhausted=any(x in low for x in ("usage limit", "quota exceeded", "try again later")),
            requires_auth=any(x in low for x in ("sign in", "log in to continue")),
            blocked=any(x in low for x in ("captcha", "access denied", "too many requests")))

    async def new_chat(self) -> str:
        if self._page is None or not self.settings.site_new_chat_selector:
            raise RuntimeError("New-chat control not configured")
        await self._page.locator(self.settings.site_new_chat_selector).click()
        self._conversation_id = f"browser-conversation-{id(self)}"
        return self._conversation_id

    async def close(self) -> None:
        if self._context is not None:
            await self._context.close()
        if self._playwright is not None:
            await self._playwright.stop()
