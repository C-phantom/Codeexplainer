import os
from functools import lru_cache

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.runnables import RunnableLambda

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


@lru_cache(maxsize=1)
def _get_gemini_model() -> ChatGoogleGenerativeAI:
    if not GEMINI_API_KEY:
        raise RuntimeError("Set GEMINI_API_KEY in your environment or .env file.")
    return ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        api_key=GEMINI_API_KEY,
    )


llm = RunnableLambda(lambda prompt: _get_gemini_model().invoke(prompt))

RAG_CHUNK_SIZE = int(os.getenv("RAG_CHUNK_SIZE", "800"))
RAG_CHUNK_OVERLAP = int(os.getenv("RAG_CHUNK_OVERLAP", "100"))
RAG_EMBEDDING_MODEL = os.getenv("RAG_EMBEDDING_MODEL", "gemini-embedding-001")
RAG_EMBEDDING_DIMENSIONS = int(os.getenv("RAG_EMBEDDING_DIMENSIONS", "3072"))
VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", os.path.join(os.getcwd(), "vector_db"))
RAG_COLLECTION_NAME = os.getenv("RAG_COLLECTION_NAME", "explainer_rag_gemini")
SUPPORTED_EXTENSIONS = {
    ".py",
    ".js",
    ".ts",
    ".java",
    ".cpp",
    ".c",
    ".cs",
    ".go",
    ".php",
    ".html",
    ".css",
    ".sql",
    ".md",
    ".txt",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
}
SUPPORTED_FILENAMES = {
    "Dockerfile",
    "requirements.txt",
    "package.json",
    "README.md",
}

__all__ = [
    "llm",
    "GEMINI_API_KEY",
    "GEMINI_MODEL",
    "RAG_CHUNK_SIZE",
    "RAG_CHUNK_OVERLAP",
    "RAG_EMBEDDING_MODEL",
    "RAG_EMBEDDING_DIMENSIONS",
    "VECTOR_DB_PATH",
    "RAG_COLLECTION_NAME",
    "SUPPORTED_EXTENSIONS",
    "SUPPORTED_FILENAMES",
]