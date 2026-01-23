# core/interceptor.py

import asyncio
import time
from core.logger import setup_logger
from playwright._impl._errors import Error as PlaywrightError

logger = setup_logger("interceptor")


class NetworkInterceptor:
    """
    Intercepts ONLY relevant Naukri API responses.
    Fully hardened against Playwright response GC errors.
    """

    def __init__(self):
        self.responses = []
        self.jd_event = asyncio.Event()
        self._last_log_ts = 0

    async def handle_response(self, response):
        url = response.url

        # 🔑 FAST URL FILTER
        if (
            "/jobapi/" not in url and
            "/search" not in url
        ):
            return

        ct = response.headers.get("content-type", "")
        if "application/json" not in ct:
            return

        try:
            data = await response.json()

        except PlaywrightError as e:
            # ✅ EXPECTED: response body already GC'd by Chromium
            logger.debug(
                f"Skipped JSON parse (response GC'd) | {url}"
            )
            return

        except Exception:
            logger.exception("Unexpected interceptor error")
            return

        # Store payload
        self.responses.append({
            "url": url,
            "json": data
        })

        # JD payload detection
        if "/jobapi/v4/job/" in url:
            self.jd_event.set()
            logger.debug(f"JD payload captured | {url}")

        # Search payload detection
        elif (
            "/jobapi/v2/search" in url or
            "/jobapi/v3/search" in url
        ):
            logger.debug(f"Search payload captured | {url}")

        # 🔹 Rate-limited heartbeat
        now = time.time()
        if now - self._last_log_ts > 15:
            logger.debug(
                f"Interceptor active | payloads={len(self.responses)}"
            )
            self._last_log_ts = now

    def reset(self):
        """
        Reset between SRP/JD navigations.
        """
        self.responses.clear()
        self.jd_event.clear()
