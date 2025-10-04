from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class DatabaseConfig(BaseModel):
    """Database connection configuration"""
    db_type: str  # postgresql, mongodb, mysql
    connection_string: str
    database_name: str

class TableConfig(BaseModel):
    """Table/Collection configuration for RAG"""
    table_name: str
    text_columns: List[str]  # Columns to use for text content
    metadata_columns: Optional[List[str]] = []  # Additional columns for metadata
    id_column: Optional[str] = "id"  # Primary key column
    filter_conditions: Optional[Dict[str, Any]] = {}  # WHERE conditions

class DataSourceRequest(BaseModel):
    """Request to configure a data source"""
    name: str
    database_config: DatabaseConfig
    table_config: TableConfig
    
class DataSourceResponse(BaseModel):
    """Response after configuring data source"""
    id: str
    name: str
    status: str
    records_processed: int
    chunks_generated: int

class SyncRequest(BaseModel):
    """Request to sync data from configured source"""
    data_source_id: str
    full_sync: bool = False  # True for full sync, False for incremental

class DataSourceInfo(BaseModel):
    """Information about configured data sources"""
    id: str
    name: str
    db_type: str
    table_name: str
    last_sync: Optional[str] = None
    record_count: int = 0
    chunk_count: int = 0

class ChatRequest(BaseModel):
    question: str
    context: Optional[str] = None
    stream: bool = False
    data_sources: Optional[List[str]] = None  # Filter by specific data sources

class ChatResponse(BaseModel):
    answer: str
    sources: Optional[List[Dict[str, Any]]] = None  # Include table/record info

class DocumentResponse(BaseModel):
    id: str
    filename: str
    status: str
    chunks_processed: int
    
class DocumentInfo(BaseModel):
    id: str
    filename: str
    upload_date: str
    size: int
    chunks: int