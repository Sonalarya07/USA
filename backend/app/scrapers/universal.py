"""
Universal scraper:
1. Search Google for a product query
2. Get top 10 result URLs
3. Visit each URL and extract product data using AI
"""
import asyncio
import sys
import random
import json
import re
from typing import List
import structlog
from playwright.async_api import async_playwright, Page
from openai import AsyncOpenAI

from ..models.schemas import ProductCreate, StoreEnum
from ..core.config import settings

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

log = structlog.get_logger()

# Domains to skip — not product pages
SKIP_DOMAINS = [
    "google.com", "youtube.com", "wikipedia.org", "reddit.com",
    "twitter.com", "facebook.com", "instagram.com", "pinterest.com",
    "quora.com", "linkedin.com", "yelp.com", "tripadvisor.com",
]

STORE_MAP = {
    # USA
    "amazon.com": StoreEnum.amazon,
    "walmart.com": StoreEnum.walmart,
    "bestbuy.com": StoreEnum.bestbuy,
    "target.com": StoreEnum.target,
    "ebay.com": StoreEnum.ebay,
    "costco.com": StoreEnum.costco,
    "newegg.com": StoreEnum.newegg,
    "macys.com": StoreEnum.macys,
    # India — major retailers
    "amazon.in": StoreEnum.amazon,
    "flipkart.com": StoreEnum.flipkart,
    "croma.com": StoreEnum.croma,
    "reliancedigital.in": StoreEnum.reliance_digital,
    "cashify.in": StoreEnum.cashify,
    "vijaysales.com": StoreEnum.vijay_sales,
    "meesho.com": StoreEnum.meesho,
    "myntra.com": StoreEnum.myntra,
    "snapdeal.com": StoreEnum.snapdeal,
    "tatacliq.com": StoreEnum.tatacliq,
    "jiomart.com": StoreEnum.jiomart,
    # India — other common sites (price comparison / brand / fintech)
    "bajajfinserv.in": StoreEnum.other,
    "bajajelectronics.com": StoreEnum.other,
    "91mobiles.com": StoreEnum.other,
    "smartprix.com": StoreEnum.other,
    "gadgets360.com": StoreEnum.other,
    "digit.in": StoreEnum.other,
    "samsung.com": StoreEnum.other,
    "apple.com": StoreEnum.other,
    "boat-lifestyle.com": StoreEnum.other,
    "noise.com": StoreEnum.other,
    "mi.com": StoreEnum.other,
    "oneplus.in": StoreEnum.other,
    "asus.com": StoreEnum.other,
    "lg.com": StoreEnum.other,
    "sony.co.in": StoreEnum.other,
}

def _detect_store(url: str) -> StoreEnum:
    for domain, store in STORE_MAP.items():
        if domain in url:
            return store
    return StoreEnum.other


async def _human_type(page: Page, selector: str, text: str):
    await page.click(selector)
    await asyncio.sleep(random.uniform(0.3, 0.6))
    await page.keyboard.press("Control+a")
    await page.keyboard.press("Delete")
    for char in text:
        await page.keyboard.type(char)
        await asyncio.sleep(random.uniform(0.04, 0.14))


async def get_google_urls(query: str, page: Page) -> List[str]:
    """Search Google India and return top 8 unique result URLs."""
    from urllib.parse import urlparse
    log.info("google_search", query=query)

    try:
        await page.goto("https://www.google.co.in", wait_until="domcontentloaded", timeout=20000)
        await asyncio.sleep(random.uniform(0.8, 1.4))

        # Accept cookies — wait for any navigation it triggers
        for selector in ['button:has-text("Accept all")', 'button:has-text("I agree")', '#L2AGLb']:
            try:
                btn = await page.query_selector(selector)
                if btn:
                    await btn.click()
                    # Wait for whatever navigation the cookie button causes
                    try:
                        await page.wait_for_load_state("domcontentloaded", timeout=5000)
                    except Exception:
                        pass
                    await asyncio.sleep(0.5)
                    break
            except Exception:
                pass

        # Type search query
        await _human_type(page, 'textarea[name="q"], input[name="q"]', query)
        await asyncio.sleep(random.uniform(0.4, 0.8))
        await page.keyboard.press("Enter")
        await page.wait_for_load_state("domcontentloaded", timeout=15000)
        await asyncio.sleep(random.uniform(1.5, 2.5))

        # Wait for search results container to appear
        for results_sel in ['#search', '#rso', 'div.g', 'h3']:
            try:
                await page.wait_for_selector(results_sel, timeout=5000)
                break
            except Exception:
                continue

        # Scroll — safe, ignore if context lost
        try:
            await page.evaluate("window.scrollBy(0, 400)")
            await asyncio.sleep(0.4)
        except Exception:
            pass

        # Extract result URLs — multiple selector strategies for different Google layouts
        urls = []
        all_selectors = [
            '#search a[href^="https://"]',
            '#rso a[href^="https://"]',
            'div.g a[href^="https://"]',
            '.yuRUbf a[href^="https://"]',
            'div[data-ved] h3 a[href^="https://"]',
            'a[jsname="UWckNb"]',
            'h3 a[href^="https://"]',
        ]
        result_links = []
        for sel in all_selectors:
            try:
                links = await page.query_selector_all(sel)
                if links:
                    result_links = links
                    log.info("google_selector_matched", selector=sel, count=len(links))
                    break
            except Exception:
                continue

        seen_domains = set()
        for link in result_links:
            try:
                href = await link.get_attribute("href")
                if not href or not href.startswith("http"):
                    continue
                href = href.split("#")[0].rstrip("?&")
                if any(skip in href for skip in SKIP_DOMAINS):
                    continue
                if "google." in href:
                    continue
                domain = urlparse(href).netloc
                if domain in seen_domains:
                    continue
                seen_domains.add(domain)
                urls.append(href)
                if len(urls) >= 8:
                    break
            except Exception:
                continue

        if not urls:
            # Save screenshot to debug what Google showed
            try:
                await page.screenshot(path="google_debug.png")
                log.warning("google_0_results_screenshot_saved", path="google_debug.png")
            except Exception:
                pass

        log.info("google_urls_found", count=len(urls), urls=urls[:3])
        return urls

    except Exception as e:
        log.warning("google_search_failed", error=str(e))
        return []


async def extract_product_from_page(url: str, query: str, page: Page) -> ProductCreate | None:
    """Visit a URL and extract product data using multiple strategies."""
    try:
        log.info("visiting", url=url[:70])
        await page.goto(url, wait_until="domcontentloaded", timeout=20000)
        await asyncio.sleep(random.uniform(1.0, 1.8))
        try:
            await page.evaluate("window.scrollBy(0, 400)")
            await asyncio.sleep(0.5)
        except Exception:
            pass

        store = _detect_store(url)

        # ── Strategy 1: JSON-LD structured data (most reliable) ──
        json_ld = await _extract_json_ld(page)
        if json_ld:
            product = _parse_json_ld(json_ld, url, store)
            if product and product.title and product.price:
                log.info("json_ld_success", url=url[:50], title=product.title[:40])
                product.image_url = product.image_url or await _get_main_image(page)
                return product

        # ── Strategy 2: Meta tags (og:price, og:title) ──
        meta = await _extract_meta_tags(page)

        # ── Strategy 3: Common CSS selectors across e-commerce sites ──
        title   = await _try_selectors(page, [
            'h1[itemprop="name"]', 'h1.product-title', 'h1.product_title',
            'h1.pdp-title', 'h1#productTitle', 'h1.x-item-title__mainTitle',
            '.product-name h1', '[data-testid="product-title"] h1',
            'h1', 'meta[property="og:title"]',
        ], attr="content") or meta.get("og:title") or await page.title()

        price   = await _try_price_selectors(page)
        orig_price = await _try_selectors(page, [
            '.original-price', '.was-price', '.strike-through',
            '[class*="original"]', '[class*="was-price"]',
            'span[data-was-price]', '.list-price',
        ])

        rating  = await _try_selectors(page, [
            '[itemprop="ratingValue"]', '.a-icon-alt',
            '[data-testid="rating"]', '.rating-value',
            'span.rating', '[class*="rating-value"]',
        ])

        reviews = await _try_selectors(page, [
            '[itemprop="reviewCount"]', '#acrCustomerReviewText',
            '[data-testid="review-count"]', '.reviews-count',
            '[class*="review-count"]', 'span.review-count',
        ])

        avail   = await _try_selectors(page, [
            '[itemprop="availability"]', '#availability span',
            '.in-stock', '.out-of-stock', '[class*="availability"]',
            '[data-testid="fulfillment"]',
        ])

        brand   = await _try_selectors(page, [
            '[itemprop="brand"]', '.brand-name', '#bylineInfo',
            '[data-testid="brand"]', '.product-brand',
        ])

        image_url = await _get_main_image(page)

        # Clean and convert values
        title_clean = _clean_text(title or "")
        if not title_clean or len(title_clean) < 4:
            return None

        price_f      = _parse_price(price)
        orig_price_f = _parse_price(orig_price)
        rating_f     = _parse_rating(rating or meta.get("rating", ""))
        reviews_i    = _parse_int(reviews)
        discount     = None
        if price_f and orig_price_f and orig_price_f > price_f:
            discount = round((orig_price_f - price_f) / orig_price_f * 100, 1)

        # ── Strategy 4: AI fallback if price still not found ──
        if not price_f and settings.openai_api_key:
            try:
                body_text = await page.evaluate("""() => {
                    ['script','style','nav','footer','header','aside'].forEach(t =>
                        document.querySelectorAll(t).forEach(e => e.remove()));
                    return document.body.innerText.slice(0, 2500);
                }""")
            except Exception:
                body_text = ""
            ai_data = await _ai_extract(url, title_clean, body_text, query, json_ld)
            price_f      = price_f      or ai_data.get("price")
            orig_price_f = orig_price_f or ai_data.get("original_price")
            rating_f     = rating_f     or ai_data.get("rating")
            reviews_i    = reviews_i    or ai_data.get("review_count")
            avail        = avail        or ai_data.get("availability")

        log.info("extracted", url=url[:50], title=title_clean[:40], price=price_f)

        return ProductCreate(
            title=title_clean[:500],
            store=store,
            url=url,
            price=price_f,
            original_price=orig_price_f,
            discount_percent=discount,
            rating=rating_f,
            review_count=reviews_i,
            image_url=image_url,
            availability=_clean_text(avail or ""),
            brand=_clean_text(brand or meta.get("brand", "") or ""),
            free_shipping=await _check_free_shipping(page),
            currency="INR",
        )

    except Exception as e:
        log.warning("extract_failed", url=url[:60], error=str(e))
        return None


async def _try_selectors(page: Page, selectors: list, attr: str | None = None) -> str | None:
    for sel in selectors:
        try:
            el = await page.query_selector(sel)
            if el:
                val = (await el.get_attribute(attr)) if attr else (await el.inner_text())
                val = (val or "").strip()
                if val:
                    return val
        except Exception:
            continue
    return None


async def _try_price_selectors(page: Page) -> str | None:
    selectors = [
        '[itemprop="price"]',
        '#priceblock_ourprice', '#priceblock_dealprice',
        '.a-price .a-offscreen', '.a-price-whole',
        '[data-testid="price"]', '.price-characteristic',
        'span.a-price', '[class*="price-current"]',
        '[class*="selling-price"]', '[class*="sale-price"]',
        '.product-price', '#price', '.offer-price',
        '[data-automation="buybox-price"]',
        'meta[property="product:price:amount"]',
    ]
    for sel in selectors:
        try:
            el = await page.query_selector(sel)
            if el:
                val = await el.get_attribute("content") or await el.get_attribute("data-price") or await el.inner_text()
                val = (val or "").strip()
                if val and re.search(r'\d', val):
                    return val
        except Exception:
            continue
    return None


async def _extract_meta_tags(page: Page) -> dict:
    meta = {}
    try:
        tags = await page.query_selector_all('meta[property], meta[name]')
        for tag in tags:
            prop = await tag.get_attribute("property") or await tag.get_attribute("name") or ""
            content = await tag.get_attribute("content") or ""
            if prop and content:
                meta[prop] = content
    except Exception:
        pass
    return meta


async def _check_free_shipping(page: Page) -> bool:
    try:
        text = await page.evaluate("() => document.body.innerText.toLowerCase().slice(0, 5000)")
        return bool(re.search(r'free\s+(shipping|delivery)', text))
    except Exception:
        return False


def _parse_json_ld(data: dict, url: str, store: StoreEnum) -> ProductCreate | None:
    try:
        name = data.get("name", "")
        if not name:
            return None

        price = None
        offers = data.get("offers", {})
        if isinstance(offers, list):
            offers = offers[0] if offers else {}
        if offers:
            price = _parse_price(str(offers.get("price", "")))

        rating = None
        agg = data.get("aggregateRating", {})
        if agg:
            rating = float(agg.get("ratingValue", 0) or 0) or None

        reviews = None
        if agg:
            reviews = _parse_int(str(agg.get("reviewCount", "")))

        image = data.get("image", "")
        if isinstance(image, list):
            image = image[0] if image else ""
        if isinstance(image, dict):
            image = image.get("url", "")

        brand = data.get("brand", {})
        if isinstance(brand, dict):
            brand = brand.get("name", "")

        return ProductCreate(
            title=name[:500],
            store=store,
            url=url,
            price=price,
            rating=rating,
            review_count=reviews,
            image_url=image or None,
            brand=brand or None,
            availability=str(offers.get("availability", "")).split("/")[-1] if offers else None,
            currency="INR",
        )
    except Exception:
        return None


def _parse_price(text: str | None) -> float | None:
    if not text:
        return None
    s = str(text).strip()
    # Strip currency symbols (including ₹, Rs, INR) and whitespace
    s = re.sub(r'[₹$£€]|Rs\.?|INR', '', s, flags=re.IGNORECASE).strip()
    # Remove all commas (handles both 1,234.56 and Indian 1,23,456)
    s = s.replace(",", "")
    match = re.search(r'\d+\.?\d*', s)
    if match:
        try:
            return float(match.group(0))
        except ValueError:
            pass
    return None


def _parse_rating(text: str | None) -> float | None:
    if not text:
        return None
    match = re.search(r'(\d+\.?\d*)\s*(?:out of\s*5|\/5|stars)?', str(text), re.IGNORECASE)
    if match:
        try:
            val = float(match.group(1))
            return val if 0 < val <= 5 else None
        except ValueError:
            pass
    return None


def _parse_int(text: str | None) -> int | None:
    if not text:
        return None
    cleaned = re.sub(r'[^\d]', '', str(text))
    try:
        return int(cleaned) if cleaned else None
    except ValueError:
        return None


def _clean_text(text: str) -> str:
    return " ".join(text.split()).strip()


async def _extract_json_ld(page: Page) -> dict:
    """Extract JSON-LD structured product data from page."""
    try:
        scripts = await page.query_selector_all('script[type="application/ld+json"]')
        for script in scripts:
            content = await script.inner_text()
            data = json.loads(content)
            items = data if isinstance(data, list) else [data]
            for item in items:
                if item.get("@type") in ("Product", "ItemPage"):
                    return item
    except Exception:
        pass
    return {}


async def _get_main_image(page: Page) -> str | None:
    """Get the main product image."""
    for selector in [
        'meta[property="og:image"]',
        'img[id*="main"], img[class*="main-image"], img[class*="product-image"]',
        'img[data-zoom-image], img[data-large-image]',
    ]:
        try:
            el = await page.query_selector(selector)
            if el:
                src = await el.get_attribute("content") or await el.get_attribute("src")
                if src and src.startswith("http"):
                    return src
        except Exception:
            pass
    return None


async def _ai_extract(url: str, title: str, body_text: str, query: str, json_ld: dict) -> dict:
    """Use GPT-4o-mini to extract structured product data from page content."""
    if not settings.openai_api_key:
        return _regex_extract(title, body_text)

    client = AsyncOpenAI(api_key=settings.openai_api_key)

    prompt = f"""Extract product information from this webpage content.
User searched for: "{query}"
Page URL: {url}
Page Title: {title}
Structured Data: {json.dumps(json_ld)[:500]}
Page Content:
{body_text[:2000]}

Return ONLY a JSON object with these fields (use null if not found):
{{
  "title": "full product name",
  "price": 99.99,
  "original_price": 129.99,
  "discount_percent": 23.0,
  "rating": 4.5,
  "review_count": 1234,
  "availability": "In Stock",
  "delivery": "Free delivery in 2 days",
  "free_shipping": true,
  "brand": "BrandName",
  "warranty": "1 year",
  "return_policy": "30 days",
  "specs": {{"Color": "Black", "Size": "XL"}}
}}"""

    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400,
            temperature=0.1,
            response_format={"type": "json_object"},
            timeout=15,
        )
        return json.loads(response.choices[0].message.content or "{}")
    except Exception as e:
        log.debug("ai_extract_failed", error=str(e))
        return _regex_extract(title, body_text)


def _regex_extract(title: str, text: str) -> dict:
    """Fallback: regex-based extraction without AI."""
    result = {"title": title}

    # Find price — handle both ₹/Rs (Indian) and $ (US) formats
    prices_raw = re.findall(r'(?:₹|Rs\.?\s*|\$)\s*([\d,]+(?:\.\d{1,2})?)', text)
    prices = []
    for p in prices_raw:
        try:
            prices.append(float(p.replace(",", "")))
        except ValueError:
            pass
    if prices:
        result["price"] = prices[0]
        if len(prices) > 1:
            p2 = prices[1]
            if p2 > result["price"]:
                result["original_price"] = p2

    # Rating
    rating_match = re.search(r'(\d\.\d)\s*(?:out of 5|\/5|\s*stars)', text, re.IGNORECASE)
    if rating_match:
        result["rating"] = float(rating_match.group(1))

    # Free shipping
    result["free_shipping"] = bool(re.search(r'free\s+shipping|free\s+delivery', text, re.IGNORECASE))

    return result


async def universal_search(query: str, headless: bool = False) -> List[ProductCreate]:
    """Main entry point: search Google, visit top 10 sites, extract product data."""
    log.info("universal_search_start", query=query)

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=headless,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"],
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            viewport={"width": 1366, "height": 768},
            locale="en-IN",
            timezone_id="Asia/Kolkata",
        )
        await context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', { get: () => undefined });"
        )

        # Step 1: Search Google India and get URLs
        search_page = await context.new_page()
        urls = await get_google_urls(query + " price India buy online", search_page)
        await search_page.close()

        if not urls:
            log.warning("no_urls_from_google")
            await context.close()
            await browser.close()
            return []

        # Step 2: Visit URLs 2 at a time (visible in browser + reasonably fast)
        semaphore = asyncio.Semaphore(2)

        async def _visit(url: str) -> ProductCreate | None:
            async with semaphore:
                page = await context.new_page()
                try:
                    return await extract_product_from_page(url, query, page)
                except Exception as e:
                    log.warning("visit_failed", url=url[:60], error=str(e))
                    return None
                finally:
                    await page.close()

        tasks = [_visit(url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        products = [r for r in results if isinstance(r, ProductCreate) and r.title]

        await asyncio.sleep(1.0)  # let user see last page before closing
        await context.close()
        await browser.close()

    log.info("universal_search_done", query=query, count=len(products))
    return products
