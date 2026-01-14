# execution/jd_fetcher.py

from utils.http import fetch_json

# This is the SAME backend API Naukri uses internally
JD_API = "https://www.naukri.com/jobapi/v4/job/{job_id}"

async def fetch_jd(session, job_id, proxy, headers):
    url = JD_API.format(job_id=job_id)
    return await fetch_json(session, url, proxy, headers)
