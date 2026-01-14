# core/network_guard.py

import asyncio
from core.logger import setup_logger

logger = setup_logger("network_guard")

NETWORK_ERRORS = [
    "ERR_INTERNET_DISCONNECTED",
    "net::ERR",
    "Timeout",
    "Target closed",
    "Navigation failed",
]


def is_network_error(exc: Exception) -> bool:
    return any(e in str(exc) for e in NETWORK_ERRORS)


async def run_with_network_guard(coro, label="network-op", delay=5):
    """
    Waits indefinitely for network to return.
    Never exits. Never crashes.
    """
    while True:
        try:
            return await coro
        except Exception as e:
            if not is_network_error(e):
                raise e

            logger.warning(
                f"🌐 Network unavailable during {label}. Waiting..."
            )
            await asyncio.sleep(delay)
