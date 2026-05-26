import os
from typing import Annotated
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.models import Document
from app.schemas.ingestion import IngestionResponse
from app.utils.pdf_loader import extract_pdf_text
from app.services.chunking.fixed_chunk import fixed_size_chunking
from app.services.chunking.semantic_chunk import semantic_chunking
from app.services.embeddings.embedding_service import generate_embedding
from app.services.vector_store.qdrant_service import store_embeddings

router = APIRouter()

UPLOAD_DIR: str = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/ingest", response_model=IngestionResponse)
async def ingest_document(
    file: Annotated[UploadFile, File(description="PDF or TXT file to ingest")],
    chunk_strategy: str = "fixed",
    db: Session = Depends(get_db),
) -> IngestionResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    file_path: str = os.path.join(UPLOAD_DIR, file.filename)
    content: bytes = await file.read()

    with open(file_path, "wb") as buffer:
        buffer.write(content)

    if file.filename.endswith(".txt"):
        text: str = content.decode("utf-8")
    elif file.filename.endswith(".pdf"):
        text = extract_pdf_text(file_path)
    else:
        raise HTTPException(status_code=400, detail="Only PDF and TXT are supported.")

    if chunk_strategy == "fixed":
        chunks = fixed_size_chunking(text)
    elif chunk_strategy == "semantic":
        chunks = semantic_chunking(text)
    else:
        raise HTTPException(status_code=400, detail="Use 'fixed' or 'semantic'.")

    if not chunks:
        raise HTTPException(status_code=422, detail="No content extracted from file.")

    embeddings = [generate_embedding(chunk) for chunk in chunks]
    store_embeddings(chunks=chunks, embeddings=embeddings)

    doc: Document = Document(
        filename=file.filename,
        chunk_strategy=chunk_strategy,
        total_chunks=len(chunks),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    return IngestionResponse.model_validate(doc)