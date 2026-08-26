import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from prompts import AI_ANALYSIS_PROMPT
from schemas import ResumeAnalysis

load_dotenv()


def get_ai_client() -> OpenAI:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    return OpenAI(
        api_key=api_key,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    )


def analyze_resume_with_ai(resume_text: str, job_description: str) -> ResumeAnalysis:
    try:
        client = get_ai_client()
        model_name = os.getenv("GEMINI_MODEL") or os.getenv("OPENAI_MODEL", "gemini-3.6-flash")

        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": AI_ANALYSIS_PROMPT},
                {
                    "role": "user",
                    "content": (
                        "Job Description:\n"
                        f"{job_description}\n\n"
                        "Resume:\n"
                        f"{resume_text}"
                    ),
                },
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )

        content = response.choices[0].message.content
        if not content:
            raise ValueError("AI returned empty response")

        payload = json.loads(content)
        analysis = ResumeAnalysis.model_validate(payload)
        return analysis
    except Exception as exc:
        raise RuntimeError("AI analysis failed") from exc
