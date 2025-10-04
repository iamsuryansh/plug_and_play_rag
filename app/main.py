from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import logging
import asyncio
from contextlib import asynccontextmanager
from typing import List

from .config import settings
from .services import DocumentService, ChatService, DataSourceService
from .models import (
    ChatRequest, ChatResponse, DocumentResponse, 
    DataSourceRequest, DataSourceResponse, SyncRequest,
    DatabaseConfig, TableConfig, DataSourceInfo
)
from .services.folder_service import FolderService
from .database import VectorDB
from .utils import setup_logger

# Setup logging
setup_logger()
logger = logging.getLogger(__name__)

# Global services
document_service = None
chat_service = None
data_source_service = None
folder_service = None
vector_db = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global document_service, chat_service, data_source_service, folder_service, vector_db
    
    try:
        # Initialize services
        vector_db = VectorDB()
        document_service = DocumentService(vector_db)
        chat_service = ChatService(vector_db)
        data_source_service = DataSourceService(vector_db)
        folder_service = FolderService(vector_db)
        
        # Process folders on startup if enabled
        if settings.auto_process_folders:
            logger.info("Auto-processing configured folders on startup...")
            result = await folder_service.scan_and_process_folders()
            logger.info(f"Startup folder processing: {result['files_processed']} files processed")
        
        # Start folder monitoring if enabled
        if settings.folder_scan_interval > 0:
            asyncio.create_task(folder_service.start_folder_monitoring())
        
        logger.info("Application started successfully")
        yield
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        raise
    finally:
        if folder_service:
            folder_service.stop_folder_monitoring()
        logger.info("Application shutdown")

from .constants import API_TITLE, API_DESCRIPTION, API_VERSION

app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION,
    lifespan=lifespan,
    contact={
        "name": "RAG System Team",
        "email": "support@rag-system.com",
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "1.0.0"}

@app.post("/documents/upload", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a document"""
    try:
        if not file.filename.lower().endswith(('.pdf', '.txt', '.md')):
            raise HTTPException(status_code=400, detail="Unsupported file type")
        
        if file.size > settings.max_file_size:
            raise HTTPException(status_code=400, detail="File too large")
        
        result = await document_service.process_document(file)
        return DocumentResponse(**result)
    
    except Exception as e:
        logger.error(f"Document upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents")
async def list_documents():
    """List all uploaded documents"""
    try:
        documents = await document_service.list_documents()
        return {"documents": documents}
    except Exception as e:
        logger.error(f"Failed to list documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    """Delete a document"""
    try:
        await document_service.delete_document(doc_id)
        return {"message": "Document deleted successfully"}
    except Exception as e:
        logger.error(f"Failed to delete document: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat(request: ChatRequest):
    """Chat endpoint with optional streaming and data source filtering"""
    try:
        if request.stream:
            return StreamingResponse(
                chat_service.chat_stream(request.question, request.context, request.data_sources),
                media_type="text/plain"
            )
        else:
            response = await chat_service.chat(request.question, request.context, request.data_sources)
            return ChatResponse(answer=response)
    
    except Exception as e:
        logger.error(f"Chat failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Database Connection Endpoints

@app.post("/datasources/test-connection")
async def test_database_connection(database_config: DatabaseConfig):
    """Test database connection"""
    try:
        config_dict = database_config.dict()
        success = await data_source_service.test_connection(config_dict)
        return {"status": "success" if success else "failed", "connected": success}
    except Exception as e:
        logger.error(f"Connection test failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/datasources/schema/{table_name}")
async def get_table_schema(table_name: str, database_config: DatabaseConfig):
    """Get table/collection schema"""
    try:
        config_dict = database_config.dict()
        schema = await data_source_service.get_table_schema(config_dict, table_name)
        return {"table_name": table_name, "columns": schema}
    except Exception as e:
        logger.error(f"Failed to get schema: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/datasources", response_model=DataSourceResponse)
async def configure_data_source(request: DataSourceRequest):
    """Configure a new data source for RAG"""
    try:
        request_dict = request.dict()
        result = await data_source_service.configure_data_source(request_dict)
        return DataSourceResponse(**result)
    except Exception as e:
        logger.error(f"Data source configuration failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/datasources/{data_source_id}/sync")
async def sync_data_source(data_source_id: str, sync_request: SyncRequest):
    """Sync data from configured data source"""
    try:
        result = await data_source_service.sync_data_source(data_source_id, sync_request.full_sync)
        return result
    except Exception as e:
        logger.error(f"Data source sync failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/datasources")
async def list_data_sources():
    """List all configured data sources"""
    try:
        sources = await data_source_service.list_data_sources()
        return {"data_sources": sources}
    except Exception as e:
        logger.error(f"Failed to list data sources: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/datasources/{data_source_id}")
async def delete_data_source(data_source_id: str):
    """Delete a data source and all its data"""
    try:
        await data_source_service.delete_data_source(data_source_id)
        return {"message": "Data source deleted successfully"}
    except Exception as e:
        logger.error(f"Failed to delete data source: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Folder Processing Endpoints

@app.post("/folders/scan")
async def scan_folders():
    """Scan configured folders and process new documents"""
    try:
        result = await folder_service.scan_and_process_folders()
        return {
            "message": "Folder scan completed",
            "summary": {
                "folders_scanned": result['folders_scanned'],
                "files_found": result['files_found'],
                "files_processed": result['files_processed'],
                "files_skipped": result['files_skipped']
            },
            "processed_files": result['processed_files'],
            "errors": result['errors']
        }
    except Exception as e:
        logger.error(f"Folder scan failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/folders/scan/{folder_path:path}")
async def scan_specific_folder(folder_path: str):
    """Scan a specific folder and process documents"""
    try:
        result = await folder_service.scan_and_process_folders([folder_path])
        return {
            "message": f"Folder scan completed for {folder_path}",
            "summary": {
                "files_found": result['files_found'],
                "files_processed": result['files_processed'],
                "files_skipped": result['files_skipped']
            },
            "processed_files": result['processed_files'],
            "errors": result['errors']
        }
    except Exception as e:
        logger.error(f"Folder scan failed for {folder_path}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/folders/list")
async def list_configured_folders():
    """List configured document folders and their contents"""
    try:
        folder_info = []
        for folder_path in settings.document_folders:
            files = await folder_service.list_folder_files(folder_path)
            folder_info.append({
                "path": folder_path,
                "exists": len(files) >= 0,  # list_folder_files returns [] if folder doesn't exist
                "file_count": len(files),
                "files": files[:10]  # Show first 10 files
            })
        
        return {
            "configured_folders": folder_info,
            "auto_process_enabled": settings.auto_process_folders,
            "scan_interval": settings.folder_scan_interval
        }
    except Exception as e:
        logger.error(f"Failed to list folders: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/folders/list/{folder_path:path}")
async def list_folder_contents(folder_path: str):
    """List contents of a specific folder"""
    try:
        files = await folder_service.list_folder_files(folder_path)
        return {
            "folder_path": folder_path,
            "file_count": len(files),
            "files": files
        }
    except Exception as e:
        logger.error(f"Failed to list folder contents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Plug-and-Play RAG System - Database-Driven Context",
        "docs": "/docs",
        "health": "/health",
        "features": [
            "Connect to your PostgreSQL/MongoDB databases",
            "Configure tables/collections for RAG context",
            "Upload documents for additional context",
            "Ask questions with database-driven answers"
        ]
    }