"""
Human-like scraper — types slowly, scrolls naturally, adds random delays.
Goes directly to each store's search page.
"""
import asyncio
import random
import sys
from typing import List
import structlog
from playwright.async_api import async_playwright, Page, BrowserContext

from ..models.schemas import ProductCreate, StoreEnum

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

log = structlog.get_logger()


async def _human_type(page: Page, selector: str, text: str):
    """Type like a human — click, clear, type char by char with random delays."""
    await page.click(selector)
    await asyncio.sleep(random.uniform(0.3, 0.7))
    await page.keyboard.press("Control+a")
    await page.keyboard.press("Backspace")
    for char in text:
        await page.keyboard.type(char)
        await asyncio.sleep(random.uniform(0.05, 0.18))


async def _human_scroll(page: Page):
    """Scroll down naturally in steps."""
    for _ in range(random.randint(2, 4)):
        scroll_amount = random.randint(300, 600)
        await page.evaluate(f"window.scrollBy(0, {scroll_amount})")
        await asyncio.sleep(random.uniform(0.4, 0.9))


def _safe_float(value: str | None) -> float | None:
    if not value:
        return None
    cleaned = "".join(c for c in str(value) if c.isdigit() or c == ".")
    try:
        return float(cleaned) if cleaned else None
    except ValueError:
        return None


def _safe_int(value: str | None) -> int | None:
    if not value:
        return None
    cleaned = "".join(c for c in str(value) if c.isdigit())
    try:
        return int(cleaned) if cleaned else None
    except ValueError:
        return None


async def _make_context(playwright, headless: bool = False) -> tuple:
    browser = await playwright.chromium.launch(
        headless=headless,
        args=[
            "--no-sandbox",
            "--disable-blink-features=AutomationControlled",
            "--disable-infobars",
            "--disable-dev-shm-usage",
        ],
    )
    context = await browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        viewport={"width": 1366, "height": 768},
        locale="en-US",
        timezone_id="America/New_York",
        extra_http_headers={"Accept-Language": "en-US,en;q=0.9"},
    )
    await context.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
        Object.defineProperty(navigator, 'plugins', { get: () => [1,2,3,4,5] });
        window.chrome = { runtime: {} };
    """)
    return browser, context


# ─── AMAZON ───────────────────────────────────────────────────────────────────

async def scrape_amazon(query: str, headless: bool = False) -> List[ProductCreate]:
    products = []
    async with async_playwright() as p:
        browser, context = await _make_context(p, headless)
        page = await context.new_page()
        try:
            log.info("amazon_start", query=query)
            await page.goto("https://www.amazon.com", wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(random.uniform(1.0, 2.0))

            # Type in search box
            await _human_type(page, '#twotabsearchtextbox', query)
            await asyncio.sleep(random.uniform(0.3, 0.7))
            await page.keyboard.press("Enter")
            await page.wait_for_load_state("domcontentloaded")
            await asyncio.sleep(random.uniform(1.5, 2.5))

            if await page.query_selector("#captchacharacters"):
                log.warning("amazon_captcha")
                return []

            await _human_scroll(page)

            cards = await page.query_selector_all('[data-component-type="s-search-result"]')
            log.info("amazon_cards", count=len(cards))

            for card in cards[:8]:
                try:
                    # Skip sponsored
                    if await card.query_selector('.puis-sponsored-label-text'):
                        continue

                    title_el = await card.query_selector("h2 a span")
                    if not title_el:
                        continue
                    title = (await title_el.inner_text()).strip()

                    link_el = await card.query_selector("h2 a")
                    href = await link_el.get_attribute("href") if link_el else None
                    url = f"https://www.amazon.com{href}" if href and href.startswith("/") else href or ""

                    asin = await card.get_attribute("data-asin")

                    price_el = await card.query_selector(".a-price-whole")
                    frac_el = await card.query_selector(".a-price-fraction")
                    price = None
                    if price_el:
                        whole = (await price_el.inner_text()).replace(",", "")
                        frac = await frac_el.inner_text() if frac_el else "00"
                        price = _safe_float(f"{whole}.{frac}")

                    orig_el = await card.query_selector(".a-price.a-text-price span.a-offscreen")
                    original_price = _safe_float(await orig_el.inner_text()) if orig_el else None
                    discount = round((original_price - price) / original_price * 100, 1) if price and original_price and original_price > price else None

                    rating_el = await card.query_selector(".a-icon-alt")
                    rating = None
                    if rating_el:
                        rating = _safe_float((await rating_el.inner_text()).split(" ")[0])

                    review_el = await card.query_selector('[aria-label*="stars"] + span, .a-size-base.s-underline-text')
                    review_count = _safe_int((await review_el.inner_text()).replace(",", "")) if review_el else None

                    img_el = await card.query_selector(".s-image")
                    image_url = await img_el.get_attribute("src") if img_el else None

                    delivery_el = await card.query_selector("[data-cy='delivery-recipe'] .a-color-base, .a-color-success")
                    delivery = (await delivery_el.inner_text()).strip() if delivery_el else None

                    products.append(ProductCreate(
                        title=title, store=StoreEnum.amazon, url=url,
                        external_id=asin, price=price, original_price=original_price,
                        discount_percent=discount, rating=rating, review_count=review_count,
                        image_url=image_url, delivery_date=delivery, free_shipping="FREE" in (delivery or ""),
                    ))
                except Exception as e:
                    log.debug("amazon_card_error", error=str(e))
        except Exception as e:
            log.error("amazon_scrape_error", error=str(e))
        finally:
            await context.close()
            await browser.close()

    log.info("amazon_done", count=len(products))
    return products


# ─── WALMART ──────────────────────────────────────────────────────────────────

async def scrape_walmart(query: str, headless: bool = False) -> List[ProductCreate]:
    products = []
    async with async_playwright() as p:
        browser, context = await _make_context(p, headless)
        page = await context.new_page()
        try:
            log.info("walmart_start", query=query)
            await page.goto("https://www.walmart.com", wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(random.uniform(1.5, 2.5))

            search_sel = 'input[name="q"], input[placeholder*="Search"], #global-search-input'
            await _human_type(page, search_sel, query)
            await asyncio.sleep(random.uniform(0.4, 0.8))
            await page.keyboard.press("Enter")
            await page.wait_for_load_state("domcontentloaded")
            await asyncio.sleep(random.uniform(2.0, 3.0))

            await _human_scroll(page)

            cards = await page.query_selector_all('[data-item-id], [data-testid="list-view"] > div > div')
            log.info("walmart_cards", count=len(cards))

            for card in cards[:8]:
                try:
                    title_el = await card.query_selector('[data-testid="product-title"] span, .w_hhSp span, a span')
                    if not title_el:
                        continue
                    title = (await title_el.inner_text()).strip()
                    if not title or len(title) < 4:
                        continue

                    link_el = await card.query_selector('a[href*="/ip/"]')
                    href = await link_el.get_attribute("href") if link_el else None
                    url = f"https://www.walmart.com{href}" if href and href.startswith("/") else href or ""

                    price_el = await card.query_selector('[itemprop="price"], [data-automation="buybox-price"]')
                    price = None
                    if price_el:
                        price = _safe_float(await price_el.inner_text())

                    rating_el = await card.query_selector('[data-testid="product-ratings"] span, .stars-container')
                    rating = None
                    if rating_el:
                        rating = _safe_float((await rating_el.inner_text()).split(" ")[0])

                    img_el = await card.query_selector('img[data-testid="productTileImage"], img')
                    image_url = await img_el.get_attribute("src") if img_el else None

                    shipping_el = await card.query_selector('[data-testid="shipping-badge"], [data-testid="fulfillment-badge"]')
                    delivery = (await shipping_el.inner_text()).strip() if shipping_el else None
                    free_ship = "free" in (delivery or "").lower()

                    products.append(ProductCreate(
                        title=title, store=StoreEnum.walmart, url=url,
                        price=price, rating=rating, image_url=image_url,
                        delivery_date=delivery, free_shipping=free_ship,
                    ))
                except Exception as e:
                    log.debug("walmart_card_error", error=str(e))
        except Exception as e:
            log.error("walmart_scrape_error", error=str(e))
        finally:
            await context.close()
            await browser.close()

    log.info("walmart_done", count=len(products))
    return products


# ─── BEST BUY ─────────────────────────────────────────────────────────────────

async def scrape_bestbuy(query: str, headless: bool = False) -> List[ProductCreate]:
    products = []
    async with async_playwright() as p:
        browser, context = await _make_context(p, headless)
        page = await context.new_page()
        try:
            log.info("bestbuy_start", query=query)
            await page.goto("https://www.bestbuy.com", wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(random.uniform(1.0, 2.0))

            # Accept cookies if shown
            try:
                btn = await page.query_selector('button:has-text("Accept")')
                if btn:
                    await btn.click()
                    await asyncio.sleep(0.5)
            except Exception:
                pass

            search_sel = '#gh-search-input, input[name="st"], input[placeholder*="Search"]'
            await _human_type(page, search_sel, query)
            await asyncio.sleep(random.uniform(0.3, 0.6))
            await page.keyboard.press("Enter")
            await page.wait_for_load_state("domcontentloaded")
            await asyncio.sleep(random.uniform(1.5, 2.5))

            await _human_scroll(page)

            cards = await page.query_selector_all(".sku-item, li.sku-item")
            log.info("bestbuy_cards", count=len(cards))

            for card in cards[:8]:
                try:
                    title_el = await card.query_selector(".sku-title h4 a, .sku-header a")
                    if not title_el:
                        continue
                    title = (await title_el.inner_text()).strip()

                    link_el = await card.query_selector(".sku-title a, a.image-link")
                    href = await link_el.get_attribute("href") if link_el else None
                    url = f"https://www.bestbuy.com{href}" if href and href.startswith("/") else href or ""

                    price_el = await card.query_selector("[data-testid='customer-price'] span, .priceView-customer-price span")
                    price = _safe_float(await price_el.inner_text()) if price_el else None

                    rating_el = await card.query_selector(".c-ratings-reviews-mini .ugc-ratings-reviews")
                    rating = None
                    if rating_el:
                        aria = await rating_el.get_attribute("aria-label") or ""
                        rating = _safe_float(aria.split("out")[0].strip())

                    review_el = await card.query_selector(".c-ratings-reviews-mini .c-reviews")
                    review_count = _safe_int(await review_el.inner_text()) if review_el else None

                    img_el = await card.query_selector(".product-image img, img.product-image")
                    image_url = await img_el.get_attribute("src") if img_el else None

                    avail_el = await card.query_selector(".fulfillment-add-to-cart-button button")
                    availability = (await avail_el.inner_text()).strip() if avail_el else "Check Availability"

                    products.append(ProductCreate(
                        title=title, store=StoreEnum.bestbuy, url=url,
                        price=price, rating=rating, review_count=review_count,
                        image_url=image_url, availability=availability,
                    ))
                except Exception as e:
                    log.debug("bestbuy_card_error", error=str(e))
        except Exception as e:
            log.error("bestbuy_scrape_error", error=str(e))
        finally:
            await context.close()
            await browser.close()

    log.info("bestbuy_done", count=len(products))
    return products
