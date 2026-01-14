import re
from html import unescape


def clean_html(text: str) -> str:
    if not text or not isinstance(text, str):
        return ""

    text = unescape(text)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</p>|</li>", "\n", text, flags=re.I)
    text = re.sub(r"<li>", "- ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\n{2,}", "\n\n", text)

    return text.strip()


def improve_readability(text: str) -> str:
    if not text:
        return ""

    return re.sub(
        r"(Responsibilities|Requirements|Desired Skills|Qualifications|Key Skills)",
        r"\n\n\1\n",
        text,
        flags=re.I
    ).strip()


def normalize_jd_text(text: str) -> str:
    """
    Final normalization pass to make JD analysis- and PDF-safe.
    """
    if not text:
        return ""

    text = (
        text.replace("\xa0", " ")
            .replace("’", "'")
            .replace("“", '"')
            .replace("”", '"')
    )

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s+\n", "\n\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    text = re.sub(
        r"\n?\s*(Responsibilities|Requirements|Qualifications|Skills|Key Skills)\s*\n?",
        r"\n\n\1\n",
        text,
        flags=re.I
    )

    return text.strip()


def extract_raw_jd(job_details: dict) -> str:
    if not job_details or not isinstance(job_details, dict):
        return ""

    job_details_block = job_details.get("jobDetails")
    if isinstance(job_details_block, dict):
        desc = (
            job_details_block.get("jobDescription")
            or job_details_block.get("description")
        )
        if isinstance(desc, str) and desc.strip():
            return desc.strip()

    if isinstance(job_details.get("jobDescription"), str):
        return job_details["jobDescription"].strip()

    jd = job_details.get("jd")
    if isinstance(jd, dict):
        text = jd.get("text")
        if isinstance(text, str) and text.strip():
            return text.strip()

    for key in ["description", "_fallback_description", "jobDesc"]:
        val = job_details.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()

    return ""


def parse_job(search_job: dict, job_details: dict, skills: list, location: str) -> dict:
    raw_description = extract_raw_jd(job_details)

    description = clean_html(raw_description)
    description = improve_readability(description)
    description = normalize_jd_text(description)

    return {
        "job_id": search_job.get("jobId"),
        "job_title": search_job.get("title"),
        "company": (
            search_job.get("companyName")
            or job_details.get("companyDetail", {}).get("name")
            or ""
        ),
        "location": location or "",
        "experience": search_job.get("experienceText") or "",
        "skills": ", ".join(skills) if skills else "",
        "job_description": description,
        "job_url": search_job.get("jdURL"),
    }
