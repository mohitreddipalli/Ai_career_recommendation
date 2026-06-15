"""
Chunking Utilities
For long documents (e.g. career descriptions), split into
manageable chunks before embedding.

Note: For structured CSV records, chunking is usually not needed.
This module is for any free-text documents you add to the system.
"""

def chunk_text(text: str, chunk_size: int = 512, overlap: int = 50) -> list:
    """Split text into overlapping chunks of a fixed character size."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks
