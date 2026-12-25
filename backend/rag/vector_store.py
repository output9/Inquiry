import os
import shutil
import uuid
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from backend.config import GOOGLE_API_KEY

CHROMA_BASE_DIR = "chroma_stores"

def get_embeddings():
    return GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=GOOGLE_API_KEY
    )

def create_vector_store(topic_id: str, documents: list):
    # Each research run gets a fresh, unique store — never reused across runs,
    # even for the same topic text. This prevents stale/filtered-out documents
    # from a previous run silently persisting and contaminating a new run's
    # retrieval results.
    unique_id = f"{topic_id}_{uuid.uuid4().hex[:8]}"
    persist_dir = os.path.join(CHROMA_BASE_DIR, unique_id)

    if os.path.exists(persist_dir):
        shutil.rmtree(persist_dir)
    os.makedirs(persist_dir, exist_ok=True)

    embeddings = get_embeddings()
    vector_store = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=persist_dir
    )
    return vector_store

def load_vector_store(topic_id: str):
    persist_dir = os.path.join(CHROMA_BASE_DIR, topic_id)
    embeddings = get_embeddings()
    return Chroma(
        persist_directory=persist_dir,
        embedding_function=embeddings
    )