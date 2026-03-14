# scripts/build_nutrition_index.py

import os
import json
from typing import List
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer


# --------------------------------------------------
# Configuration
# --------------------------------------------------

PDF_PATH = "nutrition/documents/idn_dietary_guidelines.pdf"
OUTPUT_PATH = "nutrition/documents/idn_chunks.json"

EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

MIN_WORDS = 120
MAX_WORDS = 300


# --------------------------------------------------
# PDF Text Extraction
# --------------------------------------------------

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extracts readable text from a PDF using pypdf.
    Handles binary PDFs correctly.
    """
    reader = PdfReader(pdf_path)
    text_pages = []

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text_pages.append(page_text)

    return "\n".join(text_pages)


# --------------------------------------------------
# Text Cleaning
# --------------------------------------------------

def clean_text(text: str) -> str:
    """
    Cleans extracted PDF text.
    """
    lines = text.splitlines()
    cleaned = []

    for line in lines:
        line = line.strip()
        if len(line) < 3:
            continue
        cleaned.append(line)

    return " ".join(cleaned)


# --------------------------------------------------
# Chunking Logic
# --------------------------------------------------

def chunk_text(text: str) -> List[str]:
    """
    Chunks text into semantically reasonable blocks.
    """
    sentences = text.split(". ")
    chunks = []
    current_chunk = []

    current_word_count = 0

    for sentence in sentences:
        words = sentence.split()
        current_chunk.append(sentence)
        current_word_count += len(words)

        if current_word_count >= MIN_WORDS:
            if current_word_count <= MAX_WORDS:
                chunks.append(". ".join(current_chunk).strip())
                current_chunk = []
                current_word_count = 0

    # Catch remainder
    if current_chunk and current_word_count >= MIN_WORDS:
        chunks.append(". ".join(current_chunk).strip())

    return chunks


# --------------------------------------------------
# Embedding + Save
# --------------------------------------------------

def build_index(chunks: List[str]) -> None:
    """
    Generates embeddings and saves chunk index.
    """
    model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    embeddings = model.encode(chunks, show_progress_bar=True)

    output = []

    for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        output.append({
            "id": f"chunk_{idx}",
            "text": chunk,
            "embedding": embedding.tolist()
        })

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(f"Saved {len(output)} nutrition chunks to {OUTPUT_PATH}")


# --------------------------------------------------
# Main
# --------------------------------------------------

def main():
    print("Extracting PDF text...")
    raw_text = extract_text_from_pdf(PDF_PATH)

    print("Cleaning text...")
    cleaned_text = clean_text(raw_text)

    print("Chunking text...")
    chunks = chunk_text(cleaned_text)

    print(f"Generated {len(chunks)} chunks")

    print("Building embeddings...")
    build_index(chunks)


if __name__ == "__main__":
    main()
