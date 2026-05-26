from typing import List
from playwright.async_api import Page
import structlog
from .base import BaseScraper
from ..models.schemas import ProductCreate, StoreEnum

log = structlog.get_logger()


class WalmartScraper(BaseScraper):
    store_name = "walmart"
    BASE_URL = "https://www.walmart.com"

    async def _search(self, page: Page, query: str) -> List[ProductCreate]:
        url = f"{self.BASE_URL}/search?q={query.replace(' ', '+')}"
        await page.goto(url, wait_until="domcontentloaded")
        await page.wait_for_timeout(2500)

        if "blocked" in (await page.title()).lower():
            log.warning("walmart_blocked")
            return []

        products = []
        cards = await page.query_selector_all('[data-item-id]')

        if not cards:
            cards = await page.query_selector_all('[data-testid="list-view"] > div')

        for card in cards[:10]:
            try:
                product = await self._parse_card(card)
                if product:
                    products.append(product)
            except Exception as e:
                log.debug("walmart_parse_error", error=str(e))
                continue

        return products

    async def _parse_card(self, card) -> ProductCreate | None:
        title_el = await card.query_selector('[data-testid="product-title"], .w_hhSp span')
        if not title_el:
            return None
        title = await title_el.inner_text()
        if not title.strip():
            return None

        link_el = await card.query_selector('a[link-identifier]')
        if not link_el:
            link_el = await card.query_selector('a[href*="/ip/"]')
        href = await link_el.get_attribute("href") if link_el else None
        url = f"{self.BASE_URL}{href}" if href and href.startswith("/") else href or ""

        price_el = await card.query_selector('[itemprop="price"], [data-testid="price-wrap"] .w_iUH7')
        price = None
        if price_el:
            price_text = await price_el.inner_text()
            price = self._safe_float(price_text)

        was_price_el = await card.query_selector('.w_Cs')
        original_price = None
        if was_price_el:
            was_text = await was_price_el.inner_text()
            if "was" in was_text.lower():
                original_price = self._safe_float(was_text)

        discount_percent = None
        if price and original_price and original_price > price:
            discount_percent = round((original_price - price) / original_price * 100, 1)

        rating_el = await card.query_selector('.w_iUH7[data-testid="product-ratings"]')
        rating = None
        if not rating_el:
            rating_el = await card.query_selector('[data-testid="reviews"] span')
        if rating_el:
            rating_text = await rating_el.inner_text()
            rating = self._safe_float(rating_text.split(" ")[0])

        review_el = await card.query_selector('[data-testid="reviews-count"]')
        review_count = None
        if review_el:
            review_count = self._safe_int(await review_el.inner_text())

        image_el = await card.query_selector('img[data-testid="product-image"]')
        if not image_el:
            image_el = await card.query_selector('img')
        image_url = await image_el.get_attribute("src") if image_el else None

        shipping_el = await card.query_selector('[data-testid="shipping"]')
        free_shipping = False
        delivery_date = None
        if shipping_el:
            shipping_text = (await shipping_el.inner_text()).lower()
            free_shipping = "free" in shipping_text
            delivery_date = await shipping_el.inner_text()

        return ProductCreate(
            title=title.strip(),
            store=StoreEnum.walmart,
            url=url,
            price=price,
            original_price=original_price,
            discount_percent=discount_percent,
            rating=rating,
            review_count=review_count,
            image_url=image_url,
            free_shipping=free_shipping,
            delivery_date=delivery_date,
        )
