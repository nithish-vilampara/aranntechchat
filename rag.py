"""Small in-memory BM25 knowledge base."""

import os
import threading
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter
from rank_bm25 import BM25Okapi


class KnowledgeBase:
    def __init__(self, knowledge_dir: str | None = None) -> None:
        self.knowledge_dir = Path(knowledge_dir or os.getenv("KNOWLEDGE_DIR", "knowledge/"))
        self._lock = threading.RLock()
        self._chunks: list[str] = []
        self._bm25: BM25Okapi | None = None
        self.reload()

    def reload(self) -> int:
        splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
        chunks: list[str] = []
        if self.knowledge_dir.exists():
            for path in sorted(self.knowledge_dir.rglob("*")):
                if path.is_file() and path.suffix.lower() in {".txt", ".md"}:
                    text = path.read_text(encoding="utf-8", errors="replace")
                    chunks.extend(splitter.split_text(text))
        tokenized = [chunk.lower().split() for chunk in chunks]
        with self._lock:
            self._chunks = chunks
            self._bm25 = BM25Okapi(tokenized) if tokenized else None
            return len(chunks)

    def search(self, query: str, k: int = 4) -> list[str]:
        if not query.strip() or k <= 0:
            return []
        with self._lock:
            if not self._bm25:
                return []
            scores = self._bm25.get_scores(query.lower().split())
            indexes = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
            return [self._chunks[i] for i in indexes if scores[i] > 0]
