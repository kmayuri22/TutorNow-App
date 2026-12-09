"""
RAG (Retrieval-Augmented Generation) Learning Assistant Router

Storage: PostgreSQL via SQLAlchemy (persists across Render restarts).
Retrieval: TF-IDF keyword scoring (no heavy ML dependencies).
Answer generation: Groq API (reuses existing GROQ_API_KEY).
PDF extraction: PyPDF2 (already in requirements.txt).
"""

import os
import re
import uuid
import math
import httpx
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
import models
import auth
from pydantic import BaseModel

load_dotenv()

router = APIRouter(prefix="/api/rag", tags=["RAG Learning Assistant"])

# Keep upload dir for PDFs (best-effort — not relied on for persistence)
RAG_UPLOADS_DIR = Path("rag_uploads")
RAG_UPLOADS_DIR.mkdir(exist_ok=True)

# ── Groq ─────────────────────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL   = "openai/gpt-oss-20b"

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


def chunk_text(text: str, chunk_size: int = 400, overlap: int = 80) -> List[str]:
    words  = text.split()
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


def tf_idf_score(query_tokens: List[str], chunk_text: str, all_texts: List[str]) -> float:
    ct = tokenize(chunk_text)
    if not ct:
        return 0.0
    N, score = len(all_texts), 0.0
    for qt in query_tokens:
        tf  = ct.count(qt) / len(ct)
        df  = sum(1 for t in all_texts if qt in tokenize(t))
        idf = math.log((N + 1) / (df + 1)) + 1
        score += tf * idf
    return score


def retrieve_from_db(question: str, subject: Optional[str], db: Session, top_k: int = 4) -> List[models.RAGChunk]:
    """Query DB for relevant chunks using TF-IDF scoring."""
    query = db.query(models.RAGChunk)
    if subject:
        # Try exact subject match first; fall back to all if none found
        subject_chunks = query.filter(
            func.lower(models.RAGChunk.subject) == subject.lower()
        ).all()
        pool = subject_chunks if subject_chunks else query.all()
    else:
        pool = query.all()

    if not pool:
        return []

    all_texts    = [c.text for c in pool]
    query_tokens = tokenize(question)
    scored = [
        (tf_idf_score(query_tokens, c.text, all_texts), c)
        for c in pool
    ]
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for score, c in scored[:top_k] if score > 0]

# ── Groq call ─────────────────────────────────────────────────────────────

def call_groq(system_msg: str, user_msg: str) -> str:
    if not GROQ_API_KEY:
        raise HTTPException(503, "GROQ_API_KEY is not configured. Add it to Render environment variables.")
    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.post(
                GROQ_API_URL,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": GROQ_MODEL,
                    "messages": [
                        {"role": "system", "content": system_msg},
                        {"role": "user",   "content": user_msg},
                    ],
                    "temperature": 0.3,
                    "max_tokens":  600,
                },
            )
        if resp.status_code == 200:
            return resp.json()["choices"][0]["message"]["content"].strip()
        err = resp.json().get("error", {}).get("message", "Unknown Groq error")
        raise HTTPException(502, f"Groq API error: {err}")
    except httpx.TimeoutException:
        raise HTTPException(504, "Groq API timed out. Please try again.")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(502, f"Could not reach Groq API: {e}")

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
    """Admin: upload a PDF → extract text → chunk → store in PostgreSQL."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported.")

    # Save PDF locally (best-effort; used only during this request for extraction)
    safe_name = f"{uuid.uuid4().hex}_{file.filename}"
    save_path = RAG_UPLOADS_DIR / safe_name
    content   = await file.read()
    save_path.write_bytes(content)

    # Extract text
    raw_text = extract_text_from_pdf(str(save_path))
    if not raw_text.strip():
        save_path.unlink(missing_ok=True)
        raise HTTPException(400, "No readable text found in this PDF. It may be scanned/image-only.")

    # Chunk
    chunks = chunk_text(raw_text)
    if not chunks:
        save_path.unlink(missing_ok=True)
        raise HTTPException(400, "Could not extract meaningful text chunks.")

    # Persist to DB
    doc_id  = uuid.uuid4().hex
    doc_row = models.RAGDocument(
        id            = doc_id,
        subject       = subject,
        document_name = document_name,
        uploaded_by   = current_user.name,
        chunk_count   = len(chunks),
    )
    db.add(doc_row)

    for i, text in enumerate(chunks):
        db.add(models.RAGChunk(
            id            = f"{doc_id}_{i}",
            doc_id        = doc_id,
            subject       = subject,
            document_name = document_name,
            text          = text,
            chunk_index   = i,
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
    """Admin: list all indexed documents."""
    docs = db.query(models.RAGDocument).order_by(models.RAGDocument.created_at.desc()).all()
    return [
        {
            "id":            d.id,
            "subject":       d.subject,
            "document_name": d.document_name,
            "uploaded_by":   d.uploaded_by,
            "chunk_count":   d.chunk_count,
            "created_at":    d.created_at,
        }
        for d in docs
    ]


@router.delete("/admin/documents/{doc_id}")
def delete_document(
    doc_id: str,
    current_user: models.User = Depends(auth.RoleChecker(["Admin"])),
    db: Session = Depends(get_db),
):
    """Admin: delete a document and all its chunks from the database."""
    doc = db.query(models.RAGDocument).filter(models.RAGDocument.id == doc_id).first()
    if not doc:
        raise HTTPException(404, "Document not found.")
    db.delete(doc)   # cascades to RAGChunk rows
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
    Student: ask a question.
    1. Retrieve relevant chunks from DB via TF-IDF scoring
    2. Build a grounded prompt with retrieved context
    3. Send to Groq for answer generation
    4. Return answer + source book names
    """
    if not request.question.strip():
        raise HTTPException(400, "Question cannot be empty.")

    total_chunks = db.query(models.RAGChunk).count()
    if total_chunks == 0:
        return {
            "answer":  "The knowledge library is empty. Please ask your admin to upload study materials first.",
            "sources": [],
            "from_kb": False,
        }

    relevant = retrieve_from_db(request.question.strip(), request.subject, db, top_k=4)

    if not relevant:
        return {
            "answer": (
                "I couldn't find relevant information about this in the uploaded study materials. "
                "Please check if the correct subject materials have been uploaded, "
                "or try rephrasing your question."
            ),
            "sources": [],
            "from_kb": False,
        }

    # Deduplicated source list
    seen, sources = set(), []
    for c in relevant:
        key = (c.document_name, c.subject)
        if key not in seen:
            seen.add(key)
            sources.append({"document_name": c.document_name, "subject": c.subject})

    context    = "\n\n---\n\n".join(c.text for c in relevant)
    system_msg = (
        "You are a helpful educational assistant for TutorNow.\n"
        "Answer the student's question using ONLY the context provided below.\n"
        "If the answer is not in the context, say: "
        "'I could not find this in the uploaded study materials.'\n"
        "Be clear, concise and educational. Use simple language suitable for students.\n"
        "Do NOT invent information not present in the context."
    )
    user_msg = (
        f"CONTEXT FROM STUDY MATERIALS:\n{context}\n\n"
        f"STUDENT QUESTION: {request.question.strip()}\n\n"
        "ANSWER:"
    )

    answer = call_groq(system_msg, user_msg)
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
        "chromadb":        True,            # kept for UI compatibility
        "embedder":        True,            # kept for UI compatibility
        "ollama_running":  bool(GROQ_API_KEY),
        "ollama_model":    GROQ_MODEL,
        "document_count":  total_chunks,
        "total_documents": total_docs,
        "ollama_url":      GROQ_API_URL,
        "engine":          "Groq API + TF-IDF retrieval (PostgreSQL storage)",
    }


@router.get("/subjects")
def list_subjects(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db),
):
    rows = db.query(models.RAGChunk.subject).distinct().all()
    return {"subjects": sorted(r[0] for r in rows if r[0])}
