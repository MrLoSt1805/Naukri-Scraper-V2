# import re

# MAX_CHARS_PER_SECTION = 2200


# def normalize_text(text: str) -> str:
#     text = re.sub(r"\s+", " ", text)
#     return text.strip()


# def structure_report(gemini_text: str, stats: dict) -> list:
#     """
#     Combines Gemini narrative + rule-based insights
#     aligned with ALL visual and table sections.
#     """

#     sections = []

#     # -----------------------------
#     # EXECUTIVE SUMMARY
#     # -----------------------------
#     sections.append((
#         "Executive Summary",
#         normalize_text(gemini_text)[:MAX_CHARS_PER_SECTION]
#     ))

#     # -----------------------------
#     # SKILL DEMAND
#     # -----------------------------
#     sections.append((
#         "Skill Demand Analysis",
#         f"The analysis of {stats['total_jobs']} job postings indicates a strong "
#         f"concentration of demand around a limited set of core enterprise skills. "
#         f"The top skills collectively account for a significant share of postings, "
#         f"demonstrating employer preference for proven and scalable technologies."
#     ))

#     # -----------------------------
#     # ROLE TRENDS
#     # -----------------------------
#     sections.append((
#         "Role-Based Hiring Trends",
#         f"Job role distribution shows that backend, data, and cloud-related roles "
#         f"dominate overall hiring volume. These roles appear consistently across "
#         f"multiple experience brackets and locations, highlighting their strategic importance."
#     ))

#     # -----------------------------
#     # EXPERIENCE ANALYSIS
#     # -----------------------------
#     sections.append((
#         "Experience Level Analysis",
#         f"The {stats['dominant_experience_bucket']} experience bracket accounts "
#         f"for the highest number of job postings, indicating a market-wide preference "
#         f"for professionals capable of independent contribution and immediate productivity."
#     ))

#     # -----------------------------
#     # COMPANY HIRING
#     # -----------------------------
#     sections.append((
#         "Company Hiring Trends",
#         f"Hiring activity is concentrated among large IT services and consulting firms. "
#         f"The top hiring companies collectively contribute a significant proportion "
#         f"of total job postings, reflecting project-driven and delivery-focused hiring."
#     ))

#     # -----------------------------
#     # LOCATION TRENDS
#     # -----------------------------
#     sections.append((
#         "Location and Work Model Trends",
#         f"Job postings remain geographically concentrated in major technology hubs. "
#         f"However, the prevalence of remote and hybrid listings suggests gradual "
#         f"decentralization while retaining hub-centric talent ecosystems."
#     ))

#     # -----------------------------
#     # STRATEGIC RECOMMENDATIONS
#     # -----------------------------
#     sections.append((
#         "Strategic Recommendations",
#         "Candidates should align skill development with mid-level experience expectations "
#         "and focus on high-demand enterprise technologies. Employers may benefit from "
#         "broadening geographic hiring strategies while maintaining skill quality benchmarks."
#     ))

#     return sections




import re

MAX_CHARS_PER_SECTION = 2200


def normalize_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def split_gemini_sections(text: str) -> list:
    """
    Splits Gemini narrative into logical sections based on paragraph breaks.
    Expects exactly 6 major sections separated by blank lines.
    """
    raw_sections = re.split(r"\n\s*\n", text.strip())

    # Defensive fallback
    if len(raw_sections) < 6:
        return raw_sections + [""] * (6 - len(raw_sections))

    return raw_sections[:6]


def structure_report(gemini_text: str, stats: dict) -> list:
    """
    Structures the final PDF using FULL Gemini narrative,
    preserving analytical depth and professional rigor.
    """

    sections = []
    gemini_sections = split_gemini_sections(gemini_text)

    titles = [
        "Executive Market Summary",
        "Experience-Led Hiring Dynamics",
        "Role Structure and Organizational Priorities",
        "Skill Maturity and Depth of Demand",
        "Geographic Concentration and Talent Hubs",
        "Risks, Confidence Levels, and Strategic Implications"
    ]

    for title, content in zip(titles, gemini_sections):
        sections.append((
            title,
            normalize_text(content)[:MAX_CHARS_PER_SECTION]
        ))

    return sections
