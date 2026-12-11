import os
from torch import chunk
from langchain_chroma import Chroma
from langhain_community.embeddings import huggingface_embeddings
from langchain_text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

CHROMA_DIR = "vector_db"
COLLECTION_NAME = "meeting_transcripts"
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

def get_embeddings():
        return huggingface_embeddings(model_name=EMBEDDING_MODEL_NAME
        model kwargs = {"device": 'cpu'}
        )

def build_vector_store():
    """Build a vector store for meeting transcripts."""

    # Initialize the embeddings model
    embeddings = get_embeddings()

    # Initialize the Chroma vector store
    vector_store = Chroma(
        persist_directory=CHROMA_DIR,
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings
    )

def build_vector_store(transcript : str) -> Chroma:
      print("Building vector store for transcript...")

      splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
      )
      chunks = splitter.split_text(transcript)

      docs = [Document(page_content=chunk, metadata= {'chunk_index': i})
               for i, chunk in enumerate(chunks)]

      embeedings = get_embeddings()
      vector_store = Chroma.from_documents(
            documents=docs,
            embedding=embeedings,
            persist_directory=CHROMA_DIR,
            collection_name=COLLECTION_NAME,
            persist_directory=CHROMA_DIR
      )
      return vector_store

def get_retriever(vector_store: Chroma, k: int = 4):
    """Get a retriever from the vector store."""
    return vector_store.as_retriever(search_type = 'similarity',search_kwargs={"k": k})
   