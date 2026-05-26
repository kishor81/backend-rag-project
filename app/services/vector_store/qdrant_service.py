from typing import List
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from app.core.config import settings

client: QdrantClient = QdrantClient(
    host=settings.QDRANT_HOST,
    port=settings.QDRANT_PORT,
)

COLLECTION_NAME: str = "documents"


def create_collection(vector_size: int = 384) -> None:
    existing: List[str] = [
        c.name for c in client.get_collections().collections
    ]
    if COLLECTION_NAME not in existing:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE,
            ),
        )


def store_embeddings(
    chunks: List[str],
    embeddings: List[List[float]]
) -> None:
    create_collection(len(embeddings[0]))

    points: List[PointStruct] = [
        PointStruct(
            id=idx,
            vector=embedding,
            payload={"text": chunk},
        )
        for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings))
    ]

    client.upsert(collection_name=COLLECTION_NAME, points=points)