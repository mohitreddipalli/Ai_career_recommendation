"""
Data Loader Service
Loads CSV datasets into ChromaDB collections.

Usage:
  python backend/services/data_loader.py
"""
import os
import pandas as pd
import chromadb
from dotenv import load_dotenv

load_dotenv()

CHROMA_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")

def load_internships():
    """Load internships.csv into ChromaDB."""
    # TODO: Implement
    pass

def load_careers():
    """Load careers.csv into ChromaDB."""
    # TODO: Implement
    pass

def load_learning_resources():
    """Load learning_resources.csv into ChromaDB."""
    # TODO: Implement
    pass

if __name__ == "__main__":
    print("Loading datasets into ChromaDB...")
    load_internships()
    load_careers()
    load_learning_resources()
    print("Done.")
