# api.py

from dotenv import load_dotenv
load_dotenv()  # IMPORTANT: charger les clés AVANT d'importer les autres modules

from typing import List, Optional
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from classifier import classify_and_handle_query, classify_and_handle_query_stream
from websearch_agent import get_football_news

# === 🚀 FastAPI Setup ===
app = FastAPI()

# CORS for Streamlit or any frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # You can limit this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# === 🧠 Message / Query models ===
class ChatMessage(BaseModel):
    role: str  # "user" ou "assistant"
    content: str


class QueryInput(BaseModel):
    query: str
    match: str = ""  # From UI, can be logged or used for future enhancement
    history: List[ChatMessage] = Field(default_factory=list)


def _history_as_dicts(history: List[ChatMessage]) -> list:
    return [{"role": m.role, "content": m.content} for m in (history or [])]


# === 📡 API Endpoints ===
@app.post("/query")
def query_api(data: QueryInput):
    print(f"🟡 Incoming query: {data.query} | Match: {data.match} | Hist: {len(data.history)} msgs")
    response = classify_and_handle_query(data.query, history=_history_as_dicts(data.history))
    return {"response": response}


@app.post("/query/stream")
def query_stream_api(data: QueryInput):
    """Streame la réponse en Server-Sent Events-like (text/plain chunks)."""
    print(f"🟢 STREAM query: {data.query} | Hist: {len(data.history)} msgs")
    history = _history_as_dicts(data.history)

    def gen():
        try:
            for chunk in classify_and_handle_query_stream(data.query, history=history):
                if chunk:
                    yield chunk
        except Exception as e:
            yield f"\n⚠️ Erreur streaming : {e}"

    return StreamingResponse(gen(), media_type="text/plain; charset=utf-8")


@app.get("/news")
def news_api(limit: int = 8):
    """Renvoie les dernières news foot pour le carrousel Twitter."""
    items = get_football_news(limit=limit)
    return {"items": items}
