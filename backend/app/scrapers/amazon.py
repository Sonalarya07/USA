from typing import List
from playwright.async_api import Page
import structlog
from .base import BaseScraper
from ..models.schemas import ProductCreate, StoreEnum

log = structlog.get_logger()


class AmazonScraper(BaseScraper):
    store_name = "amazon"
    BASE_URL = "https://www.amazon.com"

    async def _search(self, page: Page, query: str) -> List[ProductCreate]:
        url = f"{self.BASE_URL}/s?k={query.replace(' ', '+')}&ref=nb_sb_noss"
        await page.goto(url, wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)

        # Handle CAPTCHA detection
        if await page.query_selector("#captchacharacters"):
            log.warning("amazon_captcha_detected")
            return []

        products = []
        cards = await page.query_selector_all('[data-component-type="s-search-result"]')

        for card in cards[:10]:
            try:
                product = await self._parse_card(page, card)
                if product:
                    products.append(product)
            except Exception as e:
                log.debug("amazon_parse_error", error=str(e))
                continue

        return products

    async def _parse_card(self, page: Page, card) -> ProductCreate | None:
        title_el = await card.query_selector("h2 a span")
        if not title_el:
            return None
        title = await title_el.inner_text()

        link_el = await card.query_selector("h2 a")
        href = await link_el.get_attribute("href") if link_el else None
        url = f"{self.BASE_URL}{href}" if href and href.startswith("/") else href or ""

        asin_el = await card.get_attribute("data-asin")

        price_whole = await card.query_selector(".a-price-whole")
        price_frac = await card.query_selector(".a-price-fraction")
        price = None
        if price_whole:
            whole_text = await price_whole.inner_text()
            frac_text = await price_frac.inner_text() if price_frac else "00"
            price = self._safe_float(f"{whole_text}.{frac_text}")

        original_price_el = await card.query_selector(".a-price.a-text-price span.a-offscreen")
        original_price = None
        if original_price_el:
            original_price = self._safe_float(await original_price_el.inner_text())

        discount_percent = None
        if price and original_price and original_price > price:
            discount_percent = round((original_price - price) / original_price * 100, 1)

        rating_el = await card.query_selector(".a-icon-star-small .a-icon-alt, [aria-label*='stars']")
        rating = None
        if rating_el:
            rating_text = await rating_el.inner_text()
            rating = self._safe_float(rating_text.split(" ")[0])

        review_el = await card.query_selector('[aria-label*="ratings"] span')
        review_count = None
        if review_el:
            review_text = await review_el.get_attribute("aria-label") or await review_el.inner_text()
            review_count = self._safe_int(review_text.replace(",", ""))

        image_el = await card.query_selector(".s-image")
        image_url = await image_el.get_attribute("src") if image_el else None

        delivery_el = await card.query_selector("[data-cy='delivery-recipe'] .a-color-base")
        delivery_date = await delivery_el.inner_text() if delivery_el else None

        sponsored_el = await card.query_selector(".puis-sponsored-label-text")
        if sponsored_el:
            return None

        return ProductCreate(
            title=title.strip(),
            store=StoreEnum.amazon,
            url=url,
            external_id=asin_el,
            price=price,
            original_price=original_price,
            discount_percent=discount_percent,
            rating=rating,
            review_count=review_count,
            image_url=image_url,
            delivery_date=delivery_date,
        )
