# core/browser.py

from playwright.async_api import async_playwright
from core.logger import setup_logger

logger = setup_logger("browser")


async def launch_browser(interceptor):
    logger.info("LAUNCHING BROWSER ✔️")

    playwright = await async_playwright().start()

    # -------------------------------
    # Chromium Launch (Python-safe new headless)
    # -------------------------------
    browser = await playwright.chromium.launch(
        headless=False,   # ✅ MUST be boolean in Python
        args=[
            "--headless=new",  # ✅ Chrome native new headless
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--disable-blink-features=AutomationControlled",
            "--disable-infobars",
            "--disable-features=IsolateOrigins,site-per-process",
        ],
    )

    # -------------------------------
    # Browser Context (Realistic Fingerprint)
    # -------------------------------
    context = await browser.new_context(
        viewport={"width": 1366, "height": 768},
        locale="en-IN",
        timezone_id="Asia/Kolkata",
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
    )

    # -------------------------------
    # Anti-Bot Stealth Patches
    # -------------------------------
    await context.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });

        window.chrome = {
            runtime: {}
        };

        Object.defineProperty(navigator, 'plugins', {
            get: () => [1, 2, 3, 4, 5]
        });

        Object.defineProperty(navigator, 'languages', {
            get: () => ['en-US', 'en']
        });
    """)

    page = await context.new_page()

    if interceptor:
        page.on("response", interceptor.handle_response)

    logger.info("BROWSER READY ✔️")
    return playwright, browser, page
