# core/payload_finder.py

from core.logger import setup_logger

logger = setup_logger("payload_finder")


def find_search_payload(responses):
    for r in responses:
        url = r.get("url", "")
        if "/jobapi/v3/search" in url or "/jobapi/v2/search" in url:
            try:
                data = r.get("json")
                if isinstance(data, dict) and "jobDetails" in data:
                    logger.info("SEARCH PAYLOAD FOUND ✔️")
                    return data
            except Exception:
                continue

    logger.warning("SEARCH PAYLOAD NOT FOUND ❌")
    return None


def find_job_details(responses):
    """
    🔥 CRITICAL:
    DO NOT filter by jobDescription here.
    Return the FULL payload and let parser handle structure.
    """

    for r in responses:
        url = r.get("url", "")
        if "/jobapi/v4/job/" in url:
            try:
                data = r.get("json")
                if isinstance(data, dict):
                    logger.info("JD PAYLOAD FOUND ✔️")
                    return data
            except Exception:
                continue

    logger.warning("JD PAYLOAD NOT FOUND ❌")
    return {}
