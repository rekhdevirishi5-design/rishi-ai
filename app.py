
import os
import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Rishi AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://rekhdevirishi5-design.github.io",
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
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
            detail="Gemini API key is not configured."
        )

    url = (
        "https://generativelanguage.googleapis.com/"
        "v1beta/models/gemini-3.8-flash:generateContent"
    )

    try:
        response = requests.post(
            url,
            headers={"x-goog-api-key": api_key},
            json={
                "contents": [{
                    "parts": [{"text": question}]
                }]
            },
            timeout=60
        )

        response.raise_for_status()
        result = response.json()

        answer = "".join(
            part.get("text", "")
            for part in result["candidates"][0]["content"]["parts"]
        )

        return {
            "question": question,
            "answer": answer
        }

    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Gemini service is temporarily unavailable."
        )
    except (KeyError, IndexError):
        raise HTTPException(
            status_code=502,
            detail="Gemini returned an unexpected response."
        )
