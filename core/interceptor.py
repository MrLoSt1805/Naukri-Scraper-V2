# core/interceptor.py

import asyncio
import time
from core.logger import setup_logger
from playwright._impl._errors import Error as PlaywrightError

logger = setup_logger("interceptor")


class NetworkInterceptor:
    """
    Intercepts ONLY relevant Naukri API responses.
    Fully safe for temporary offline states.
    """

    def __init__(self):
        self.responses = []
        self.jd_event = asyncio.Event()
        self._last_log_ts = 0

    async def handle_response(self, response):
        try:
            url = response.url
        except Exception:
            return  # browser offline

        if "/jobapi/" not in url and "/search" not in url:
            return

        try:
            ct = response.headers.get("content-type", "")
            if "application/json" not in ct:
                return
        except Exception:
            return

        try:
            data = await response.json()
        except PlaywrightError:
            return
        except Exception:
            return

        self.responses.append({"url": url, "json": data})

        if "/jobapi/v4/job/" in url:
            self.jd_event.set()

        now = time.time()
        if now - self._last_log_ts > 15:
            logger.debug(
                f"Interceptor active | payloads={len(self.responses)}"
            )
            self._last_log_ts = now

    def reset(self):
        self.responses.clear()
        self.jd_event.clear()
