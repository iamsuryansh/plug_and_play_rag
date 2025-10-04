import logging
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime
import asyncio

from ..config import settings
from ..database.vector_db import VectorDB
from ..utils.text_processor import TextProcessor

logger = logging.getLogger(__name__)

class DatabaseConnector:
    """Base class for database connectors"""
    
    async def connect(self, connection_string: str) -> bool:
        """Test database connection"""
        raise NotImplementedError
    
    async def get_data(self, table_config: dict, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Fetch data from the database"""
        raise NotImplementedError
    
    async def get_schema(self, table_name: str) -> List[Dict[str, str]]:
        """Get table schema information"""
        raise NotImplementedError

class PostgreSQLConnector(DatabaseConnector):
    def __init__(self):
        self.connection = None
    
    async def connect(self, connection_string: str) -> bool:
        """Connect to PostgreSQL database"""
        try:
            import asyncpg
            self.connection = await asyncpg.connect(connection_string)
            logger.info("PostgreSQL connection established")
            return True
        except Exception as e:
            logger.error(f"PostgreSQL connection failed: {e}")
            return False
    
    async def get_data(self, table_config: dict, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Fetch data from PostgreSQL table"""
        if not self.connection:
            raise Exception("Database not connected")
        
        table_name = table_config['table_name']
        text_columns = table_config['text_columns']
        metadata_columns = table_config.get('metadata_columns', [])
        id_column = table_config.get('id_column', 'id')
        filter_conditions = table_config.get('filter_conditions', {})
        
        # Build SELECT clause
        all_columns = [id_column] + text_columns + metadata_columns
        select_clause = ', '.join(f'"{col}"' for col in all_columns)
        
        # Build WHERE clause
        where_clause = ""
        if filter_conditions:
            conditions = []
            for col, value in filter_conditions.items():
                if isinstance(value, str):
                    conditions.append(f'"{col}" = \'{value}\'')
                else:
                    conditions.append(f'"{col}" = {value}')
            where_clause = " WHERE " + " AND ".join(conditions)
        
        # Build LIMIT clause
        limit_clause = f" LIMIT {limit}" if limit else ""
        
        query = f'SELECT {select_clause} FROM "{table_name}"{where_clause}{limit_clause}'
        
        try:
            rows = await self.connection.fetch(query)
            return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Failed to fetch data: {e}")
            raise
    
    async def get_schema(self, table_name: str) -> List[Dict[str, str]]:
        """Get PostgreSQL table schema"""
        if not self.connection:
            raise Exception("Database not connected")
        
        query = """
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_name = $1
        ORDER BY ordinal_position
        """
        
        try:
            rows = await self.connection.fetch(query, table_name)
            return [{"column_name": row['column_name'], "data_type": row['data_type']} for row in rows]
        except Exception as e:
            logger.error(f"Failed to get schema: {e}")
            raise
    
    async def close(self):
        """Close database connection"""
        if self.connection:
            await self.connection.close()

class MongoDBConnector(DatabaseConnector):
    def __init__(self):
        self.client = None
        self.database = None
    
    async def connect(self, connection_string: str) -> bool:
        """Connect to MongoDB database"""
        try:
            from motor.motor_asyncio import AsyncIOMotorClient
            self.client = AsyncIOMotorClient(connection_string)
            # Extract database name from connection string
            db_name = connection_string.split('/')[-1].split('?')[0]
            self.database = self.client[db_name]
            
            # Test connection
            await self.client.admin.command('ping')
            logger.info("MongoDB connection established")
            return True
        except Exception as e:
            logger.error(f"MongoDB connection failed: {e}")
            return False
    
    async def get_data(self, table_config: dict, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Fetch data from MongoDB collection"""
        if not self.database:
            raise Exception("Database not connected")
        
        collection_name = table_config['table_name']
        text_columns = table_config['text_columns']
        metadata_columns = table_config.get('metadata_columns', [])
        id_column = table_config.get('id_column', '_id')
        filter_conditions = table_config.get('filter_conditions', {})
        
        collection = self.database[collection_name]
        
        # Build projection
        projection = {col: 1 for col in [id_column] + text_columns + metadata_columns}
        
        try:
            cursor = collection.find(filter_conditions, projection)
            if limit:
                cursor = cursor.limit(limit)
            
            documents = await cursor.to_list(length=limit)
            return documents
        except Exception as e:
            logger.error(f"Failed to fetch data: {e}")
            raise
    
    async def get_schema(self, collection_name: str) -> List[Dict[str, str]]:
        """Get MongoDB collection field information"""
        if not self.database:
            raise Exception("Database not connected")
        
        try:
            collection = self.database[collection_name]
            # Sample a few documents to infer schema
            sample_docs = await collection.find().limit(100).to_list(length=100)
            
            fields = set()
            for doc in sample_docs:
                fields.update(doc.keys())
            
            return [{"column_name": field, "data_type": "mixed"} for field in fields]
        except Exception as e:
            logger.error(f"Failed to get schema: {e}")
            raise
    
    async def close(self):
        """Close database connection"""
        if self.client:
            self.client.close()

class DataSourceService:
    def __init__(self, vector_db: VectorDB):
        self.vector_db = vector_db
        self.text_processor = TextProcessor()
        self.connectors = {}  # Store active connections
        self.data_sources = {}  # Store data source configurations
    
    def _get_connector(self, db_type: str) -> DatabaseConnector:
        """Get appropriate database connector"""
        if db_type.lower() == 'postgresql':
            return PostgreSQLConnector()
        elif db_type.lower() == 'mongodb':
            return MongoDBConnector()
        else:
            raise ValueError(f"Unsupported database type: {db_type}")
    
    async def test_connection(self, database_config: Dict[str, Any]) -> bool:
        """Test database connection"""
        try:
            connector = self._get_connector(database_config['db_type'])
            success = await connector.connect(database_config['connection_string'])
            await connector.close()
            return success
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    async def get_table_schema(self, database_config: Dict[str, Any], table_name: str) -> List[Dict[str, str]]:
        """Get table/collection schema"""
        try:
            connector = self._get_connector(database_config['db_type'])
            await connector.connect(database_config['connection_string'])
            schema = await connector.get_schema(table_name)
            await connector.close()
            return schema
        except Exception as e:
            logger.error(f"Failed to get schema: {e}")
            raise
    
    async def configure_data_source(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Configure a new data source"""
        try:
            # Test connection first
            db_config = request['database_config']
            if not await self.test_connection(db_config):
                raise Exception("Database connection test failed")
            
            # Generate data source ID
            data_source_id = str(uuid.uuid4())
            
            # Store configuration
            self.data_sources[data_source_id] = {
                'id': data_source_id,
                'name': request['name'],
                'database_config': db_config,
                'table_config': request['table_config'],
                'created_at': datetime.now().isoformat(),
                'last_sync': None,
                'record_count': 0,
                'chunk_count': 0
            }
            
            logger.info(f"Data source configured: {request['name']}")
            
            return {
                'id': data_source_id,
                'name': request['name'],
                'status': 'configured',
                'records_processed': 0,
                'chunks_generated': 0
            }
            
        except Exception as e:
            logger.error(f"Failed to configure data source: {e}")
            raise
    
    async def sync_data_source(self, data_source_id: str, full_sync: bool = False) -> Dict[str, Any]:
        """Sync data from configured data source"""
        try:
            if data_source_id not in self.data_sources:
                raise Exception(f"Data source {data_source_id} not found")
            
            config = self.data_sources[data_source_id]
            db_config = config['database_config']
            table_config = config['table_config']
            
            # Connect to database
            connector = self._get_connector(db_config['db_type'])
            await connector.connect(db_config['connection_string'])
            
            # Fetch data
            if full_sync:
                # Clear existing data for this source
                await self.vector_db.delete_data_source(data_source_id)
            
            data = await connector.get_data(table_config, limit=1000)  # Batch process
            await connector.close()
            
            # Process data into chunks
            chunks_processed = 0
            for record in data:
                # Combine text columns
                text_content = self._combine_text_columns(record, table_config['text_columns'])
                
                # Create metadata
                metadata = {
                    'data_source_id': data_source_id,
                    'data_source_name': config['name'],
                    'table_name': table_config['table_name'],
                    'record_id': str(record.get(table_config.get('id_column', 'id'))),
                    'db_type': db_config['db_type']
                }
                
                # Add metadata columns
                for col in table_config.get('metadata_columns', []):
                    if col in record:
                        metadata[col] = str(record[col])
                
                # Split into chunks
                chunks = self.text_processor.split_text(text_content)
                
                # Store chunks
                chunk_ids = [f"{data_source_id}_{record.get(table_config.get('id_column', 'id'))}_{i}" for i in range(len(chunks))]
                chunk_metadatas = [dict(metadata, chunk_index=i) for i in range(len(chunks))]
                
                await self.vector_db.add_documents(
                    texts=chunks,
                    metadatas=chunk_metadatas,
                    ids=chunk_ids
                )
                
                chunks_processed += len(chunks)
            
            # Update data source info
            config['last_sync'] = datetime.now().isoformat()
            config['record_count'] = len(data)
            config['chunk_count'] = chunks_processed
            
            logger.info(f"Synced {len(data)} records, {chunks_processed} chunks for {config['name']}")
            
            return {
                'data_source_id': data_source_id,
                'status': 'synced',
                'records_processed': len(data),
                'chunks_generated': chunks_processed
            }
            
        except Exception as e:
            logger.error(f"Data source sync failed: {e}")
            raise
    
    def _combine_text_columns(self, record: Dict[str, Any], text_columns: List[str]) -> str:
        """Combine multiple text columns into single text"""
        text_parts = []
        for col in text_columns:
            if col in record and record[col]:
                text_parts.append(f"{col}: {str(record[col])}")
        
        return "\n\n".join(text_parts)
    
    async def list_data_sources(self) -> List[Dict[str, Any]]:
        """List all configured data sources"""
        return list(self.data_sources.values())
    
    async def delete_data_source(self, data_source_id: str) -> None:
        """Delete a data source and its data"""
        if data_source_id not in self.data_sources:
            raise Exception(f"Data source {data_source_id} not found")
        
        # Delete from vector database
        await self.vector_db.delete_data_source(data_source_id)
        
        # Remove from configuration
        del self.data_sources[data_source_id]
        
        logger.info(f"Deleted data source: {data_source_id}")