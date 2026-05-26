from typing import List
from playwright.async_api import Page
import structlog
from .base import BaseScraper
from ..models.schemas import ProductCreate, StoreEnum

log = structlog.get_logger()


class BestBuyScraper(BaseScraper):
    store_name = "bestbuy"
    BASE_URL = "https://www.bestbuy.com"

    async def _search(self, page: Page, query: str) -> List[ProductCreate]:
        url = f"{self.BASE_URL}/site/searchpage.jsp?st={query.replace(' ', '+')}"
        await page.goto(url, wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)

        products = []
        cards = await page.query_selector_all(".sku-item")

        if not cards:
            cards = await page.query_selector_all('[data-testid="sku-item"]')

        for card in cards[:10]:
            try:
                product = await self._parse_card(card)
                if product:
                    products.append(product)
            except Exception as e:
                log.debug("bestbuy_parse_error", error=str(e))
                continue

        return products

    async def _parse_card(self, card) -> ProductCreate | None:
        title_el = await card.query_selector(".sku-title h4, .sku-header a")
        if not title_el:
            return None
        title = await title_el.inner_text()

        link_el = await card.query_selector(".sku-title a, .sku-header a")
        href = await link_el.get_attribute("href") if link_el else None
        url = f"{self.BASE_URL}{href}" if href and href.startswith("/") else href or ""

        price_el = await card.query_selector("[data-testid='customer-price'] span, .priceView-customer-price span")
        price = None
        if price_el:
            price = self._safe_float(await price_el.inner_text())

        regular_price_el = await card.query_selector(".pricing-price__regular-price span")
        original_price = None
        if regular_price_el:
            original_price = self._safe_float(await regular_price_el.inner_text())

        saving_el = await card.query_selector(".pricing-price__savings-percentage")
        discount_percent = None
        if saving_el:
            saving_text = await saving_el.inner_text()
            discount_percent = self._safe_float(saving_text.replace("%", "").replace("Save", "").strip())

        rating_el = await card.query_selector(".c-ratings-reviews-mini .ugc-ratings-reviews")
        rating = None
        if rating_el:
            aria = await rating_el.get_attribute("aria-label")
            if aria:
                rating = self._safe_float(aria.split("out")[0].strip())

        review_el = await card.query_selector(".c-ratings-reviews-mini .c-reviews")
        review_count = None
        if review_el:
            review_count = self._safe_int(await review_el.inner_text())

        image_el = await card.query_selector(".product-image img")
        image_url = None
        if image_el:
            image_url = await image_el.get_attribute("src") or await image_el.get_attribute("data-src")

        shipping_el = await card.query_selector(".fulfillment-fulfillment-summary, [data-testid='fulfillment-add-to-cart-button']")
        delivery_date = None
        free_shipping = False
        if shipping_el:
            shipping_text = (await shipping_el.inner_text()).lower()
            free_shipping = "free" in shipping_text
            delivery_date = await shipping_el.inner_text()

        availability_el = await card.query_selector(".fulfillment-add-to-cart-button button")
        availability = None
        if availability_el:
            availability = await availability_el.inner_text()

        return ProductCreate(
            title=title.strip(),
            store=StoreEnum.bestbuy,
            url=url,
            price=price,
            original_price=original_price,
            discount_percent=discount_percent,
            rating=rating,
            review_count=review_count,
            image_url=image_url,
            delivery_date=delivery_date,
            free_shipping=free_shipping,
            availability=availability,
        )
