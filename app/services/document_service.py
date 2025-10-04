from fastapi import UploadFile
import PyPDF2
import io
import logging
from typing import List, Dict, Any
import uuid
from datetime import datetime

from ..database.vector_db import VectorDB
from ..utils.text_processor import TextProcessor

logger = logging.getLogger(__name__)

class DocumentService:
    def __init__(self, vector_db: VectorDB):
        self.vector_db = vector_db
        self.text_processor = TextProcessor()
    
    async def process_document(self, file: UploadFile) -> Dict[str, Any]:
        """Process and store a document"""
        try:
            # Read file content
            content = await file.read()
            
            # Extract text based on file type
            if file.filename.lower().endswith('.pdf'):
                text = self._extract_pdf_text(content)
            else:
                text = content.decode('utf-8')
            
            # Generate document ID
            doc_id = str(uuid.uuid4())
            
            # Split text into chunks
            chunks = self.text_processor.split_text(text)
            
            # Prepare data for vector database
            chunk_ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
            metadatas = [{
                'doc_id': doc_id,
                'filename': file.filename,
                'chunk_index': i,
                'upload_date': datetime.now().isoformat(),
                'file_size': len(content)
            } for i in range(len(chunks))]
            
            # Store in vector database
            await self.vector_db.add_documents(
                texts=chunks,
                metadatas=metadatas,
                ids=chunk_ids
            )
            
            logger.info(f"Processed document {file.filename} into {len(chunks)} chunks")
            
            return {
                'id': doc_id,
                'filename': file.filename,
                'status': 'processed',
                'chunks_processed': len(chunks)
            }
            
        except Exception as e:
            logger.error(f"Document processing failed: {e}")
            raise
    
    def _extract_pdf_text(self, content: bytes) -> str:
        """Extract text from PDF content"""
        try:
            pdf_file = io.BytesIO(content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            
            return text
        except Exception as e:
            logger.error(f"PDF text extraction failed: {e}")
            raise
    
    async def list_documents(self) -> List[Dict[str, Any]]:
        """List all uploaded documents"""
        return await self.vector_db.get_all_documents()
    
    async def delete_document(self, doc_id: str) -> None:
        """Delete a document and all its chunks"""
        await self.vector_db.delete_documents(doc_id)