import json
import re

from google import genai

from config import Config


client = genai.Client(
    api_key=Config.GEMINI_API_KEY
)


def analyze_resume(resume_text, job_description=""):

    prompt = f"""
You are a professional resume and ATS analyzer.

Analyze the resume below against the job description.

RESUME:
----------------
{resume_text}
----------------

JOB DESCRIPTION:
----------------
{job_description}
----------------

Return ONLY valid JSON.

Use exactly this structure:

{{
    "professional_summary": "string",
    "strengths": ["string"],
    "weaknesses": ["string"],
    "skills_found": ["string"],
    "missing_skills": ["string"],
    "keywords_found": ["string"],
    "missing_keywords": ["string"],
    "recommendations": ["string"],
    "job_match_percentage": 0
}}

Rules:

- Do not invent experience.
- Do not invent qualifications.
- Only identify skills actually present in the resume.
- Compare the resume with the job description.
- Give practical recommendations.
- job_match_percentage must be an integer from 0 to 100.
- Return JSON only.
"""

    try:

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        content = response.text.strip()

        # Remove markdown code fences
        content = re.sub(
            r"^```json\s*",
            "",
            content,
            flags=re.IGNORECASE
        )

        content = re.sub(
            r"^```\s*",
            "",
            content
        )

        content = re.sub(
            r"\s*```$",
            "",
            content
        )

        content = content.strip()

        result = json.loads(content)

        # Basic validation
        required_fields = [
            "professional_summary",
            "strengths",
            "weaknesses",
            "skills_found",
            "missing_skills",
            "keywords_found",
            "missing_keywords",
            "recommendations",
            "job_match_percentage"
        ]

        for field in required_fields:

            if field not in result:
                raise ValueError(
                    f"Missing field from Gemini response: {field}"
                )

        return result

    except json.JSONDecodeError as error:

        raise RuntimeError(
            f"Gemini returned invalid JSON: {error}"
        )

    except Exception as error:

        print("\n========== GEMINI ERROR ==========")
        print(type(error).__name__)
        print(str(error))
        print("==================================\n")

        raise RuntimeError(
            f"Gemini API error: {error}"
        )