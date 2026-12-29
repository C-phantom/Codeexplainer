"""Simple end-to-end test script for the RAG foundation."""

from __future__ import annotations

import logging
from pathlib import Path

from rag.ingest import ingest_project
from rag.retrieve import retrieve

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")


def main() -> None:
    """Index the current project and retrieve chunks for a sample query."""
    project_dir = Path(__file__).resolve().parent
    print(f"Indexing project: {project_dir}")
    indexed = ingest_project(project_dir, reset=True)
    print(f"Indexed {indexed} chunks")

    query = "What does graph.py do?"
    results = retrieve(query, k=5)
    print(f"\nTop retrieved chunks for: {query}")
    for index, result in enumerate(results, start=1):
        metadata = result.get("metadata", {})
        print(f"\n[{index}] Score: {result.get('score')}")
        print(f"File: {metadata.get('filepath')}")
        print(f"Chunk: {metadata.get('chunk_number')}")
        print("Text:")
        print(result.get("text", "")[:800])


if __name__ == "__main__":
    main()
