import os
import time
import threading
from typing import List, Dict, Tuple

import openai
import numpy as np

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY

_EMBED_LOCK = threading.Lock()
_ENTRY_EMBEDDINGS: List[np.ndarray] = []
_ENTRY_INDEXES: List[int] = []
_ENTRY_TEXTS: List[str] = []


def _get_embedding_openai(text: str) -> List[float]:
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY not set for embedding generation")
    # Using a general embedding model; adjust as needed
    resp = openai.Embedding.create(input=text, model="text-embedding-3-small")
    return resp["data"][0]["embedding"]


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    if np.linalg.norm(a) == 0 or np.linalg.norm(b) == 0:
        return 0.0
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def build_entry_index(entries: List[Dict]):
    """Builds in-memory embeddings for the provided legal database entries.
    This is safe to call multiple times; it will only compute embeddings for new entries.
    """
    global _ENTRY_EMBEDDINGS, _ENTRY_INDEXES, _ENTRY_TEXTS
    with _EMBED_LOCK:
        start = len(_ENTRY_TEXTS)
        for i, e in enumerate(entries[start:], start=start):
            text = " ".join([
                str(e.get("violation_name", "")),
                str(e.get("law_name", "")),
                str(e.get("section_number", "")),
                str(e.get("description", "")),
                " ".join(e.get("keywords", [])) if isinstance(e.get("keywords"), list) else str(e.get("keywords", "")),
            ])
            try:
                emb = np.array(_get_embedding_openai(text), dtype=np.float32)
            except Exception:
                emb = np.zeros(1536, dtype=np.float32)
            _ENTRY_EMBEDDINGS.append(emb)
            _ENTRY_INDEXES.append(i)
            _ENTRY_TEXTS.append(text)


def semantic_search(entries: List[Dict], query: str, top_k: int = 5) -> List[Tuple[float, Dict]]:
    """Return list of (score, entry) sorted by score desc."""
    if not query:
        return []
    build_entry_index(entries)
    try:
        q_emb = np.array(_get_embedding_openai(query), dtype=np.float32)
    except Exception:
        q_emb = np.zeros_like(_ENTRY_EMBEDDINGS[0]) if _ENTRY_EMBEDDINGS else np.zeros(1536, dtype=np.float32)

    scores = []
    with _EMBED_LOCK:
        for idx, emb in zip(_ENTRY_INDEXES, _ENTRY_EMBEDDINGS):
            score = cosine_similarity(q_emb, emb)
            scores.append((score, entries[idx]))
    scores.sort(key=lambda x: x[0], reverse=True)
    return scores[:top_k]


def ai_chat_proxy(system_prompt: str, user_prompt: str, model: str = "gpt-4o-mini") -> Dict:
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY not set for AI proxy")
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    resp = openai.ChatCompletion.create(model=model, messages=messages, temperature=0.1, max_tokens=800)
    # Backwards-compatible pulling
    if "choices" in resp and len(resp["choices"]) > 0:
        return {"text": resp["choices"][0]["message"]["content"], "raw": resp}
    # Fallback
    return {"text": str(resp), "raw": resp}
