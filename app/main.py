from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from sentence_transformers import SentenceTransformer
import numpy as np, os

API_KEY = os.getenv("API_KEY", "week6-demo-key")
class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)
    doc_type: Optional[str] = None
    source: Optional[str] = None
    min_score: float = Field(default=0.0, ge=0.0, le=1.0)

def require_key(x_api_key: str | None = Header(default=None)):
    if x_api_key != API_KEY:
        raise HTTPException(401, "Invalid or missing API key")

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    app.state.items = []
    yield

app = FastAPI(title="Task 1B - Search Filters and Auth", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status":"ok"}

@app.get("/documents", dependencies=[Depends(require_key)])
def documents():
    return {"documents": sorted({x["source"] for x in app.state.items})}

@app.post("/search", dependencies=[Depends(require_key)])
def search(data: SearchRequest):
    if not data.query.strip():
        raise HTTPException(422, "query must not be blank")
    q = app.state.model.encode([data.query], normalize_embeddings=True)[0]
    found = []
    for item in app.state.items:
        if data.doc_type and item["doc_type"] != data.doc_type: continue
        if data.source and item["source"] != data.source: continue
        score = float(np.dot(q, item["vector"]))
        if score >= data.min_score:
            found.append({k:v for k,v in item.items() if k not in ("vector","doc_type")} | {"score":round(score,4)})
    found.sort(key=lambda x:x["score"], reverse=True)
    return {"results":found[:data.top_k]}
