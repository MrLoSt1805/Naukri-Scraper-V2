# # execution/jd_worker.py

# import asyncio
# from urllib.parse import urljoin

# from core.payload_finder import find_job_details
# from core.parser import parse_job
# from core.logger import setup_logger

# logger = setup_logger("jd_worker")

# BASE_URL = "https://www.naukri.com"
# JD_TIMEOUT = 5


# async def jd_worker(name, page, interceptor, queue, results):
#     logger.info(f"[{name}] JD worker started")

#     while True:
#         job = await queue.get()
#         if job is None:
#             queue.task_done()
#             break

#         job_id = job["job_id"]

#         try:
#             interceptor.reset()

#             jd_url = urljoin(BASE_URL, job["jd_url"])
#             await page.goto(jd_url, wait_until="domcontentloaded")

#             try:
#                 await asyncio.wait_for(
#                     interceptor.jd_event.wait(),
#                     timeout=JD_TIMEOUT
#                 )
#             except asyncio.TimeoutError:
#                 logger.warning(f"[{name}] JD API timeout | {job_id}")

#             job_details = find_job_details(interceptor.responses)

#             parsed = parse_job(
#                 search_job=job["search_job"],
#                 job_details=job_details,
#                 skills=job["skills"],
#                 location=job["location"],
#             )

#             logger.info(
#                 f"[{name}] JD LENGTH | job_id={job_id} | "
#                 f"{len(parsed.get('job_description', ''))}"
#             )

#             if parsed.get("job_description"):
#                 parsed["job_type"] = job["job_type"]
#                 results[job_id] = parsed
#                 logger.info(f"[{name}] JOB SAVED | {job_id}")
#             else:
#                 logger.warning(f"[{name}] EMPTY JD | {job_id}")

#         except Exception as e:
#             logger.error(f"[{name}] JD WORKER ERROR | {job_id} | {e}")

#         finally:
#             queue.task_done()



# execution/jd_worker.py

import asyncio
from urllib.parse import urljoin

from core.payload_finder import find_job_details
from core.parser import parse_job
from core.logger import setup_logger

logger = setup_logger("jd_worker")

BASE_URL = "https://www.naukri.com"
JD_TIMEOUT = 5


async def jd_worker(name, page, interceptor, queue, results):
    logger.info(f"[{name}] JD worker started")

    while True:
        job = await queue.get()
        if job is None:
            queue.task_done()
            break

        job_id = job.get("job_id")

        try:
            interceptor.reset()

            jd_url = urljoin(BASE_URL, job.get("jd_url", ""))
            await page.goto(jd_url, wait_until="domcontentloaded")

            # -------------------------------
            # WAIT FOR JD API (SOFT TIMEOUT)
            # -------------------------------
            try:
                await asyncio.wait_for(
                    interceptor.jd_event.wait(),
                    timeout=JD_TIMEOUT
                )
            except asyncio.TimeoutError:
                logger.warning(f"[{name}] JD API timeout | {job_id}")

            # -------------------------------
            # EXTRACT JD PAYLOAD
            # -------------------------------
            job_details = find_job_details(interceptor.responses)

            parsed = parse_job(
                search_job=job.get("search_job"),
                job_details=job_details,
                skills=job.get("skills", []),
                location=job.get("location", ""),
            )

            # -------------------------------
            # SAFE PARSE VALIDATION
            # -------------------------------
            if not parsed:
                logger.warning(f"[{name}] PARSE FAILED | {job_id}")
                continue

            jd_text = parsed.get("job_description", "")
            jd_len = len(jd_text)

            logger.info(
                f"[{name}] JD LENGTH | job_id={job_id} | {jd_len}"
            )

            # -------------------------------
            # SAVE ONLY VALID JD
            # -------------------------------
            if jd_len > 0:
                parsed["job_type"] = job.get("job_type")
                results[job_id] = parsed
                logger.info(f"[{name}] JOB SAVED | {job_id}")
            else:
                logger.warning(f"[{name}] EMPTY JD | {job_id}")

        except Exception as e:
            # REAL errors only (timeouts no longer land here)
            logger.error(
                f"[{name}] JD WORKER ERROR | {job_id} | {repr(e)}"
            )

        finally:
            queue.task_done()
