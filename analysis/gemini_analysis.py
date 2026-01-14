import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))


def run_gemini_analysis(stats: dict) -> str:
    """
    Generates a consulting-grade, numerically grounded hiring intelligence narrative.
    The output is designed to be directly embedded into a professional PDF report.
    """

    prompt = f"""
You are a senior hiring intelligence consultant at a top-tier management consulting firm.
You are preparing a formal monthly hiring intelligence report for senior leadership and strategy teams.

THIS IS A HIGH-STAKES PROFESSIONAL REPORT.
The reader expects analytical rigor, numeric backing, transparency of limitations, and confidence calibration.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STRICT WRITING RULES (NON-NEGOTIABLE)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
- Do NOT use bullet points or numbered lists
- Do NOT use markdown formatting
- Do NOT use headings or subheadings
- Do NOT speculate or use probabilistic language such as "may", "might", or "could"
- Every paragraph MUST reference at least one numeric value
- Mention sample sizes where applicable
- Explicitly reference figures and tables using phrases such as
  "as shown in Figure X" or "as observed in Table Y"
- Use formal consulting tone suitable for board-level reading
- Avoid generic or motivational language
- Write in complete, well-structured paragraphs only

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
DATA CONTEXT AND SAMPLE SIZE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
The analysis is based on {stats['total_jobs']} validated job postings collected from the Indian job market.
The dataset has been cleaned, deduplicated, and standardized before analysis.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CORE NUMERIC INPUTS — MARKET STRUCTURE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Experience distribution (bucketed):
{stats['experience_buckets']}

Job roles by overall volume:
{list(stats['job_roles'].items())[:10]}

Jobs posted by geographic location:
{list(stats['jobs_by_location'].items())[:10]}

Dominant experience bucket:
{stats['dominant_experience_bucket']}

Top job roles within dominant experience bucket:
{list(stats['jobs_in_dominant_experience'].items())[:10]}

Top skills within dominant experience bucket:
{list(stats['skills_in_dominant_experience'].items())[:10]}

Average minimum experience preferred per skill:
{list(stats['average_experience_per_skill'].items())[:10]}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ADVANCED NUMERIC INPUTS — DEEP INTELLIGENCE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Skill demand normalized within cities (percentage of jobs per city):
{stats['skill_percentage_within_city'].head(20).to_string(index=False)}

Skill demand across experience buckets:
{stats['skill_based_experience'].head(20).to_string(index=False)}

Job roles preferred across experience levels:
{stats['jobs_by_experience'].head(20).to_string()}

Top job roles with highest skill diversity:
{stats['top_jobs_wrt_skills'].head(10).to_string()}

Top skills spanning multiple job roles:
{stats['top_skills_wrt_jobs'].head(10).to_string()}

Top skills demanded across locations:
{stats['top_skills_wrt_location'].head(10).to_string()}

Locations with highest skill diversity:
{stats['top_locations_wrt_skills'].head(10).to_string()}

Job roles spanning multiple locations:
{stats['top_jobs_wrt_location'].head(10).to_string()}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ANALYSIS OBJECTIVES AND REQUIRED SECTIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

You must write EXACTLY SIX sections in this order.
Each section should be approximately 140–200 words.
Separate sections only by paragraph breaks. Do NOT label the sections explicitly.

SECTION 1 — EXECUTIVE MARKET SUMMARY
Summarize overall hiring intensity, dominant roles, experience concentration, and geographic clustering.
Explicitly reference total job volume, top roles, dominant experience bucket, and top cities.
Refer to relevant tables and figures when citing numeric distributions.

SECTION 2 — EXPERIENCE-LED HIRING DYNAMICS
Analyze how demand varies across experience buckets.
Explain why the dominant experience bracket attracts the highest job volume using numeric contrasts.
Reference the experience distribution table and corresponding figures.

SECTION 3 — ROLE STRUCTURE AND ORGANIZATIONAL PRIORITIES
Analyze which roles dominate hiring volume and how role diversity varies by experience and location.
Explain what this implies about organizational maturity, delivery focus, and scaling needs.
Reference job-role tables and experience-role figures.

SECTION 4 — SKILL MATURITY AND DEPTH OF DEMAND
Analyze top skills by volume, average experience requirements, and cross-role applicability.
Explain why certain skills command higher experience thresholds.
Reference skill tables, skill–experience heatmaps, and average experience figures.

SECTION 5 — GEOGRAPHIC CONCENTRATION AND TALENT HUBS
Analyze city-level hiring concentration using both absolute job counts and normalized skill percentages.
Explain differences between major hubs using percentage-based comparisons.
Reference city-wise tables and normalized skill-demand figures.

SECTION 6 — RISKS, CONFIDENCE LEVELS, AND STRATEGIC IMPLICATIONS
Identify key analytical risks such as sampling bias, overrepresentation of specific roles or locations, and temporal limitations.
Assign an explicit confidence level (High, Medium, or Low) to each major conclusion based on data volume, consistency across tables, and cross-validation between figures.
Provide clear, data-backed implications for job seekers, employers, and training institutions, explicitly tied to numeric observations.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FINAL QUALITY CHECK BEFORE RESPONDING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Before generating the response, verify that:
- Every paragraph references numeric values
- Figures and tables are explicitly referenced
- Risks and confidence levels are clearly stated
- No speculative language is used
- The narrative can be directly placed into a professional PDF report

Now generate the complete narrative.
"""

    model = genai.GenerativeModel("models/gemini-flash-latest")
    response = model.generate_content(prompt)
    return response.text
