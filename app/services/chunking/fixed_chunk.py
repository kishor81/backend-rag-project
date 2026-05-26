from typing import List


def fixed_size_chunking(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50
) -> List[str]:
    """Split text into fixed-size chunks with optional overlap."""
    chunks: List[str] = []
    start: int = 0

    while start < len(text):
        end: int = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return chunks