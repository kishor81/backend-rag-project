import json
from typing import Dict, Any
from groq import Groq
from app.core.config import settings

client: Groq = Groq(api_key=settings.GROQ_API_KEY)


def extract_booking_details(text: str) -> Dict[str, Any]:
    prompt: str = f"""
Extract booking information from the text below.
Return ONLY a valid JSON object with no extra text or markdown.

Fields:
- name (string)
- email (string)
- interview_date (string, format: YYYY-MM-DD)
- interview_time (string, format: HH:MM)

Text:
{text}
"""
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0,
    )

    content: str = response.choices[0].message.content.strip()
    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]

    return json.loads(content)