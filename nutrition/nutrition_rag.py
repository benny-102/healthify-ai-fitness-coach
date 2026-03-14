# nutrition/nutrition_rag.py

import json
import numpy as np
from typing import List
from sentence_transformers import SentenceTransformer


# --------------------------------------------------
# Configuration
# --------------------------------------------------

DOCUMENT_CHUNKS_PATH = "nutrition/documents/idn_chunks.json"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
TOP_K = 3


# --------------------------------------------------
# Load Embedding Model (once)
# --------------------------------------------------

_embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)


# --------------------------------------------------
# Public API
# --------------------------------------------------

def ground_nutrition_answer(
    user_question: str,
    draft_answer: str,
    llm_client
) -> str:
    """
    Refines a draft nutrition answer using Nigerian dietary guidance.
    """

    # 1. Load nutrition chunks
    chunks = _load_nutrition_chunks()

    # 2. Retrieve relevant chunks using embeddings
    relevant_chunks = _retrieve_relevant_chunks(
        user_question=user_question,
        chunks=chunks
    )

    # 3. Ask LLM to refine answer
    refined_answer = _refine_with_llm(
        user_question=user_question,
        draft_answer=draft_answer,
        guidance_chunks=relevant_chunks,
        llm_client=llm_client
    )

    return refined_answer


# --------------------------------------------------
# Internal Helpers
# --------------------------------------------------

def _load_nutrition_chunks() -> List[dict]:
    """
    Loads processed Nigerian dietary guidance chunks with embeddings.
    """
    with open(DOCUMENT_CHUNKS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _retrieve_relevant_chunks(
    user_question: str,
    chunks: List[dict],
    top_k: int = TOP_K
) -> List[str]:
    """
    Retrieves the most relevant nutrition guidance chunks
    using cosine similarity.
    """

    # Embed user question
    query_embedding = _embedding_model.encode(user_question)

    scored_chunks = []

    for chunk in chunks:
        chunk_embedding = np.array(chunk["embedding"])
        score = _cosine_similarity(query_embedding, chunk_embedding)
        scored_chunks.append((score, chunk["text"]))

    # Sort by similarity score (descending)
    scored_chunks.sort(key=lambda x: x[0], reverse=True)

    return [text for _, text in scored_chunks[:top_k]]


def _cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    """
    Computes cosine similarity between two vectors.
    """
    if np.linalg.norm(vec_a) == 0 or np.linalg.norm(vec_b) == 0:
        return 0.0

    return float(
        np.dot(vec_a, vec_b) /
        (np.linalg.norm(vec_a) * np.linalg.norm(vec_b))
    )


def _refine_with_llm(
    user_question: str,
    draft_answer: str,
    guidance_chunks: List[str],
    llm_client
) -> str:
    """
    Uses the LLM to revise the draft answer using Nigerian guidance.
    """

    guidance_text = "\n\n".join(guidance_chunks)

    prompt = f"""
You previously gave the following nutrition advice:

{draft_answer}

Below is trusted Nigerian dietary guidance:

{guidance_text}

Revise the advice to:
- Use Nigerian food examples where appropriate
- Ensure balanced meals and healthy preparation methods
- Keep a friendly, conversational tone
- Do NOT mention any documents, sources, or authorities
- Do NOT sound academic or robotic

Return only the revised answer.
"""

    response = llm_client.generate(
        system_instruction="You are refining nutrition advice.",
        user_prompt=prompt
    )

    return response.strip()
