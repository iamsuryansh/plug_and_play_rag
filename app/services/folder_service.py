import os
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import asyncio
from datetime import datetime

from ..database.vector_db import VectorDB
from ..utils.text_processor import TextProcessor
from ..config import settings

logger = logging.getLogger(__name__)

class FolderService:
    def __init__(self, vector_db: VectorDB):
        self.vector_db = vector_db
        self.text_processor = TextProcessor()
        self.processed_files = set()  # Track already processed files
        self.running = False
        
    async def scan_and_process_folders(self, folders: Optional[List[str]] = None) -> Dict[str, Any]:
        """Scan configured folders and process new documents"""
        if folders is None:
            folders = settings.document_folders_list
            
        results = {
            'folders_scanned': 0,
            'files_found': 0,
            'files_processed': 0,
            'files_skipped': 0,
            'errors': [],
            'processed_files': []
        }
        
        for folder_path in folders:
            try:
                folder_result = await self._process_folder(folder_path)
                results['folders_scanned'] += 1
                results['files_found'] += folder_result['files_found']
                results['files_processed'] += folder_result['files_processed'] 
                results['files_skipped'] += folder_result['files_skipped']
                results['processed_files'].extend(folder_result['processed_files'])
                results['errors'].extend(folder_result['errors'])
                
            except Exception as e:
                error_msg = f"Error processing folder {folder_path}: {str(e)}"
                logger.error(error_msg)
                results['errors'].append(error_msg)
        
        logger.info(f"Folder scan complete: {results['files_processed']} files processed from {results['folders_scanned']} folders")
        return results
    
    async def _process_folder(self, folder_path: str) -> Dict[str, Any]:
        """Process all supported files in a single folder"""
        folder = Path(folder_path)
        
        if not folder.exists():
            logger.warning(f"Folder does not exist: {folder_path}")
            return {
                'files_found': 0,
                'files_processed': 0,
                'files_skipped': 0,
                'processed_files': [],
                'errors': [f"Folder not found: {folder_path}"]
            }
        
        if not folder.is_dir():
            logger.warning(f"Path is not a directory: {folder_path}")
            return {
                'files_found': 0,
                'files_processed': 0, 
                'files_skipped': 0,
                'processed_files': [],
                'errors': [f"Not a directory: {folder_path}"]
            }
        
        results = {
            'files_found': 0,
            'files_processed': 0,
            'files_skipped': 0,
            'processed_files': [],
            'errors': []
        }
        
        # Get all supported files in folder (including subdirectories)
        supported_extensions = tuple(f'.{ext}' for ext in settings.allowed_extensions_list)
        
        for file_path in folder.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower().lstrip('.') in settings.allowed_extensions_list:
                results['files_found'] += 1
                
                # Check if already processed (by file path and modification time)
                file_key = self._get_file_key(file_path)
                if file_key in self.processed_files:
                    results['files_skipped'] += 1
                    continue
                
                # Check file size
                if file_path.stat().st_size > settings.max_file_size:
                    error_msg = f"File too large: {file_path} ({file_path.stat().st_size} bytes)"
                    results['errors'].append(error_msg)
                    logger.warning(error_msg)
                    continue
                
                # Process the file
                try:
                    await self._process_single_file(file_path)
                    results['files_processed'] += 1
                    results['processed_files'].append(str(file_path))
                    self.processed_files.add(file_key)
                    
                except Exception as e:
                    error_msg = f"Error processing {file_path}: {str(e)}"
                    results['errors'].append(error_msg)
                    logger.error(error_msg)
        
        return results
    
    def _get_file_key(self, file_path: Path) -> str:
        """Generate unique key for file based on path and modification time"""
        stat = file_path.stat()
        return f"{file_path}:{stat.st_mtime}:{stat.st_size}"
    
    async def _process_single_file(self, file_path: Path) -> None:
        """Process a single file and add to vector database"""
        try:
            # Read file content
            if file_path.suffix.lower() == '.pdf':
                text = await self._extract_pdf_text_from_file(file_path)
            else:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    text = f.read()
            
            if not text.strip():
                logger.warning(f"No text content extracted from {file_path}")
                return
            
            # Generate document ID based on file path
            import uuid
            doc_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, str(file_path)))
            
            # Split text into chunks
            chunks = self.text_processor.split_text(text)
            
            if not chunks:
                logger.warning(f"No chunks generated from {file_path}")
                return
            
            # Prepare data for vector database
            chunk_ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
            metadatas = [{
                'doc_id': doc_id,
                'filename': file_path.name,
                'file_path': str(file_path),
                'chunk_index': i,
                'upload_date': datetime.now().isoformat(),
                'file_size': file_path.stat().st_size,
                'source_type': 'folder_scan'
            } for i in range(len(chunks))]
            
            # Store in vector database
            await self.vector_db.add_documents(
                texts=chunks,
                metadatas=metadatas,
                ids=chunk_ids
            )
            
            logger.info(f"Processed file: {file_path.name} ({len(chunks)} chunks)")
            
        except Exception as e:
            logger.error(f"Failed to process file {file_path}: {e}")
            raise
    
    async def _extract_pdf_text_from_file(self, file_path: Path) -> str:
        """Extract text from PDF file"""
        try:
            import PyPDF2
            
            with open(file_path, 'rb') as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                return text
        except Exception as e:
            logger.error(f"PDF text extraction failed for {file_path}: {e}")
            raise
    
    async def start_folder_monitoring(self) -> None:
        """Start periodic folder monitoring if enabled"""
        if not settings.folder_scan_interval or settings.folder_scan_interval <= 0:
            logger.info("Folder monitoring disabled (scan_interval <= 0)")
            return
        
        if self.running:
            logger.warning("Folder monitoring already running")
            return
            
        self.running = True
        logger.info(f"Starting folder monitoring (scan every {settings.folder_scan_interval} seconds)")
        
        while self.running:
            try:
                await self.scan_and_process_folders()
                await asyncio.sleep(settings.folder_scan_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in folder monitoring: {e}")
                await asyncio.sleep(60)  # Wait 1 minute before retrying
    
    def stop_folder_monitoring(self) -> None:
        """Stop folder monitoring"""
        self.running = False
        logger.info("Folder monitoring stopped")
    
    async def list_folder_files(self, folder_path: str) -> List[Dict[str, Any]]:
        """List all supported files in a folder"""
        folder = Path(folder_path)
        
        if not folder.exists() or not folder.is_dir():
            return []
        
        files = []
        supported_extensions = tuple(f'.{ext}' for ext in settings.allowed_extensions)
        
        for file_path in folder.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower().lstrip('.') in settings.allowed_extensions:
                stat = file_path.stat()
                file_key = self._get_file_key(file_path)
                
                files.append({
                    'path': str(file_path),
                    'name': file_path.name,
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    'extension': file_path.suffix.lower(),
                    'processed': file_key in self.processed_files
                })
        
        return sorted(files, key=lambda x: x['modified'], reverse=True)