
import os
import requests

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Rishi AI API")

# Allow your GitHub Pages website to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://rekhdevirishi5-design.github.io",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Rishi AI is online!"}


@app.get("/ask")
def ask(question: str):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY is not configured in Vercel."
        )

    url = (
        "https://generativelanguage.googleapis.com/"
        "v1beta/models/gemini-3.8-flash:generateContent"
    )

    try:
        response = requests.post(
            url,
            headers={
                "x-goog-api-key": api_key,
                "Content-Type": "application/json"
            },
            json={
                "contents": [
                    {
                        "parts": [
                            {"text": question}
                        ]
                    }
                ]
            },
            timeout=60
        )

        response.raise_for_status()
        result = response.json()

        candidates = result.get("candidates", [])

        if not candidates:
            raise HTTPException(
                status_code=502,
                detail="Gemini returned no answer."
            )

        parts = candidates[0].get("content", {}).get("parts", [])

        answer = "".join(
            part.get("text", "") for part in parts
        )

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="Gemini returned an empty answer."
            )

        return {
            "question": question,
            "answer": answer
        }

    except requests.HTTPError as e:
        status = e.response.status_code
        detail = e.response.text[:1000]

        raise HTTPException(
            status_code=502,
            detail=f"Gemini API error ({status}): {detail}"
        )

    except requests.RequestException as e:
        raise HTTPException(
            status_code=502,
            detail=f"Connection error: {type(e).__name__}"
        )
