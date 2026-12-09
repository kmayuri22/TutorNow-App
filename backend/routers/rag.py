"""
RAG (Retrieval-Augmented Generation) AI Learning Assistant Router

Storage  : PostgreSQL via SQLAlchemy — persists across Render restarts.
Retrieval: TF-IDF keyword scoring — no ML dependencies, no API keys.
Answering: Pure retrieval — returns the most relevant text directly from
           the uploaded study materials. No external API required.
PDF extraction: PyPDF2.
"""

import re
import uuid
import math
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
import models
import auth
from pydantic import BaseModel

router = APIRouter(prefix="/api/rag", tags=["RAG AI Learning Assistant"])

RAG_UPLOADS_DIR = Path("rag_uploads")
RAG_UPLOADS_DIR.mkdir(exist_ok=True)

# ── PDF helpers ───────────────────────────────────────────────────────────

def extract_text_from_pdf(path: str) -> str:
    try:
        import PyPDF2
        parts = []
        with open(path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                t = page.extract_text()
                if t:
                    parts.append(t.strip())
        return "\n".join(parts)
    except ImportError:
        raise HTTPException(503, "PyPDF2 not installed. Run: pip install pypdf2")
    except Exception as e:
        raise HTTPException(400, f"PDF extraction failed: {e}")


def chunk_text(text: str, chunk_size: int = 150, overlap: int = 30) -> List[str]:
    words = text.split()
    chunks, start = [], 0
    while start < len(words):
        end   = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end]).strip()
        if chunk:
            chunks.append(chunk)
        if end == len(words):
            break
        start += chunk_size - overlap
    return chunks

# ── TF-IDF retrieval ──────────────────────────────────────────────────────

def tokenize(text: str) -> List[str]:
    return re.findall(r"\b[a-z0-9]+\b", text.lower())


def stem(word: str) -> str:
    """Lightweight stemmer — strips common suffixes for better matching.
    Excludes subject names (physics, mathematics etc.) from stemming."""
    # Never stem these — they are exact subject keywords
    NO_STEM = {"physics", "mathematics", "chemistry", "biology", "economics",
               "graphics", "statistics", "dynamics", "mechanics", "electronics"}
    if word in NO_STEM:
        return word
    for suffix in ("ing", "tion", "ions", "ings", "ed", "er", "ers", "ly", "ies", "es", "s"):
        if len(word) > len(suffix) + 3 and word.endswith(suffix):
            return word[: -len(suffix)]
    return word


def stem_tokens(tokens: List[str]) -> set:
    return {stem(t) for t in tokens}


def tf_idf_score(query_tokens: List[str], chunk_text_str: str, all_texts: List[str]) -> float:
    ct = tokenize(chunk_text_str)
    if not ct:
        return 0.0
    N, score = len(all_texts), 0.0
    for qt in query_tokens:
        tf  = ct.count(qt) / len(ct)
        df  = sum(1 for t in all_texts if qt in tokenize(t))
        idf = math.log((N + 1) / (df + 1)) + 1
        score += tf * idf
    return score



# Minimum TF-IDF score — kept low because chunks are large (400 words)
# The meaningful keyword check below is the primary guard against irrelevant answers
MIN_RELEVANCE_SCORE = 0.05

# A question must share at least this many meaningful (non-stopword) tokens
# with the retrieved chunk — avoids matching purely on "what", "is", "the" etc.
STOPWORDS = {
    "what", "is", "the", "a", "an", "in", "of", "to", "and", "or",
    "how", "why", "when", "where", "who", "which", "are", "was",
    "does", "do", "it", "this", "that", "can", "explain", "tell",
    "me", "about", "give", "define", "describe", "find", "show",
}

def meaningful_tokens(text: str) -> List[str]:
    """Return tokens that are not common stop-words."""
    return [t for t in tokenize(text) if t not in STOPWORDS and len(t) > 2]


def retrieve_from_db(question: str, subject: Optional[str],
                     db: Session, top_k: int = 4) -> List[models.RAGChunk]:
    query = db.query(models.RAGChunk)
    if subject:
        subject_pool = query.filter(
            func.lower(models.RAGChunk.subject) == subject.lower()
        ).all()
        pool = subject_pool if subject_pool else query.all()
    else:
        pool = query.all()

    if not pool:
        return []

    all_texts    = [c.text for c in pool]
    query_tokens = tokenize(question)
    q_meaningful = set(meaningful_tokens(question))
    q_stemmed    = stem_tokens(q_meaningful)   # stemmed version for fuzzy match

    scored = []
    for c in pool:
        score = tf_idf_score(query_tokens, c.text, all_texts)
        if score < MIN_RELEVANCE_SCORE:
            continue
        # Match using stemmed tokens so "newtons"→"newton", "sorting"→"sort" etc.
        chunk_stemmed = stem_tokens(tokenize(c.text))
        keyword_hits  = len(q_stemmed & chunk_stemmed)
        if len(q_stemmed) == 0:
            continue
        # Require at least 1 stemmed keyword to match
        if keyword_hits < 1:
            continue
        scored.append((score, c))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:top_k]]


def build_answer(question: str, chunks: List[models.RAGChunk]) -> str:
    """
    Build a structured answer directly from retrieved text chunks.
    No external API — purely from study material content.
    """
    # Combine top chunks into one readable answer
    combined = "\n\n".join(c.text for c in chunks)

    # Try to find the most relevant sentences containing query keywords
    q_tokens = set(tokenize(question))
    sentences = re.split(r'(?<=[.!?])\s+', combined)

    # Score each sentence by keyword overlap
    scored_sentences = []
    for sent in sentences:
        s_tokens = set(tokenize(sent))
        overlap  = len(q_tokens & s_tokens)
        if overlap > 0 and len(sent.strip()) > 30:
            scored_sentences.append((overlap, sent.strip()))

    scored_sentences.sort(key=lambda x: x[0], reverse=True)

    if scored_sentences:
        # Take top 6 most relevant sentences
        top_sentences = [s for _, s in scored_sentences[:6]]
        answer = " ".join(top_sentences)
        # Trim to reasonable length
        if len(answer) > 1200:
            answer = answer[:1200].rsplit(" ", 1)[0] + "..."
        return answer
    else:
        # Fallback: return first 800 chars of combined text
        return combined[:800].rsplit(" ", 1)[0] + ("..." if len(combined) > 800 else "")

# ── Schemas ───────────────────────────────────────────────────────────────

class RAGQuestionRequest(BaseModel):
    question: str
    subject: Optional[str] = None

# ── Admin: Upload ─────────────────────────────────────────────────────────

@router.post("/admin/upload")
async def upload_document(
    file: UploadFile = File(...),
    subject: str = Form(...),
    document_name: str = Form(...),
    current_user: models.User = Depends(auth.RoleChecker(["Admin"])),
    db: Session = Depends(get_db),
):
    """Admin: upload a PDF → extract → chunk → store in PostgreSQL."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported.")

    safe_name = f"{uuid.uuid4().hex}_{file.filename}"
    save_path = RAG_UPLOADS_DIR / safe_name
    content   = await file.read()
    save_path.write_bytes(content)

    raw_text = extract_text_from_pdf(str(save_path))
    if not raw_text.strip():
        save_path.unlink(missing_ok=True)
        raise HTTPException(400, "No readable text found. The PDF may be image-only/scanned.")

    chunks = chunk_text(raw_text)
    if not chunks:
        save_path.unlink(missing_ok=True)
        raise HTTPException(400, "Could not extract meaningful text chunks.")

    doc_id  = uuid.uuid4().hex
    doc_row = models.RAGDocument(
        id=doc_id, subject=subject,
        document_name=document_name,
        uploaded_by=current_user.name,
        chunk_count=len(chunks),
    )
    db.add(doc_row)
    for i, text in enumerate(chunks):
        db.add(models.RAGChunk(
            id=f"{doc_id}_{i}", doc_id=doc_id,
            subject=subject, document_name=document_name,
            text=text, chunk_index=i,
        ))
    db.commit()

    return {
        "message":       f"Uploaded and indexed '{document_name}' with {len(chunks)} chunks.",
        "doc_id":        doc_id,
        "subject":       subject,
        "document_name": document_name,
        "chunk_count":   len(chunks),
    }


@router.get("/admin/documents")
def list_documents(
    current_user: models.User = Depends(auth.RoleChecker(["Admin"])),
    db: Session = Depends(get_db),
):
    docs = db.query(models.RAGDocument).order_by(models.RAGDocument.created_at.desc()).all()
    return [
        {
            "id": d.id, "subject": d.subject,
            "document_name": d.document_name,
            "uploaded_by": d.uploaded_by,
            "chunk_count": d.chunk_count,
            "created_at": d.created_at,
        }
        for d in docs
    ]


@router.delete("/admin/documents/{doc_id}")
def delete_document(
    doc_id: str,
    current_user: models.User = Depends(auth.RoleChecker(["Admin"])),
    db: Session = Depends(get_db),
):
    doc = db.query(models.RAGDocument).filter(models.RAGDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(404, "Document not found.")
    db.delete(doc)
    db.commit()
    return {"message": f"Deleted '{doc.document_name}' and all its chunks."}


# ── Student: Ask a question ───────────────────────────────────────────────

@router.post("/ask")
def ask_question(
    request: RAGQuestionRequest,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db),
):
    """
    Student: ask a question answered purely from uploaded study materials.
    1. Count total chunks — if zero, tell student KB is empty.
    2. Retrieve top-4 most relevant chunks via TF-IDF.
    3. Build a direct answer from the retrieved text (no external API).
    4. Return answer + source document names.
    """
    if not request.question.strip():
        raise HTTPException(400, "Question cannot be empty.")

    total = db.query(models.RAGChunk).count()
    if total == 0:
        return {
            "answer":  "The knowledge library is empty. Please ask your admin to upload study materials first.",
            "sources": [],
            "from_kb": False,
        }

    relevant = retrieve_from_db(request.question.strip(), request.subject, db, top_k=4)
    if not relevant:
        return {
            "answer": (
                "I couldn't find relevant information about this topic in the uploaded study materials. "
                "Please check if the correct subject materials have been uploaded, "
                "or try rephrasing your question."
            ),
            "sources": [],
            "from_kb": False,
        }

    # Deduplicate sources
    seen, sources = set(), []
    for c in relevant:
        key = (c.document_name, c.subject)
        if key not in seen:
            seen.add(key)
            sources.append({"document_name": c.document_name, "subject": c.subject})

    answer = build_answer(request.question.strip(), relevant)
    return {"answer": answer, "sources": sources, "from_kb": True}


# ── Status & subjects ─────────────────────────────────────────────────────

@router.get("/status")
def rag_status(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db),
):
    total_chunks = db.query(models.RAGChunk).count()
    total_docs   = db.query(models.RAGDocument).count()
    return {
        "chromadb":        True,
        "embedder":        True,
        "ollama_running":  True,       # always ready — no external service needed
        "ollama_model":    "TF-IDF Retrieval (no API key required)",
        "document_count":  total_chunks,
        "total_documents": total_docs,
        "ollama_url":      "local",
        "engine":          "Pure RAG — TF-IDF retrieval from PostgreSQL (no API key)",
    }


@router.get("/subjects")
def list_subjects(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db),
):
    rows = db.query(models.RAGChunk.subject).distinct().all()
    return {"subjects": sorted(r[0] for r in rows if r[0])}
