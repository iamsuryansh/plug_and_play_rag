import logging
from typing import Optional, AsyncGenerator, List
import json

from ..database.vector_db import VectorDB
from ..services.llm_service import LLMService

logger = logging.getLogger(__name__)

class ChatService:
    def __init__(self, vector_db: VectorDB):
        self.vector_db = vector_db
        self.llm_service = LLMService()
    
    async def chat(self, question: str, context: Optional[str] = None, data_sources: Optional[List[str]] = None) -> str:
        """Generate a response to a question using RAG with optional data source filtering"""
        try:
            # Retrieve relevant documents
            if data_sources:
                search_results = await self.vector_db.search_by_data_sources(question, data_sources, n_results=5)
            else:
                search_results = await self.vector_db.search(question, n_results=5)
            
            # Build context from search results
            retrieved_context = self._build_context(search_results)
            
            # Combine with provided context if any
            full_context = context or ""
            if retrieved_context:
                full_context += f"\n\nRelevant information:\n{retrieved_context}"
            
            # Generate response
            response = await self.llm_service.generate_response(question, full_context)
            return response
            
        except Exception as e:
            logger.error(f"Chat failed: {e}")
            raise
    
    async def chat_stream(self, question: str, context: Optional[str] = None, data_sources: Optional[List[str]] = None) -> AsyncGenerator[str, None]:
        """Generate a streaming response to a question using RAG with optional data source filtering"""
        try:
            # Retrieve relevant documents
            if data_sources:
                search_results = await self.vector_db.search_by_data_sources(question, data_sources, n_results=5)
            else:
                search_results = await self.vector_db.search(question, n_results=5)
            
            # Build context from search results
            retrieved_context = self._build_context(search_results)
            
            # Combine with provided context if any
            full_context = context or ""
            if retrieved_context:
                full_context += f"\n\nRelevant information:\n{retrieved_context}"
            
            # Generate streaming response
            async for chunk in self.llm_service.generate_response_stream(question, full_context):
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"
            
            yield f"data: {json.dumps({'done': True})}\n\n"
            
        except Exception as e:
            logger.error(f"Streaming chat failed: {e}")
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    def _build_context(self, search_results) -> str:
        """Build context string from search results"""
        if not search_results['documents'] or not search_results['documents'][0]:
            return ""
        
        context_parts = []
        for i, doc in enumerate(search_results['documents'][0]):
            metadata = search_results['metadatas'][0][i] if search_results['metadatas'] else {}
            
            # Handle both document and database sources
            if 'data_source_name' in metadata:
                # Database source
                source_info = f"{metadata.get('data_source_name')} - {metadata.get('table_name')}"
                if 'record_id' in metadata:
                    source_info += f" (ID: {metadata['record_id']})"
            else:
                # Document source
                source_info = metadata.get('filename', 'Unknown Document')
            
            context_parts.append(f"Source ({source_info}): {doc}")
        
        return "\n\n".join(context_parts)