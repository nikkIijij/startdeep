"""RAG document retrieval from flood safety knowledge base."""

from __future__ import annotations

from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

KNOWLEDGE_DIR = Path(__file__).resolve().parents[2] / "data" / "knowledge"
COLLECTION_NAME = "flood_safety"


class DocumentRetriever:
    def __init__(self) -> None:
        self._client = chromadb.Client()
        self._embedding_fn = SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        self._collection = self._client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=self._embedding_fn,
        )
        self._indexed = False

    def _chunk_text(self, text: str, chunk_size: int = 500) -> list[str]:
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        chunks: list[str] = []
        current = ""

        for para in paragraphs:
            if len(current) + len(para) < chunk_size:
                current = f"{current}\n\n{para}".strip()
            else:
                if current:
                    chunks.append(current)
                current = para

        if current:
            chunks.append(current)

        return chunks or [text[:chunk_size]]

    def index_documents(self) -> int:
        if self._indexed and self._collection.count() > 0:
            return self._collection.count()

        self._client.delete_collection(COLLECTION_NAME)
        self._collection = self._client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=self._embedding_fn,
        )

        docs: list[str] = []
        metadatas: list[dict] = []
        ids: list[str] = []

        for file_path in sorted(KNOWLEDGE_DIR.glob("*.md")):
            content = file_path.read_text(encoding="utf-8")
            title = file_path.stem.replace("_", " ").title()
            for i, chunk in enumerate(self._chunk_text(content)):
                docs.append(chunk)
                metadatas.append({"source": file_path.name, "title": title})
                ids.append(f"{file_path.stem}_{i}")

        if docs:
            self._collection.add(documents=docs, metadatas=metadatas, ids=ids)

        self._indexed = True
        return len(docs)

    def retrieve(self, query: str, top_k: int = 4) -> list[dict]:
        if self._collection.count() == 0:
            self.index_documents()

        if self._collection.count() == 0:
            return []

        results = self._collection.query(query_texts=[query], n_results=min(top_k, self._collection.count()))

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        return [
            {
                "content": doc,
                "source": meta.get("source", "unknown"),
                "title": meta.get("title", ""),
                "relevance": round(1 - dist, 3) if dist <= 1 else 0.5,
            }
            for doc, meta, dist in zip(documents, metadatas, distances)
        ]

    def format_context(self, chunks: list[dict]) -> str:
        if not chunks:
            return ""

        parts = []
        for i, chunk in enumerate(chunks, 1):
            parts.append(
                f"[Source {i}: {chunk['title']} ({chunk['source']})]\n{chunk['content']}"
            )
        return "\n\n".join(parts)


retriever = DocumentRetriever()
