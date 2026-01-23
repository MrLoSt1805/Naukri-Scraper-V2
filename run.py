# import asyncio
# import time
# import subprocess
# import sys
# from datetime import datetime, timedelta
# from urllib.parse import urljoin, urlparse, parse_qs, urlencode, urlunparse

# from config.scraper_config import SEARCH_URL, SESSION_WARMUP_URL, PAGE_WAIT_MS
# from core.browser import launch_browser
# from core.interceptor import NetworkInterceptor
# from core.payload_finder import find_search_payload, find_job_details
# from core.parser import parse_job
# from core.csv_writer import save_csv
# from core.logger import setup_logger

# import analysis.pipeline as analysis_pipeline

# logger = setup_logger("runner")

# BASE_URL = "https://www.naukri.com"

# WFH_TYPE_MAP = {
#     0: "Onsite",
#     1: "Temp WFH",
#     2: "Remote",
#     3: "Hybrid"
# }

# WORK_MODES = [0, 1, 2, 3]
# MAX_PAGES = 5
# PIPELINE_PAGES = 3

# JD_TIMEOUT = 1.2
# JD_RETRY = 1

# SRP_RETRIES = 3
# SRP_RESET_EVERY = 20


# # ==================================================
# # NETWORK WAIT HELPER
# # ==================================================
# async def wait_if_network_down(exc, label="operation"):
#     msg = str(exc)
#     if any(x in msg for x in [
#         "ERR_INTERNET_DISCONNECTED",
#         "net::ERR",
#         "Timeout",
#         "Target closed"
#     ]):
#         logger.warning(f"🌐 Network down during {label}. Waiting...")
#         await asyncio.sleep(5)
#         return True
#     return False


# # ==================================================
# # UTILS
# # ==================================================
# def run_step(step_name: str, command: list):
#     logger.info(f"▶ START: {step_name}")
#     try:
#         subprocess.run(
#             command,
#             check=True,
#             stdout=sys.stdout,
#             stderr=sys.stderr
#         )
#         logger.info(f"✔ DONE: {step_name}")
#     except subprocess.CalledProcessError:
#         logger.error(f"❌ FAILED: {step_name}")
#         sys.exit(1)


# def build_search_url(base_url, page_no, wfh_type):
#     parsed = urlparse(base_url)
#     params = parse_qs(parsed.query)
#     params["pageNo"] = [str(page_no)]
#     params["wfhType"] = [str(wfh_type)]

#     return urlunparse((
#         parsed.scheme,
#         parsed.netloc,
#         parsed.path,
#         parsed.params,
#         urlencode(params, doseq=True),
#         parsed.fragment
#     ))


# def resolve_jd_url(job: dict):
#     jd_path = (
#         job.get("jdURL")
#         or job.get("jdUrl")
#         or job.get("jobDetailUrl")
#         or job.get("detailUrl")
#     )
#     if not jd_path:
#         return None
#     return urljoin(BASE_URL, jd_path)


# # ==================================================
# # SAFE SRP GOTO
# # ==================================================
# async def safe_srp_goto(page, url, page_no, mode, retries=SRP_RETRIES):
#     attempt = 0

#     while True:
#         try:
#             await page.goto(
#                 url,
#                 wait_until="domcontentloaded",
#                 timeout=60000
#             )
#             return True

#         except Exception as e:
#             if await wait_if_network_down(e, "SRP goto"):
#                 continue

#             attempt += 1
#             logger.warning(
#                 f"SRP GOTO FAILED | page={page_no} mode={mode} "
#                 f"attempt={attempt}/{retries} | {e}"
#             )

#             if attempt >= retries:
#                 return False

#             await asyncio.sleep(12 + attempt * 6)


# # ==================================================
# # SRP METADATA EXTRACTION
# # ==================================================
# async def extract_listing_data(page):
#     wrappers = await page.query_selector_all(
#         ".srp-jobtuple-wrapper, article, div[data-job-id]"
#     )

#     logger.info(f"HTML job cards found: {len(wrappers)}")

#     skills_list, locations_list = [], []

#     for w in wrappers:
#         skills = []
#         row5 = await w.query_selector(".row5")
#         if row5:
#             for li in await row5.query_selector_all("li"):
#                 txt = (await li.inner_text()).strip()
#                 if txt:
#                     skills.append(txt)

#         skills_list.append(list(dict.fromkeys(skills)))

#         loc = ""
#         loc_span = await w.query_selector(".row3 .loc-wrap span[title]")
#         if loc_span:
#             loc = (await loc_span.get_attribute("title")).strip()

#         locations_list.append(loc)

#     return skills_list, locations_list


# # ==================================================
# # JD WORKER (UNCHANGED)
# # ==================================================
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

#             while True:
#                 try:
#                     await page.goto(job["jd_url"], wait_until="domcontentloaded")
#                     break
#                 except Exception as e:
#                     if not await wait_if_network_down(e, "JD goto"):
#                         raise

#             await asyncio.wait_for(
#                 interceptor.jd_event.wait(),
#                 timeout=JD_TIMEOUT
#             )

#             jd_payload = find_job_details(interceptor.responses)

#             parsed = parse_job(
#                 job["search_job"],
#                 jd_payload,
#                 job["skills"],
#                 job["location"]
#             )

#             if parsed:
#                 parsed["job_type"] = job["job_type"]
#                 results.append(parsed)
#                 logger.info(f"[{name}] JOB SAVED | {job_id}")

#         except Exception as e:
#             logger.warning(f"[{name}] JD WORKER ERROR | {job_id} | {e}")

#         finally:
#             queue.task_done()


# # ==================================================
# # MAIN PIPELINE
# # ==================================================
# async def main():
#     total_start = time.perf_counter()
#     logger.info("🚀 PIPELINE STARTED")
#     logger.info(f"Python version = {sys.version}")

#     playwright, browser, page = await launch_browser(None)
#     await page.goto(SESSION_WARMUP_URL, wait_until="domcontentloaded")
#     await page.wait_for_timeout(2000)

#     jobs_queue = asyncio.Queue()
#     results = []

#     srp_interceptor = NetworkInterceptor()
#     page.on("response", srp_interceptor.handle_response)

#     workers = []
#     for i in range(PIPELINE_PAGES):
#         p = await page.context.new_page()
#         interceptor = NetworkInterceptor()
#         p.on("response", interceptor.handle_response)
#         workers.append(
#             asyncio.create_task(
#                 jd_worker(f"P{i}", p, interceptor, jobs_queue, results)
#             )
#         )

#     # ==================================================
#     # PROGRESS / ETA METRICS
#     # ==================================================
#     total_pages = MAX_PAGES * len(WORK_MODES)
#     pages_done = 0
#     start_wall = time.time()
#     last_3_page_times = []

#     estimated_jobs_per_page = 20
#     total_estimated_jobs = total_pages * estimated_jobs_per_page
#     jobs_seen = 0

#     for page_no in range(1, MAX_PAGES + 1):
#         for wfh in WORK_MODES:

#             page_start = time.time()
#             pages_done += 1
#             pages_left = total_pages - pages_done

#             srp_interceptor.reset()
#             url = build_search_url(SEARCH_URL, page_no, wfh)

#             if not await safe_srp_goto(page, url, page_no, wfh):
#                 continue

#             try:
#                 await page.wait_for_selector(
#                     'a[href*="/job-listings"]',
#                     timeout=8000
#                 )
#             except Exception:
#                 logger.warning("Job cards not detected after initial load")

#             await page.mouse.wheel(0, 3000)
#             await asyncio.sleep(2)

#             skills_list, locations_list = await extract_listing_data(page)
#             search_payload = find_search_payload(srp_interceptor.responses)

#             if search_payload:
#                 jobs = search_payload.get("jobDetails", [])
#             else:
#                 jobs = []

#             jobs_seen += len(jobs)
#             jobs_left_est = max(total_estimated_jobs - jobs_seen, 0)

#             for idx, job in enumerate(jobs):
#                 jd_url = resolve_jd_url(job)
#                 if not jd_url:
#                     continue

#                 await jobs_queue.put({
#                     "job_id": job.get("jobId"),
#                     "jd_url": jd_url,
#                     "search_job": job,
#                     "skills": skills_list[idx] if idx < len(skills_list) else [],
#                     "location": locations_list[idx] if idx < len(locations_list) else "",
#                     "job_type": WFH_TYPE_MAP[wfh],
#                 })

#             page_time = time.time() - page_start
#             last_3_page_times.append(page_time)
#             if len(last_3_page_times) > 3:
#                 last_3_page_times.pop(0)

#             avg_last_3 = sum(last_3_page_times) / len(last_3_page_times)
#             avg_page_time = (time.time() - start_wall) / pages_done
#             eta_seconds = int(avg_page_time * pages_left)
#             eta_finish = datetime.now() + timedelta(seconds=eta_seconds)

#             logger.info(
#                 f"📊 PROGRESS | "
#                 f"Pages {pages_done}/{total_pages} (left {pages_left}) | "
#                 f"Jobs {jobs_seen}/{total_estimated_jobs} (est, left {jobs_left_est}) | "
#                 f"Avg/page(last {len(last_3_page_times)}): {avg_last_3:.2f}s | "
#                 f"ETA {eta_finish.strftime('%H:%M:%S')}"
#             )


#             await asyncio.sleep(2)

#     for _ in workers:
#         await jobs_queue.put(None)
#     await jobs_queue.join()

#     save_csv(results)

#     await browser.close()
#     await playwright.stop()

#     logger.info(f"SCRAPING COMPLETED | jobs_saved={len(results)}")

#     run_step("Upload CSV to Google Sheets", [sys.executable, "upload_monthly_csv.py"])
#     run_step("Rebuild master_all", [sys.executable, "create_master_all.py"])
#     run_step("Rebuild metrics & trends", [sys.executable, "create_metrics.py"])

#     logger.info("STARTING GEMINI ANALYSIS PIPELINE")
#     analysis_pipeline.run_analysis_pipeline("data/naukri_jobs.csv")

#     total_seconds = int(time.perf_counter() - total_start)
#     logger.info(f"TOTAL EXECUTION TIME = {total_seconds//60}m {total_seconds%60}s")


# if __name__ == "__main__":
#     asyncio.run(main())










# import asyncio
# import time
# import subprocess
# import sys
# import signal
# import uuid
# from datetime import datetime, timedelta
# from urllib.parse import urljoin, urlparse, parse_qs, urlencode, urlunparse

# from config.scraper_config import SEARCH_URL, SESSION_WARMUP_URL, PAGE_WAIT_MS
# from core.browser import launch_browser
# from core.interceptor import NetworkInterceptor
# from core.payload_finder import find_search_payload, find_job_details
# from core.parser import parse_job
# from core.csv_writer import save_csv
# from core.logger import setup_logger

# import analysis.pipeline as analysis_pipeline

# # ==================================================
# # LOGGER & RUN CONTEXT
# # ==================================================
# logger = setup_logger("runner")
# RUN_ID = uuid.uuid4().hex[:8]
# logger.info(f"RUN_ID={RUN_ID}")

# # ==================================================
# # GLOBALS
# # ==================================================
# BASE_URL = "https://www.naukri.com"

# WFH_TYPE_MAP = {
#     0: "Onsite",
#     1: "Temp WFH",
#     2: "Remote",
#     3: "Hybrid"
# }

# WORK_MODES = [0, 1, 2, 3]
# PIPELINE_PAGES = 3

# JD_TIMEOUT = 1.2
# SRP_RETRIES = 3

# MAX_PAGES_SAFETY = 500   # 🔒 SAFETY FUSE

# # ==================================================
# # SHUTDOWN HANDLING
# # ==================================================
# shutdown_requested = False

# def handle_shutdown(signum, frame):
#     global shutdown_requested
#     shutdown_requested = True
#     logger.warning("🛑 Shutdown signal received. Finishing current tasks...")

# signal.signal(signal.SIGINT, handle_shutdown)
# signal.signal(signal.SIGTERM, handle_shutdown)

# # ==================================================
# # NETWORK WAIT HELPER
# # ==================================================
# async def wait_if_network_down(exc, label="operation"):
#     msg = str(exc)
#     if any(x in msg for x in [
#         "ERR_INTERNET_DISCONNECTED",
#         "net::ERR",
#         "Timeout",
#         "Target closed"
#     ]):
#         logger.warning(f"🌐 Network down during {label}. Waiting...")
#         await asyncio.sleep(5)
#         return True
#     return False

# # ==================================================
# # UTILS
# # ==================================================
# def run_step(step_name: str, command: list):
#     logger.info(f"▶ START: {step_name}")
#     try:
#         subprocess.run(
#             command,
#             check=True,
#             stdout=sys.stdout,
#             stderr=sys.stderr
#         )
#         logger.info(f"✔ DONE: {step_name}")
#     except subprocess.CalledProcessError:
#         logger.error(f"❌ FAILED: {step_name}")
#         sys.exit(1)

# def build_search_url(base_url, page_no, wfh_type):
#     parsed = urlparse(base_url)
#     params = parse_qs(parsed.query)
#     params["pageNo"] = [str(page_no)]
#     params["wfhType"] = [str(wfh_type)]

#     return urlunparse((
#         parsed.scheme,
#         parsed.netloc,
#         parsed.path,
#         parsed.params,
#         urlencode(params, doseq=True),
#         parsed.fragment
#     ))

# def resolve_jd_url(job: dict):
#     jd_path = (
#         job.get("jdURL")
#         or job.get("jdUrl")
#         or job.get("jobDetailUrl")
#         or job.get("detailUrl")
#     )
#     if not jd_path:
#         return None
#     return urljoin(BASE_URL, jd_path)

# # ==================================================
# # SAFE SRP GOTO
# # ==================================================
# async def safe_srp_goto(page, url, page_no, mode, retries=SRP_RETRIES):
#     attempt = 0
#     while True:
#         try:
#             await page.goto(
#                 url,
#                 wait_until="domcontentloaded",
#                 timeout=60000
#             )
#             return True

#         except Exception as e:
#             if await wait_if_network_down(e, "SRP goto"):
#                 continue

#             attempt += 1
#             logger.warning(
#                 f"SRP GOTO FAILED | page={page_no} mode={mode} "
#                 f"attempt={attempt}/{retries} | {e}"
#             )

#             if attempt >= retries:
#                 return False

#             await asyncio.sleep(12 + attempt * 6)

# # ==================================================
# # SRP METADATA EXTRACTION
# # ==================================================
# async def extract_listing_data(page):
#     wrappers = await page.query_selector_all(
#         ".srp-jobtuple-wrapper, article, div[data-job-id]"
#     )

#     skills_list, locations_list = [], []

#     for w in wrappers:
#         skills = []
#         row5 = await w.query_selector(".row5")
#         if row5:
#             for li in await row5.query_selector_all("li"):
#                 txt = (await li.inner_text()).strip()
#                 if txt:
#                     skills.append(txt)

#         skills_list.append(list(dict.fromkeys(skills)))

#         loc = ""
#         loc_span = await w.query_selector(".row3 .loc-wrap span[title]")
#         if loc_span:
#             loc = (await loc_span.get_attribute("title")).strip()

#         locations_list.append(loc)

#     return skills_list, locations_list

# # ==================================================
# # JD WORKER
# # ==================================================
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

#             while True:
#                 try:
#                     await page.goto(job["jd_url"], wait_until="domcontentloaded")
#                     break
#                 except Exception as e:
#                     if not await wait_if_network_down(e, "JD goto"):
#                         raise

#             await asyncio.wait_for(
#                 interceptor.jd_event.wait(),
#                 timeout=JD_TIMEOUT
#             )

#             jd_payload = find_job_details(interceptor.responses)

#             parsed = parse_job(
#                 job["search_job"],
#                 jd_payload,
#                 job["skills"],
#                 job["location"]
#             )

#             if parsed:
#                 parsed["job_type"] = job["job_type"]
#                 results.append(parsed)
#                 logger.info(f"[{name}] JOB SAVED | {job_id}")

#         except Exception as e:
#             logger.warning(f"[{name}] JD WORKER ERROR | {job_id} | {e}")

#         finally:
#             queue.task_done()

# # ==================================================
# # MAIN PIPELINE
# # ==================================================
# async def main():
#     total_start = time.perf_counter()
#     logger.info("🚀 PIPELINE STARTED")

#     playwright, browser, page = await launch_browser(None)
#     await page.goto(SESSION_WARMUP_URL, wait_until="domcontentloaded")
#     await page.wait_for_timeout(2000)

#     jobs_queue = asyncio.Queue()
#     results = []

#     srp_interceptor = NetworkInterceptor()
#     page.on("response", srp_interceptor.handle_response)

#     workers = []
#     for i in range(PIPELINE_PAGES):
#         p = await page.context.new_page()
#         interceptor = NetworkInterceptor()
#         p.on("response", interceptor.handle_response)
#         workers.append(
#             asyncio.create_task(
#                 jd_worker(f"P{i}", p, interceptor, jobs_queue, results)
#             )
#         )

#     # ==================================================
#     # DYNAMIC PAGINATION
#     # ==================================================
#     seen_job_ids = set()
#     page_no = 1

#     while not shutdown_requested:

#         if page_no >= MAX_PAGES_SAFETY:
#             logger.warning("⚠ Safety page limit reached. Stopping pagination.")
#             break

#         new_jobs_this_page = 0

#         for wfh in WORK_MODES:
#             if shutdown_requested:
#                 break

#             srp_interceptor.reset()
#             url = build_search_url(SEARCH_URL, page_no, wfh)

#             if not await safe_srp_goto(page, url, page_no, wfh):
#                 continue

#             try:
#                 await page.wait_for_selector(
#                     'a[href*="/job-listings"]',
#                     timeout=8000
#                 )
#             except Exception:
#                 logger.warning("Job cards not detected")

#             await page.mouse.wheel(0, 3000)
#             await asyncio.sleep(2)

#             skills_list, locations_list = await extract_listing_data(page)
#             search_payload = find_search_payload(srp_interceptor.responses)

#             if not search_payload:
#                 continue

#             jobs = search_payload.get("jobDetails", [])
#             if not jobs:
#                 continue

#             for idx, job in enumerate(jobs):
#                 job_id = job.get("jobId")
#                 if not job_id or job_id in seen_job_ids:
#                     continue

#                 seen_job_ids.add(job_id)
#                 new_jobs_this_page += 1

#                 jd_url = resolve_jd_url(job)
#                 if not jd_url:
#                     continue

#                 await jobs_queue.put({
#                     "job_id": job_id,
#                     "jd_url": jd_url,
#                     "search_job": job,
#                     "skills": skills_list[idx] if idx < len(skills_list) else [],
#                     "location": locations_list[idx] if idx < len(locations_list) else "",
#                     "job_type": WFH_TYPE_MAP[wfh],
#                 })

#         if new_jobs_this_page == 0:
#             logger.info(f"✅ Pagination exhausted at page {page_no}.")
#             break

#         logger.info(
#             f"➡ Next page | page={page_no + 1} | new_jobs={new_jobs_this_page}"
#         )

#         page_no += 1
#         await asyncio.sleep(2)

#     # ==================================================
#     # CLEAN SHUTDOWN
#     # ==================================================
#     for _ in workers:
#         await jobs_queue.put(None)

#     await jobs_queue.join()

#     save_csv(results)

#     await browser.close()
#     await playwright.stop()

#     logger.info(f"SCRAPING COMPLETED | jobs_saved={len(results)}")

#     run_step("Upload CSV to Google Sheets", [sys.executable, "upload_monthly_csv.py"])
#     run_step("Rebuild master_all", [sys.executable, "create_master_all.py"])
#     run_step("Rebuild metrics & trends", [sys.executable, "create_metrics.py"])

#     logger.info("STARTING GEMINI ANALYSIS PIPELINE")
#     analysis_pipeline.run_analysis_pipeline("data/naukri_jobs.csv")

#     total_seconds = int(time.perf_counter() - total_start)
#     logger.info(f"TOTAL EXECUTION TIME = {total_seconds//60}m {total_seconds%60}s")

# # ==================================================
# # ENTRY POINT
# # ==================================================
# if __name__ == "__main__":
#     asyncio.run(main())











# import asyncio
# import time
# import subprocess
# import sys
# import signal
# import uuid
# from datetime import datetime
# from urllib.parse import urljoin, urlparse, parse_qs, urlencode, urlunparse

# from config.scraper_config import SEARCH_URL, SESSION_WARMUP_URL
# from core.browser import launch_browser
# from core.interceptor import NetworkInterceptor
# from core.payload_finder import find_search_payload, find_job_details
# from core.parser import parse_job
# from core.csv_writer import save_csv
# from core.logger import setup_logger

# import analysis.pipeline as analysis_pipeline

# # ==================================================
# # LOGGER & RUN CONTEXT
# # ==================================================
# logger = setup_logger("runner")
# RUN_ID = uuid.uuid4().hex[:8]
# logger.info(f"RUN_ID={RUN_ID}")

# # ==================================================
# # GLOBALS
# # ==================================================
# BASE_URL = "https://www.naukri.com"

# WFH_TYPE_MAP = {
#     0: "Onsite",
#     1: "Temp WFH",
#     2: "Remote",
#     3: "Hybrid"
# }

# WORK_MODES = [0, 1, 2, 3]
# PIPELINE_PAGES = 3

# JD_TIMEOUT = 1.2
# SRP_RETRIES = 3

# MAX_PAGES_SAFETY = 500      # safety fuse
# MAX_JOBS_LIMIT = 20        # 🎯 HARD LIMIT (for testing if error occurs later)

# # ==================================================
# # SHUTDOWN HANDLING
# # ==================================================
# shutdown_requested = False

# def handle_shutdown(signum, frame):
#     global shutdown_requested
#     shutdown_requested = True
#     logger.warning("🛑 Shutdown signal received. Finishing current tasks...")

# signal.signal(signal.SIGINT, handle_shutdown)
# signal.signal(signal.SIGTERM, handle_shutdown)

# # ==================================================
# # UTILS
# # ==================================================
# def build_search_url(base_url, page_no, wfh_type):
#     parsed = urlparse(base_url)
#     params = parse_qs(parsed.query)
#     params["pageNo"] = [str(page_no)]
#     params["wfhType"] = [str(wfh_type)]

#     return urlunparse((
#         parsed.scheme,
#         parsed.netloc,
#         parsed.path,
#         parsed.params,
#         urlencode(params, doseq=True),
#         parsed.fragment
#     ))

# def resolve_jd_url(job: dict):
#     jd_path = (
#         job.get("jdURL")
#         or job.get("jdUrl")
#         or job.get("jobDetailUrl")
#         or job.get("detailUrl")
#     )
#     if not jd_path:
#         return None
#     return urljoin(BASE_URL, jd_path)

# async def wait_if_network_down(exc):
#     msg = str(exc)
#     if any(x in msg for x in ["ERR_INTERNET", "Timeout", "Target closed"]):
#         logger.warning("🌐 Network issue detected. Waiting...")
#         await asyncio.sleep(5)
#         return True
#     return False
 
# # ==================================================
# # JD WORKER
# # ==================================================
# async def jd_worker(name, page, interceptor, queue, results):
#     logger.info(f"[{name}] JD worker started")

#     while True:
#         job = await queue.get()
#         if job is None:
#             queue.task_done()
#             break

#         try:
#             interceptor.reset()

#             while True:
#                 try:
#                     await page.goto(job["jd_url"], wait_until="domcontentloaded")
#                     break
#                 except Exception as e:
#                     if not await wait_if_network_down(e):
#                         raise

#             await asyncio.wait_for(interceptor.jd_event.wait(), timeout=JD_TIMEOUT)

#             jd_payload = find_job_details(interceptor.responses)

#             parsed = parse_job(
#                 job["search_job"],
#                 jd_payload,
#                 job["skills"],
#                 job["location"]
#             )

#             if parsed:
#                 parsed["job_type"] = job["job_type"]
#                 results.append(parsed)
#                 logger.info(f"[{name}] JOB SAVED | {job['job_id']}")

#         except Exception as e:
#             logger.warning(f"[{name}] JD ERROR | {job['job_id']} | {e}")

#         finally:
#             queue.task_done()

# # ==================================================
# # MAIN PIPELINE
# # ==================================================
# async def main():
#     global shutdown_requested
#     start = time.perf_counter()
#     logger.info("🚀 SCRAPER STARTED")

#     playwright, browser, page = await launch_browser(None)
#     await page.goto(SESSION_WARMUP_URL, wait_until="domcontentloaded")
#     await asyncio.sleep(2)

#     jobs_queue = asyncio.Queue()
#     results = []

#     srp_interceptor = NetworkInterceptor()
#     page.on("response", srp_interceptor.handle_response)

#     workers = []
#     for i in range(PIPELINE_PAGES):
#         p = await page.context.new_page()
#         interceptor = NetworkInterceptor()
#         p.on("response", interceptor.handle_response)
#         workers.append(
#             asyncio.create_task(
#                 jd_worker(f"P{i}", p, interceptor, jobs_queue, results)
#             )
#         )

#     seen_job_ids = set()
#     page_no = 1

#     while not shutdown_requested:

#         if page_no >= MAX_PAGES_SAFETY:
#             logger.warning("⚠ Page safety limit hit")
#             break

#         for wfh in WORK_MODES:
#             if shutdown_requested:
#                 break

#             srp_interceptor.reset()
#             url = build_search_url(SEARCH_URL, page_no, wfh)

#             try:
#                 await page.goto(url, wait_until="domcontentloaded", timeout=60000)
#             except Exception as e:
#                 if await wait_if_network_down(e):
#                     continue
#                 continue

#             await asyncio.sleep(2)

#             search_payload = find_search_payload(srp_interceptor.responses)
#             if not search_payload:
#                 continue

#             jobs = search_payload.get("jobDetails", [])
#             if not jobs:
#                 continue

#             for idx, job in enumerate(jobs):

#                 if len(seen_job_ids) >= MAX_JOBS_LIMIT:
#                     logger.info(f"🎯 Job limit reached ({MAX_JOBS_LIMIT}). Stopping.")
#                     shutdown_requested = True
#                     break

#                 job_id = job.get("jobId")
#                 if not job_id or job_id in seen_job_ids:
#                     continue

#                 seen_job_ids.add(job_id)

#                 jd_url = resolve_jd_url(job)
#                 if not jd_url:
#                     continue

#                 await jobs_queue.put({
#                     "job_id": job_id,
#                     "jd_url": jd_url,
#                     "search_job": job,
#                     "skills": (
#                         job.get("keySkills")
#                         or job.get("skills")
#                         or job.get("tags")
#                         or []
#                     ),

#                     "location": (
#                         job.get("jobLocation")
#                         or job.get("locations")
#                         or job.get("locationName")
#                         or ""
#                     ),
#                     "job_type": WFH_TYPE_MAP[wfh],
#                 })

#         page_no += 1
#         await asyncio.sleep(2)

#     # ==================================================
#     # CLEAN SHUTDOWN
#     # ==================================================
#     for _ in workers:
#         await jobs_queue.put(None)

#     await jobs_queue.join()

#     save_csv(results)

#     await browser.close()
#     await playwright.stop()

#     logger.info(f"SCRAPING DONE | jobs_saved={len(results)}")

#     # ==================================================
#     # POST-PROCESSING
#     # ==================================================
#     subprocess.run([sys.executable, "upload_monthly_csv.py"], check=True)
#     subprocess.run([sys.executable, "create_master_all.py"], check=True)
#     subprocess.run([sys.executable, "create_metrics.py"], check=True)

#     logger.info("📊 RUNNING ANALYSIS PIPELINE")
#     analysis_pipeline.run_analysis_pipeline("data/naukri_jobs.csv")

#     total = int(time.perf_counter() - start)
#     logger.info(f"🏁 TOTAL TIME = {total//60}m {total%60}s")

# # ==================================================
# # ENTRY
# # ==================================================
# if __name__ == "__main__":
#     asyncio.run(main())








import asyncio
import time
import subprocess
import sys
import signal
import uuid
import os
from urllib.parse import urljoin, urlparse, parse_qs, urlencode, urlunparse

from config.scraper_config import SEARCH_URL, SESSION_WARMUP_URL
from core.browser import launch_browser
from core.interceptor import NetworkInterceptor
from core.payload_finder import find_search_payload, find_job_details
from core.parser import parse_job
from core.csv_writer import save_csv
from core.logger import setup_logger

import analysis.pipeline as analysis_pipeline

# ==================================================
# ENV FLAGS (CLOUD / HEADLESS)
# ==================================================
CLOUD = os.getenv("CLOUD", "false").lower() == "true"
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"

# ==================================================
# LOGGER & RUN CONTEXT
# ==================================================
logger = setup_logger("runner")
RUN_ID = uuid.uuid4().hex[:8]
logger.info(f"RUN_ID={RUN_ID}")

# ==================================================
# GLOBALS
# ==================================================
BASE_URL = "https://www.naukri.com"

WFH_TYPE_MAP = {
    0: "Onsite",
    1: "Temp WFH",
    2: "Remote",
    3: "Hybrid"
}

WORK_MODES = [0, 1, 2, 3]
PIPELINE_PAGES = 3

JD_TIMEOUT = 1.2
SRP_RETRIES = 3

MAX_PAGES_SAFETY = 500
MAX_JOBS_LIMIT = 30

shutdown_requested = False

# ==================================================
# SHUTDOWN HANDLING (CLOUD-SAFE)
# ==================================================
def handle_shutdown(signum=None, frame=None):
    global shutdown_requested
    shutdown_requested = True
    logger.warning("🛑 Shutdown signal received. Finishing current tasks...")

try:
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)
except Exception:
    pass

# ==================================================
# UTILS
# ==================================================
def build_search_url(base_url, page_no, wfh_type):
    parsed = urlparse(base_url)
    params = parse_qs(parsed.query)
    params["pageNo"] = [str(page_no)]
    params["wfhType"] = [str(wfh_type)]

    return urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        urlencode(params, doseq=True),
        parsed.fragment
    ))

def resolve_jd_url(job: dict):
    jd_path = (
        job.get("jdURL")
        or job.get("jdUrl")
        or job.get("jobDetailUrl")
        or job.get("detailUrl")
    )
    if not jd_path:
        return None
    return urljoin(BASE_URL, jd_path)

# ==================================================
# NETWORK SAFETY
# ==================================================
async def wait_if_network_down(exc, label="operation"):
    msg = str(exc)
    if any(x in msg for x in [
        "ERR_INTERNET_DISCONNECTED",
        "net::ERR",
        "Timeout",
        "Target closed"
    ]):
        logger.warning(f"🌐 Network down during {label}. Waiting...")
        await asyncio.sleep(5)
        return True
    return False

# ==================================================
# SRP SAFE GOTO
# ==================================================
async def safe_srp_goto(page, url, page_no, mode, retries=SRP_RETRIES):
    attempt = 0
    while True:
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=60000)
            return True
        except Exception as e:
            if await wait_if_network_down(e, "SRP goto"):
                continue
            attempt += 1
            logger.warning(
                f"SRP GOTO FAILED | page={page_no} mode={mode} "
                f"attempt={attempt}/{retries} | {e}"
            )
            if attempt >= retries:
                return False
            await asyncio.sleep(12 + attempt * 6)

# ==================================================
# SRP DOM EXTRACTION (SKILLS + LOCATION)
# ==================================================
async def extract_listing_data(page):
    wrappers = await page.query_selector_all(
        ".srp-jobtuple-wrapper, article, div[data-job-id]"
    )

    skills_list = []
    locations_list = []

    for w in wrappers:
        skills = []
        row5 = await w.query_selector(".row5")
        if row5:
            for li in await row5.query_selector_all("li"):
                txt = (await li.inner_text()).strip()
                if txt:
                    skills.append(txt)

        skills_list.append(list(dict.fromkeys(skills)))

        loc = ""
        loc_span = await w.query_selector(".row3 .loc-wrap span[title]")
        if loc_span:
            loc = (await loc_span.get_attribute("title") or "").strip()

        locations_list.append(loc)

    return skills_list, locations_list

# ==================================================
# JD WORKER
# ==================================================
async def jd_worker(name, page, interceptor, queue, results):
    logger.info(f"[{name}] JD worker started")

    while True:
        job = await queue.get()
        if job is None:
            queue.task_done()
            break

        job_id = job["job_id"]

        try:
            interceptor.reset()

            while True:
                try:
                    await page.goto(job["jd_url"], wait_until="domcontentloaded")
                    break
                except Exception as e:
                    if not await wait_if_network_down(e, "JD goto"):
                        raise

            await asyncio.wait_for(interceptor.jd_event.wait(), timeout=JD_TIMEOUT)
            jd_payload = find_job_details(interceptor.responses)

            parsed = parse_job(
                job["search_job"],
                jd_payload,
                job["skills"],
                job["location"]
            )

            if parsed:
                parsed["job_type"] = job["job_type"]
                results.append(parsed)
                logger.info(f"[{name}] JOB SAVED | {job_id}")

        except Exception as e:
            logger.warning(f"[{name}] JD WORKER ERROR | {job_id} | {e}")

        finally:
            queue.task_done()

# ==================================================
# MAIN PIPELINE
# ==================================================
async def main():
    global shutdown_requested

    start = time.perf_counter()
    logger.info("🚀 SCRAPER STARTED")

    playwright, browser, page = await launch_browser(None)
    await page.goto(SESSION_WARMUP_URL, wait_until="domcontentloaded")
    await page.wait_for_timeout(2000)

    jobs_queue = asyncio.Queue()
    results = []

    srp_interceptor = NetworkInterceptor()
    page.on("response", srp_interceptor.handle_response)

    workers = []
    for i in range(PIPELINE_PAGES):
        p = await page.context.new_page()
        interceptor = NetworkInterceptor()
        p.on("response", interceptor.handle_response)
        workers.append(
            asyncio.create_task(jd_worker(f"P{i}", p, interceptor, jobs_queue, results))
        )

    seen_job_ids = set()
    page_no = 1

    while not shutdown_requested:
        if page_no >= MAX_PAGES_SAFETY:
            logger.warning("⚠ Safety page limit reached.")
            break

        new_jobs = 0

        for wfh in WORK_MODES:
            if shutdown_requested:
                break

            srp_interceptor.reset()
            url = build_search_url(SEARCH_URL, page_no, wfh)

            if not await safe_srp_goto(page, url, page_no, wfh):
                continue

            await page.wait_for_timeout(2000)
            await page.mouse.wheel(0, 3000)
            await asyncio.sleep(1.5)

            skills_list, locations_list = await extract_listing_data(page)
            search_payload = find_search_payload(srp_interceptor.responses)
            if not search_payload:
                continue

            jobs = search_payload.get("jobDetails", [])
            for idx, job in enumerate(jobs):
                job_id = job.get("jobId")
                if not job_id or job_id in seen_job_ids:
                    continue

                seen_job_ids.add(job_id)
                new_jobs += 1

                if len(seen_job_ids) >= MAX_JOBS_LIMIT:
                    shutdown_requested = True
                    break

                jd_url = resolve_jd_url(job)
                if not jd_url:
                    continue

                await jobs_queue.put({
                    "job_id": job_id,
                    "jd_url": jd_url,
                    "search_job": job,
                    "skills": skills_list[idx] if idx < len(skills_list) else [],
                    "location": locations_list[idx] if idx < len(locations_list) else "",
                    "job_type": WFH_TYPE_MAP[wfh],
                })

        if new_jobs == 0:
            logger.info(f"✅ Pagination exhausted at page {page_no}")
            break

        page_no += 1
        await asyncio.sleep(2)

    for _ in workers:
        await jobs_queue.put(None)

    await jobs_queue.join()

    save_csv(results)

    await browser.close()
    await playwright.stop()

    logger.info(f"SCRAPING COMPLETED | jobs_saved={len(results)}")

    if not CLOUD:
        subprocess.run([sys.executable, "upload_monthly_csv.py"], check=False)
        subprocess.run([sys.executable, "create_master_all.py"], check=False)
        subprocess.run([sys.executable, "create_metrics.py"], check=False)

        analysis_pipeline.run_analysis_pipeline("data/naukri_jobs.csv")
    else:
        logger.info("☁ CLOUD MODE: Skipping upload & analysis steps")

    total = int(time.perf_counter() - start)
    logger.info(f"TOTAL EXECUTION TIME = {total//60}m {total%60}s")

# ==================================================
# ENTRY POINT
# ==================================================
if __name__ == "__main__":
    asyncio.run(main())
