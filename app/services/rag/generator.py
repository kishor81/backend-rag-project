from typing import List, Dict, Any
from groq import Groq
from app.core.config import settings

client: Groq = Groq(api_key=settings.GROQ_API_KEY)


def generate_response(
    context: str,
    query: str,
    history: List[Dict[str, Any]] | None = None
) -> str:
    history = history or []

    messages: List[Dict[str, str]] = [
        {
            "role": "system",
            "content": (
                "You are a helpful AI assistant. "
                "Answer the user's question using only the provided context. "
                "If the answer is not in the context, say so honestly."
            ),
        }
    ]

    for msg in history:
        messages.append(msg)

    messages.append({
        "role": "user",
        "content": f"Context:\n{context}\n\nQuestion:\n{query}",
    })

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=0.3,
    )

    return response.choices[0].message.content