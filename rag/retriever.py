
from functools import lru_cache
from pathlib import Path
import re

import numpy as np

from rag.document_loader import load_documents


# --------------------------------------------------
# LOAD DOCUMENTS
# --------------------------------------------------

@lru_cache(maxsize=1)
def _documents():
    return load_documents()


# --------------------------------------------------
# TEXT NORMALIZATION
# --------------------------------------------------

STOPWORDS = {
    "the", "is", "are", "was", "were", "a", "an",
    "to", "of", "in", "on", "for", "and", "or",
    "how", "can", "i", "my", "what", "when", "where",
    "do", "does", "did", "should", "would", "could",
    "me", "please", "tell", "about", "you", "your"
}


def _tokens(text):
    words = re.findall(r"[a-z0-9]+", (text or "").lower())
    return set(words) - STOPWORDS


# --------------------------------------------------
# SPLIT LONG TEXT
# --------------------------------------------------

def _split_long_text(text, max_chars=2200):

    paragraphs = [
        p.strip()
        for p in re.split(r"\n\s*\n", text)
        if p.strip()
    ]

    chunks = []
    current = ""

    for paragraph in paragraphs:

        if len(paragraph) > max_chars:

            if current:
                chunks.append(current)
                current = ""

            words = paragraph.split()
            part = ""

            for word in words:

                if len(part) + len(word) + 1 > max_chars:

                    if part:
                        chunks.append(part)

                    part = word

                else:
                    part = (part + " " + word).strip()

            if part:
                chunks.append(part)

            continue

        if len(current) + len(paragraph) + 2 <= max_chars:

            current = (current + "\n\n" + paragraph).strip()

        else:

            if current:
                chunks.append(current)

            current = paragraph

    if current:
        chunks.append(current)

    return chunks


# --------------------------------------------------
# LIBRARY BRANCH NORMALIZATION
# --------------------------------------------------

def _normalize_library_branch(heading):

    value = heading.lower()

    if "ai" in value and "ml" in value:
        return "aiml"

    if "computer science" in value or "cse" in value:
        return "cse"

    if "electronics" in value or "ece" in value:
        return "ece"

    if "mechanical" in value:
        return "mechanical"

    if "civil" in value:
        return "civil"

    return value.strip()


# --------------------------------------------------
# LIBRARY DOCUMENT CHUNKING
# --------------------------------------------------

def _split_library_document(doc):

    lines = doc["text"].splitlines()

    chunks = []

    current_branch = None
    current_subject = None
    current_content = []

    def save_subject():

        if not current_branch or not current_subject:
            return

        content = "\n".join(current_content).strip()

        if not content:
            return

        full_text = (
            f"Branch: {current_branch}\n"
            f"Subject: {current_subject}\n\n"
            f"{content}"
        )

        parts = (
            [full_text]
            if len(full_text) <= 2200
            else _split_long_text(full_text, 2200)
        )

        for part in parts:

            if len(_tokens(part)) < 3:
                continue

            chunks.append({

                "text": part,
                "category": doc["category"],
                "filename": doc["filename"],
                "path": doc["path"],
                "branch": current_branch,
                "subject": current_subject

            })

    for line in lines:

        section_match = re.match(
            r"^\s*#{0,6}\s*SECTION\s+\d+\s*:\s*(.+)$",
            line,
            re.IGNORECASE
        )

        subject_match = re.match(
            r"^\s*#{1,6}\s*\d+\.\s*(.+?)\s*$",
            line
        )

        if section_match:

            save_subject()

            current_branch = _normalize_library_branch(
                section_match.group(1).strip()
            )

            current_subject = None
            current_content = []

        elif subject_match and current_branch:

            save_subject()

            current_subject = subject_match.group(1).strip()
            current_content = [line]

        elif current_subject:

            current_content.append(line)

    save_subject()

    return chunks


# --------------------------------------------------
# GENERAL DOCUMENT CHUNKING
# --------------------------------------------------

def _split_into_chunks(doc):

    # Library uses its own branch/subject-aware chunking.
    if doc["category"] == "library":
        return _split_library_document(doc)

    text = doc["text"]
    lines = text.splitlines()

    sections = []
    current_section = []

    for line in lines:

        stripped = line.strip()

        match = re.match(
            r"^\d{1,2}[.)]\s+(.{3,120})$",
            stripped
        )

        is_heading = False

        if match:

            heading = match.group(1)
            letters = [c for c in heading if c.isalpha()]

            if letters:

                uppercase_ratio = (
                    sum(c.isupper() for c in letters)
                    / len(letters)
                )

                is_heading = uppercase_ratio >= 0.65

        if is_heading:

            if current_section:
                sections.append(
                    "\n".join(current_section).strip()
                )

            current_section = [stripped]

        else:
            current_section.append(line)

    if current_section:
        sections.append(
            "\n".join(current_section).strip()
        )

    if len(sections) <= 1:
        sections = _split_long_text(text)

    final_chunks = []

    for section in sections:

        if not section.strip():
            continue

        is_grievance_section = (
            doc["category"] == "exam"
            and re.search(
                r"(?im)^19\.\s*EXAMINATION GRIEVANCES",
                section
            )
        )

        if is_grievance_section:

            problem_parts = re.split(
                r"(?im)(?=^PROBLEM\s+\d+\s*:)",
                section
            )

            for part in problem_parts:

                part = part.strip()

                if not part:
                    continue

                if len(part) <= 2200:
                    final_chunks.append(part)

                else:
                    final_chunks.extend(
                        _split_long_text(part, 2200)
                    )

            continue

        if len(section) <= 2200:
            final_chunks.append(section)

        else:
            final_chunks.extend(
                _split_long_text(section, 2200)
            )

    results = []

    for chunk in final_chunks:

        if len(_tokens(chunk)) < 3:
            continue

        results.append({

            "text": chunk,
            "category": doc["category"],
            "filename": doc["filename"],
            "path": doc["path"]

        })

    return results


# --------------------------------------------------
# CREATE CHUNKED DOCUMENT COLLECTION
# --------------------------------------------------

@lru_cache(maxsize=1)
def _chunks():

    all_chunks = []

    for doc in _documents():
        all_chunks.extend(_split_into_chunks(doc))

    print("Total documents loaded:", len(_documents()))
    print("Total searchable chunks:", len(all_chunks))

    return all_chunks


# --------------------------------------------------
# EMBEDDING MODEL
# --------------------------------------------------

@lru_cache(maxsize=1)
def _embedding_model():

    from sentence_transformers import SentenceTransformer

    return SentenceTransformer("all-MiniLM-L6-v2")


# --------------------------------------------------
# HYBRID SEARCH
# --------------------------------------------------

def search_documents(
    question,
    category=None,
    top_k=3,
    filename=None,
    exact_path=None
):

    docs = _chunks()

    if category:

        docs = [
            d for d in docs
            if d["category"] == category.lower()
        ]

    if filename:

        docs = [
            d for d in docs
            if d["filename"] == filename.lower()
        ]

    if exact_path:

        expected_path = Path(exact_path).resolve()

        docs = [
            d for d in docs
            if Path(d["path"]).resolve() == expected_path
        ]

    if not docs:
        return []

    query_tokens = _tokens(question)

    try:

        model = _embedding_model()

        document_texts = [
            d["text"] for d in docs
        ]

        document_embeddings = model.encode(
            document_texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        query_embedding = model.encode(
            [question],
            convert_to_numpy=True,
            normalize_embeddings=True
        )[0]

        semantic_scores = np.dot(
            document_embeddings,
            query_embedding
        )

        scored_results = []

        for index, doc in enumerate(docs):

            document_tokens = _tokens(doc["text"])

            if query_tokens:

                lexical_score = (
                    len(query_tokens & document_tokens)
                    / len(query_tokens)
                )

            else:
                lexical_score = 0

            semantic_score = max(
                0,
                float(semantic_scores[index])
            )

            final_score = (
                0.65 * semantic_score
                + 0.35 * lexical_score
            )

            if final_score > 0.12:

                result = doc.copy()
                result["score"] = round(final_score, 4)

                scored_results.append(result)

        scored_results.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        return scored_results[:top_k]

    except Exception as exc:

        print("RAG embedding search fallback:", exc)

        scored_results = []

        for doc in docs:

            document_tokens = _tokens(doc["text"])

            if not query_tokens:
                continue

            overlap = len(
                query_tokens & document_tokens
            )

            if overlap:

                result = doc.copy()

                result["score"] = round(
                    overlap / len(query_tokens),
                    4
                )

                scored_results.append(result)

        scored_results.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        return scored_results[:top_k]


# --------------------------------------------------
# CLEAR CACHE
# --------------------------------------------------

def clear_document_cache():

    _documents.cache_clear()
    _chunks.cache_clear()
    _embedding_model.cache_clear()
