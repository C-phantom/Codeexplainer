import unittest
from unittest.mock import Mock, patch

from rag.embed import GeminiEmbeddings


class GeminiEmbeddingTests(unittest.TestCase):
    def test_document_embeddings_keep_empty_positions_and_use_retrieval_task(self) -> None:
        client = Mock()
        client.embed_documents.return_value = [[1.0, 2.0], [3.0, 4.0]]
        provider = GeminiEmbeddings(dimensions=2)

        with patch.object(provider, "_get_client", return_value=client):
            embeddings = provider.embed_texts(["first", "", "third"])

        self.assertEqual(embeddings, [[1.0, 2.0], [0.0, 0.0], [3.0, 4.0]])
        client.embed_documents.assert_called_once_with(
            ["first", "third"],
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=2,
        )

    def test_query_embedding_uses_query_retrieval_task(self) -> None:
        client = Mock()
        client.embed_query.return_value = [1.0, 2.0]
        provider = GeminiEmbeddings(dimensions=2)

        with patch.object(provider, "_get_client", return_value=client):
            embedding = provider.embed_query("search query")

        self.assertEqual(embedding, [1.0, 2.0])
        client.embed_query.assert_called_once_with(
            "search query",
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=2,
        )


if __name__ == "__main__":
    unittest.main()
