from pathlib import Path
from typing import List

from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings


class RAGService:
    """Loads textbook PDFs, creates embeddings, and retrieves relevant chunks."""

    def __init__(self) -> None:
        self.vector_store = None
        self.enabled = bool(settings.gemini_api_key)

        settings.textbooks_path.mkdir(parents=True, exist_ok=True)
        settings.vector_store_path.mkdir(parents=True, exist_ok=True)

        if self.enabled:
            self._load_or_create_vector_store()

    def _load_or_create_vector_store(self) -> None:
        """Load existing FAISS index, or build one from PDFs if needed."""
        index_file = settings.vector_store_path / "index.faiss"
        embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=settings.gemini_api_key,
        )

        if index_file.exists():
            self.vector_store = FAISS.load_local(
                str(settings.vector_store_path),
                embeddings,
                allow_dangerous_deserialization=True,
            )
            return

        documents = self._load_pdf_documents(settings.textbooks_path)
        if not documents:
            return

        splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=100)
        chunks = splitter.split_documents(documents)
        self.vector_store = FAISS.from_documents(chunks, embeddings)
        self.vector_store.save_local(str(settings.vector_store_path))

    def _load_pdf_documents(self, textbooks_path: Path):
        """Read every PDF from data/textbooks for indexing."""
        loader = PyPDFDirectoryLoader(str(textbooks_path))
        try:
            return loader.load()
        except Exception:
            return []

    def retrieve_context(self, query: str, top_k: int = 3) -> List[str]:
        """Return top-matching textbook chunks for a student query."""
        if not self.vector_store:
            return []

        docs = self.vector_store.similarity_search(query, k=top_k)
        return [doc.page_content for doc in docs]
