from typing import List
from qdrant_client import QdrantClient
from app.core.config import settings
from app.services.embeddings.embedding_service import generate_embedding

client: QdrantClient = QdrantClient(
    host=settings.QDRANT_HOST,
    port=settings.QDRANT_PORT,
)

COLLECTION_NAME: str = "documents"


def retrieve_context(query: str, top_k: int = 5) -> List[str]:
    query_embedding: List[float] = generate_embedding(query)

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        limit=top_k,
    )

    contexts: List[str] = []
    if results.points:
        for point in results.points:
            if point.payload and "text" in point.payload:
                contexts.append(point.payload["text"])

    return contexts