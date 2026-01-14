# execution/jd_fallback.py

from core.logger import setup_logger
from core.parser import clean_html
from config.settings import FALLBACK_WAIT_MS

logger = setup_logger("jd_fallback")

JD_SELECTORS = [
    "section[class*='job-desc']",
    "#jobDescriptionText",
    ".jd-desc",
]


async def fetch_jd_from_browser(browser, jd_url):
    page = await browser.new_page()
    try:
        await page.goto(
            jd_url,
            wait_until="domcontentloaded",
            timeout=15000
        )

        await page.wait_for_timeout(FALLBACK_WAIT_MS)

        for selector in JD_SELECTORS:
            el = await page.query_selector(selector)
            if el:
                html = await el.inner_html()
                text = clean_html(html)
                if text.strip():
                    return text

        return ""

    except Exception:
        return ""

    finally:
        await page.close()
