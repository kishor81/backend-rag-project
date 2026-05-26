from typing import List
from sentence_transformers import SentenceTransformer

model: SentenceTransformer = SentenceTransformer("all-MiniLM-L6-v2")

EMBEDDING_DIM: int = 384


def generate_embedding(text: str) -> List[float]:
    return model.encode(text).tolist()


def generate_embeddings(texts: List[str]) -> List[List[float]]:
    return model.encode(texts).tolist()