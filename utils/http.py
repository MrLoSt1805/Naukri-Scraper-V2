# utils/http.py

import aiohttp
from core.logger import setup_logger

logger = setup_logger("http")

HTTP_TIMEOUT = 20


async def fetch_json(session, url, proxy, headers):
    try:
        async with session.get(
            url,
            headers=headers,
            proxy=proxy,  # None is safe
            timeout=aiohttp.ClientTimeout(total=HTTP_TIMEOUT),
        ) as response:

            if response.status != 200:
                logger.warning(
                    f"HTTP {response.status} | {url}"
                )
                return {}

            return await response.json()

    except aiohttp.client_exceptions.InvalidURL as e:
        logger.error(f"INVALID PROXY URL ❌ proxy={proxy}", exc_info=True)
        return {}

    except Exception as e:
        logger.error(f"HTTP ERROR ❌ {url}", exc_info=True)
        return {}
