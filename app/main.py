from fastapi import FastAPI
from app.db.session import engine
from app.db.models import Base
from app.api.v1.endpoints.rag import router as rag_router
from app.api.v1.endpoints.ingestion import router as ingestion_router
from app.api.v1.endpoints.booking import router as booking_router
from app.services.vector_store.qdrant_service import create_collection

Base.metadata.create_all(bind=engine)
create_collection(vector_size=384)

app = FastAPI(
    title="RAG API",
    description="Document ingestion and conversational RAG backend",
    version="1.0.0",
)

app.include_router(rag_router, prefix="/api/v1", tags=["RAG"])
app.include_router(ingestion_router, prefix="/api/v1", tags=["Ingestion"])
app.include_router(booking_router, prefix="/api/v1", tags=["Bookings"])


@app.get("/", tags=["Health"])
def root() -> dict:
    return {"message": "RAG API Running"}