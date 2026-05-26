from abc import ABC, abstractmethod
from typing import List, Optional
import asyncio
import random
import structlog
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from tenacity import retry, stop_after_attempt, wait_exponential
from ..core.config import settings
from ..models.schemas import ProductCreate

log = structlog.get_logger()

DESKTOP_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
]


class BaseScraper(ABC):
    store_name: str = ""

    def __init__(self):
        self._browser: Optional[Browser] = None
        self._playwright = None

    async def _get_browser(self) -> Browser:
        if self._browser is None or not self._browser.is_connected():
            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-blink-features=AutomationControlled",
                    "--disable-dev-shm-usage",
                    "--disable-gpu",
                    "--window-size=1920,1080",
                ],
            )
        return self._browser

    async def _new_context(self) -> BrowserContext:
        browser = await self._get_browser()
        ua = random.choice(DESKTOP_AGENTS) if settings.user_agent_rotation else DESKTOP_AGENTS[0]
        context = await browser.new_context(
            user_agent=ua,
            viewport={"width": 1920, "height": 1080},
            locale="en-US",
            timezone_id="America/New_York",
            extra_http_headers={
                "Accept-Language": "en-US,en;q=0.9",
                "Accept-Encoding": "gzip, deflate, br",
            },
        )
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
            Object.defineProperty(navigator, 'plugins', { get: () => [1,2,3,4,5] });
            window.chrome = { runtime: {} };
        """)
        return context

    async def _get_page(self) -> tuple[BrowserContext, Page]:
        context = await self._new_context()
        page = await context.new_page()
        page.set_default_timeout(settings.scraping_timeout * 1000)
        return context, page

    async def close(self):
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def search(self, query: str) -> List[ProductCreate]:
        log.info("scraping", store=self.store_name, query=query)
        context, page = await self._get_page()
        try:
            results = await self._search(page, query)
            log.info("scraped", store=self.store_name, count=len(results))
            return results
        except Exception as e:
            log.error("scrape_error", store=self.store_name, error=str(e))
            raise
        finally:
            await context.close()

    @abstractmethod
    async def _search(self, page: Page, query: str) -> List[ProductCreate]:
        ...

    def _safe_float(self, value: str | None) -> Optional[float]:
        if not value:
            return None
        cleaned = "".join(c for c in str(value) if c.isdigit() or c == ".")
        try:
            return float(cleaned) if cleaned else None
        except ValueError:
            return None

    def _safe_int(self, value: str | None) -> Optional[int]:
        if not value:
            return None
        cleaned = "".join(c for c in str(value) if c.isdigit())
        try:
            return int(cleaned) if cleaned else None
        except ValueError:
            return None
