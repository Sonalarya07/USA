import asyncio
import sys
from typing import List
import structlog
from playwright.async_api import async_playwright, Page

from ..models.schemas import ProductCreate, StoreEnum

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

log = structlog.get_logger()

STORE_MAP = {
    "amazon": StoreEnum.amazon,
    "walmart": StoreEnum.walmart,
    "best buy": StoreEnum.bestbuy,
    "bestbuy": StoreEnum.bestbuy,
    "target": StoreEnum.target,
    "ebay": StoreEnum.ebay,
    "costco": StoreEnum.costco,
    "newegg": StoreEnum.newegg,
}


def _detect_store(url: str, seller: str) -> StoreEnum:
    combined = (url + " " + seller).lower()
    for key, store in STORE_MAP.items():
        if key in combined:
            return store
    return StoreEnum.amazon


def _safe_float(value: str | None) -> float | None:
    if not value:
        return None
    cleaned = "".join(c for c in str(value) if c.isdigit() or c == ".")
    try:
        return float(cleaned) if cleaned else None
    except ValueError:
        return None


async def scrape_google_shopping(query: str, headless: bool = False) -> List[ProductCreate]:
    log.info("google_shopping_scrape_start", query=query, headless=headless)
    products = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=headless,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"],
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            locale="en-US",
            viewport={"width": 1280, "height": 800},
        )
        page = await context.new_page()

        # Remove webdriver flag
        await page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        try:
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}&tbm=shop&hl=en&gl=us"
            log.info("navigating", url=url)
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            await page.wait_for_timeout(2000)

            # Accept cookies if prompted
            try:
                accept_btn = await page.query_selector('button:has-text("Accept all")')
                if accept_btn:
                    await accept_btn.click()
                    await page.wait_for_timeout(1000)
            except Exception:
                pass

            # Scroll to load more results
            await page.evaluate("window.scrollBy(0, 600)")
            await page.wait_for_timeout(1000)

            # Try multiple selectors for product cards
            cards = await page.query_selector_all('.sh-dgr__content, .sh-dlr__list-result, [data-docid], .KZmu8e')

            if not cards:
                cards = await page.query_selector_all('.u30d4')

            log.info("cards_found", count=len(cards))

            for card in cards[:15]:
                try:
                    product = await _parse_card(card, query)
                    if product:
                        products.append(product)
                except Exception as e:
                    log.debug("card_parse_error", error=str(e))
                    continue

            # If still no results, try text-based extraction
            if not products:
                products = await _fallback_extraction(page, query)

        except Exception as e:
            log.error("google_shopping_error", error=str(e))
        finally:
            await context.close()
            await browser.close()

    log.info("google_shopping_done", query=query, count=len(products))
    return products


async def _parse_card(card, query: str) -> ProductCreate | None:
    # Title
    title_el = await card.query_selector('h3, .tAxDx, .sh-np__click-target, [role="heading"]')
    if not title_el:
        return None
    title = (await title_el.inner_text()).strip()
    if not title or len(title) < 3:
        return None

    # Price
    price_el = await card.query_selector('.a8Pemb, .kHxwFf span, [aria-label*="$"], .T14wmb')
    price = None
    if price_el:
        price_text = await price_el.inner_text()
        price = _safe_float(price_text)

    # Seller / Store
    seller_el = await card.query_selector('.aULzUe, .E5ocAb, .IuHnof, .sh-np__seller-name')
    seller = ""
    if seller_el:
        seller = (await seller_el.inner_text()).strip()

    # Link
    link_el = await card.query_selector('a[href]')
    url = ""
    if link_el:
        href = await link_el.get_attribute("href")
        url = href or ""

    # Rating
    rating_el = await card.query_selector('.Rsc7Yb, .QIrs8 .Rsc7Yb, [aria-label*="stars"]')
    rating = None
    if rating_el:
        aria = await rating_el.get_attribute("aria-label") or await rating_el.inner_text()
        rating = _safe_float(aria.split(" ")[0])

    # Image
    img_el = await card.query_selector('img')
    image_url = None
    if img_el:
        image_url = await img_el.get_attribute("src")
        if image_url and image_url.startswith("data:"):
            image_url = None

    store = _detect_store(url, seller)

    return ProductCreate(
        title=title,
        store=store,
        url=url if url.startswith("http") else f"https://www.google.com{url}",
        price=price,
        rating=rating,
        seller_name=seller or None,
        image_url=image_url,
    )


async def _fallback_extraction(page: Page, query: str) -> List[ProductCreate]:
    """Last resort: grab any product-looking content from the page."""
    products = []
    try:
        items = await page.query_selector_all('div[data-sh-or], div.xcR77, .sh-pr__product-results-grid > div')
        for item in items[:10]:
            try:
                text = await item.inner_text()
                lines = [l.strip() for l in text.split("\n") if l.strip()]
                if not lines:
                    continue
                title = lines[0]
                price = None
                for line in lines:
                    if "$" in line:
                        price = _safe_float(line)
                        break
                if title and len(title) > 5:
                    products.append(ProductCreate(
                        title=title[:200],
                        store=StoreEnum.amazon,
                        url="https://www.google.com/search?tbm=shop&q=" + query.replace(" ", "+"),
                        price=price,
                    ))
            except Exception:
                continue
    except Exception:
        pass
    return products
