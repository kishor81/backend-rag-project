from typing import List
import numpy as np
from app.services.embeddings.embedding_service import generate_embedding


def _cosine_similarity(a: List[float], b: List[float]) -> float:
    vec_a = np.array(a)
    vec_b = np.array(b)
    denom = np.linalg.norm(vec_a) * np.linalg.norm(vec_b)
    if denom == 0:
        return 0.0
    return float(np.dot(vec_a, vec_b) / denom)


def semantic_chunking(
    text: str,
    similarity_threshold: float = 0.75
) -> List[str]:
    """
    Split text into semantically coherent chunks using
    embedding cosine similarity between sentences.
    """
    sentences: List[str] = [
        s.strip()
        for s in text.replace("\n", " ").split(".")
        if s.strip()
    ]

    if not sentences:
        return [text]
    if len(sentences) == 1:
        return sentences

    sentence_embeddings: List[List[float]] = [
        generate_embedding(s) for s in sentences
    ]

    chunks: List[str] = []
    current_sentences: List[str] = [sentences[0]]
    current_embedding: List[float] = sentence_embeddings[0]

    for i in range(1, len(sentences)):
        similarity: float = _cosine_similarity(
            current_embedding, sentence_embeddings[i]
        )
        if similarity >= similarity_threshold:
            current_sentences.append(sentences[i])
            current_embedding = list(
                np.mean([current_embedding, sentence_embeddings[i]], axis=0)
            )
        else:
            chunks.append(". ".join(current_sentences) + ".")
            current_sentences = [sentences[i]]
            current_embedding = sentence_embeddings[i]

    if current_sentences:
        chunks.append(". ".join(current_sentences) + ".")

    return chunks