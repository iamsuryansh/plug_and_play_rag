import chromadb
from chromadb.config import Settings
import logging
from typing import List, Dict, Any
import os

from ..config import settings

logger = logging.getLogger(__name__)

class VectorDB:
    def __init__(self):
        """Initialize ChromaDB client"""
        self.client = None
        self.collection = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize ChromaDB client and collection"""
        try:
            # Ensure data directory exists
            os.makedirs(settings.chroma_persist_dir, exist_ok=True)
            
            # Initialize ChromaDB client
            self.client = chromadb.PersistentClient(
                path=settings.chroma_persist_dir,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name="rag_documents",
                metadata={"hnsw:space": "cosine"}
            )
            
            logger.info("ChromaDB initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise
    
    async def add_documents(self, texts: List[str], metadatas: List[Dict], ids: List[str]) -> None:
        """Add documents to the vector database"""
        try:
            self.collection.add(
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            logger.info(f"Added {len(texts)} documents to vector database")
        except Exception as e:
            logger.error(f"Failed to add documents: {e}")
            raise
    
    async def search(self, query: str, n_results: int = 5) -> Dict[str, Any]:
        """Search for similar documents"""
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            return results
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise
    
    async def delete_documents(self, doc_id: str) -> None:
        """Delete documents by document ID"""
        try:
            # Get all documents with this doc_id
            results = self.collection.get(
                where={"doc_id": doc_id}
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(f"Deleted {len(results['ids'])} chunks for document {doc_id}")
        except Exception as e:
            logger.error(f"Failed to delete documents: {e}")
            raise
    
    async def delete_data_source(self, data_source_id: str) -> None:
        """Delete all documents from a data source"""
        try:
            # Get all documents with this data_source_id
            results = self.collection.get(
                where={"data_source_id": data_source_id}
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(f"Deleted {len(results['ids'])} chunks for data source {data_source_id}")
        except Exception as e:
            logger.error(f"Failed to delete data source: {e}")
            raise
    
    async def search_by_data_sources(self, query: str, data_source_ids: List[str] = None, n_results: int = 5) -> Dict[str, Any]:
        """Search for similar documents filtered by data sources"""
        try:
            where_filter = None
            if data_source_ids:
                where_filter = {"data_source_id": {"$in": data_source_ids}}
            
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where_filter
            )
            return results
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise
    
    async def get_all_documents(self) -> List[Dict[str, Any]]:
        """Get all document metadata"""
        try:
            results = self.collection.get()
            
            # Group by document ID
            docs = {}
            for i, metadata in enumerate(results['metadatas']):
                doc_id = metadata.get('doc_id')
                if doc_id not in docs:
                    docs[doc_id] = {
                        'id': doc_id,
                        'filename': metadata.get('filename', 'Unknown'),
                        'upload_date': metadata.get('upload_date', ''),
                        'size': metadata.get('file_size', 0),
                        'chunks': 0
                    }
                docs[doc_id]['chunks'] += 1
            
            return list(docs.values())
        except Exception as e:
            logger.error(f"Failed to get documents: {e}")
            raise