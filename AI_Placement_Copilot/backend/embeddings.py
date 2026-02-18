import os
from typing import List, Optional
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

class VectorStoreManager:
    def __init__(self, index_path="faiss_index"):
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.index_path = index_path
        self.vector_store = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )

    def create_vector_store(self, text_content: str, metadata: Optional[dict] = None):
        """Creates a new vector store from text content."""
        docs = self.text_splitter.create_documents([text_content], metadatas=[metadata] if metadata else None)
        self.vector_store = FAISS.from_documents(docs, self.embeddings)
        return self.vector_store

    def add_texts(self, texts: List[str], metadatas: Optional[List[dict]] = None):
        """Adds texts to the existing vector store."""
        if not self.vector_store:
            self.vector_store = FAISS.from_texts(texts, self.embeddings, metadatas=metadatas)
        else:
            self.vector_store.add_texts(texts, metadatas=metadatas)

    def search(self, query: str, k: int = 3):
        """Searches the vector store."""
        if not self.vector_store:
            return []
        return self.vector_store.similarity_search(query, k=k)

    def save(self, path: str = None):
        """Saves the index locally."""
        save_path = path or self.index_path
        if self.vector_store:
            self.vector_store.save_local(save_path)

    def load(self, path: str = None):
        """Loads the index from local storage."""
        load_path = path or self.index_path
        if os.path.exists(load_path):
            self.vector_store = FAISS.load_local(load_path, self.embeddings, allow_dangerous_deserialization=True)
            return True
        return False
