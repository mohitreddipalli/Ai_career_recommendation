import hashlib
from functools import lru_cache

import chromadb
from sentence_transformers import SentenceTransformer

from .config import get_settings


settings = get_settings()
client = chromadb.PersistentClient(path=settings.chroma_persist_dir)


@lru_cache(maxsize=1)
def get_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


def _collection(name="opportunities"):
    return client.get_or_create_collection(name=name)


def _record_id(record, fallback):
    raw = str(record.get("id") or record.get("title") or fallback)
    digest = hashlib.sha1(raw.encode("utf-8")).hexdigest()[:16]
    return f"{record.get('record_type', 'record')}_{digest}"


def normalize_skills(skills):
    if not skills:
        return []
    if isinstance(skills, str):
        skills = skills.split(",")
    return sorted({str(skill).strip().lower() for skill in skills if str(skill).strip()})


def clean_metadata(record):
    metadata = {}
    for key, value in record.items():
        if value is None:
            continue
        if isinstance(value, list):
            metadata[key] = ", ".join(str(item) for item in value)
        else:
            metadata[key] = str(value)
    return metadata


def record_text(record):
    skills = ", ".join(normalize_skills(record.get("skills_required", [])))
    return "\n".join(
        [
            f"Type: {record.get('record_type', 'opportunity')}",
            f"Title: {record.get('title', '')}",
            f"Company: {record.get('company', '')}",
            f"Location: {record.get('location', '')}",
            f"Domain: {record.get('domain', '')}",
            f"Required Skills: {skills}",
            f"Description: {record.get('description', '')}",
        ]
    )


def upsert_records(records, collection_name="opportunities"):
    if not records:
        return 0

    collection = _collection(collection_name)
    ids = []
    documents = []
    embeddings = []
    metadatas = []

    for index, record in enumerate(records):
        rec = dict(record)
        rec["skills_required"] = normalize_skills(rec.get("skills_required", []))
        rec["id"] = _record_id(rec, index)
        text = record_text(rec)
        ids.append(rec["id"])
        documents.append(text)
        embeddings.append(get_model().encode(text, normalize_embeddings=True).tolist())
        metadatas.append(clean_metadata(rec))

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )
    return len(ids)


def search_records(user_embedding, n_results=25, collection_name="opportunities"):
    try:
        return _collection(collection_name).query(
            query_embeddings=[user_embedding],
            n_results=n_results,
        )
    except Exception:
        return {"ids": [[]], "distances": [[]], "metadatas": [[]], "documents": [[]]}


def list_records(collection_name="opportunities"):
    try:
        data = _collection(collection_name).get()
    except Exception:
        return []

    records = []
    for metadata in data.get("metadatas", []) or []:
        record = dict(metadata or {})
        record["skills_required"] = normalize_skills(record.get("skills_required", ""))
        records.append(record)
    return records


def clear_collection(collection_name="opportunities"):
    collection = _collection(collection_name)
    ids = collection.get().get("ids", [])
    if ids:
        collection.delete(ids=ids)
    return len(ids)


def ensure_records(records, collection_name="opportunities"):
    existing = list_records(collection_name)
    if existing:
        return existing
    upsert_records(records, collection_name)
    return list_records(collection_name)


# Backward-compatible names used by older modules.
def store_jobs(jobs):
    return upsert_records(jobs, "opportunities")


def add_jobs(jobs):
    return store_jobs(jobs)


def search_jobs(user_embedding, n_results=25):
    return search_records(user_embedding, n_results, "opportunities")


def clear_jobs():
    return clear_collection("opportunities")
