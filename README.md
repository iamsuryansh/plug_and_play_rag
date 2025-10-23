# Congilink - Plug-and-Play RAG System

A simple, production-ready RAG (Retrieval-Augmented Generation) platform that allows developers to rapidly build and deploy custom Q&A systems using their own data sources.

## What This System Does

🤖 **Smart Q&A System**: Upload documents or connect databases and ask questions in natural language  
🔍 **Intelligent Search**: Uses vector embeddings to find relevant context from your data  
💬 **AI-Powered Responses**: Generates accurate answers using your data as context  
🚀 **Multiple Deployment Options**: Run locally, with Docker, or deploy to cloud  

### Key Features

- 📄 **Document Processing** - Upload PDFs, TXT, MD files for instant Q&A
- 🗄️ **Database Integration** - Connect PostgreSQL/MongoDB as knowledge sources
- 🤖 **Multiple LLM Support** - Works with Gemini, OpenAI, and more
- 🔄 **Real-time Streaming** - Get responses as they're generated
- 🐳 **Docker Ready** - One-command deployment with containers
- 🔍 **Vector Search** - ChromaDB for lightning-fast semantic search

---

# 📋 Complete Setup Guide

Choose your setup path based on your needs:

## 🎯 Path 1: Quick Start with Documents (Easiest - 5 minutes)
**Best for**: Testing, document-based Q&A, getting started quickly

## 🗄️ Path 2: Database Integration (Advanced - 15 minutes)  
**Best for**: Using existing databases as knowledge sources

## 🐳 Path 3: Docker Deployment (Production - 10 minutes)
**Best for**: Production deployment, consistent environments

## ☁️ Path 4: Cloud Deployment (Enterprise - 20 minutes)
**Best for**: Scalable production systems

---

# 🎯 PATH 1: Quick Start with Documents

Perfect for testing and document-based Q&A systems.

## Step 1: Prerequisites Check

### Required Software
```bash
# Check Python version (3.11+ required)
python3 --version

# Check pip
pip3 --version

# Check git
git --version
```

**If missing any prerequisites:**
- **Python 3.11+**: [Download here](https://www.python.org/downloads/)
- **Git**: [Download here](https://git-scm.com/downloads)

## Step 2: Download and Setup

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/plug-and-play-rag.git
cd plug-and-play-rag

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

## Step 3: Configure Environment

```bash
# 1. Copy environment template
cp .env.example .env

# 2. Edit the .env file
nano .env  # Or use your preferred editor
```

**📝 Edit `.env` file - Add at least ONE API key:**

```env
# Option A: Use Google Gemini (Free tier available)
GEMINI_API_KEY=your_gemini_api_key_here

# Option B: Use OpenAI (Paid service)
OPENAI_API_KEY=your_openai_api_key_here

# Optional: Folder monitoring (set to false for manual control)
AUTO_PROCESS_FOLDERS=false
```

### 🔑 Getting API Keys

**For Google Gemini (Recommended - Has Free Tier):**
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key and paste into `.env` file

**For OpenAI:**
1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign in and add payment method
3. Create new secret key
4. Copy key and paste into `.env` file

## Step 4: Start the System

```bash
# Option A: Use the provided start script (Recommended)
./start.sh

# Option B: Start manually
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**You should see:**
```
🚀 Starting Plug-and-Play RAG System
==================================
📖 API documentation will be available at: http://localhost:8000/docs
🧪 Run './test.sh' in another terminal to test the system

INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

## Step 5: Add Your Documents

**📁 Method 1: Using the documents folder (Automatic)**
```bash
# 1. Open a new terminal (keep server running in the other)
cd plug-and-play-rag

# 2. Add your documents
cp /path/to/your/document.pdf documents/
cp /path/to/your/file.txt documents/

# 3. The system will automatically process them (if AUTO_PROCESS_FOLDERS=true)
# Or manually trigger processing:
curl -X POST "http://localhost:8000/folders/scan"
```

**📤 Method 2: Upload via API**
```bash
# Upload a single document
curl -X POST "http://localhost:8000/documents/upload" \
     -F "file=@/path/to/your/document.pdf"

# Check uploaded documents
curl http://localhost:8000/documents
```

**🌐 Method 3: Using the Web Interface**
1. Open browser: http://localhost:8000/docs
2. Find "POST /documents/upload" endpoint
3. Click "Try it out"
4. Choose file and click "Execute"

## Step 6: Test Your System

```bash
# Run the automated test
./test.sh
```

**Expected output:**
```
🧪 Testing RAG System
===================
1. Health Check...
✅ API is running
2. Current documents:
   - your_document.pdf (3 chunks)
3. Uploading test document...
✅ Document uploaded successfully
4. Testing chat...
✅ Chat is working
   Response: Based on the uploaded documents, I can tell you that...
```

## Step 7: Ask Questions

**💻 Via Command Line:**
```bash
# Ask about your documents
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "What is this document about?"}'

# Ask specific questions
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "Summarize the key points from the uploaded files"}'
```

**🌐 Via Web Interface:**
1. Go to: http://localhost:8000/docs
2. Find "POST /chat" endpoint
3. Click "Try it out"
4. Enter your question in the request body:
   ```json
   {
     "question": "What does this document say about...?"
   }
   ```
5. Click "Execute"

## 🎉 Congratulations!

You now have a working RAG system! Your documents are processed and ready for questions.

### Next Steps:
- Add more documents to the `documents/` folder
- Try the web interface at http://localhost:8000/docs  
- Explore database integration (Path 2) for larger data sources

---

# 🗄️ PATH 2: Database Integration

Connect your existing databases to use as knowledge sources for RAG.

## Supported Databases
- ✅ **PostgreSQL** - Production-ready relational database
- ✅ **MongoDB** - NoSQL document database  
- ⏳ **MySQL** - Coming soon
- ⏳ **SQLite** - Coming soon

## Step 1: Complete Path 1 First

Make sure you have the basic system running from Path 1 before adding database integration.

## Step 2: Prepare Your Database

### For PostgreSQL

**📊 Example Database Setup:**
```sql
-- 1. Create a test database (if needed)
CREATE DATABASE knowledge_base;

-- 2. Create a sample table with content
CREATE TABLE articles (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255),
    content TEXT,
    author VARCHAR(100),
    created_date DATE,
    category VARCHAR(50)
);

-- 3. Insert sample data
INSERT INTO articles (title, content, author, created_date, category) VALUES
('AI in Healthcare', 'Artificial intelligence is revolutionizing healthcare by providing faster diagnoses, personalized treatments, and predictive analytics...', 'Dr. Smith', '2024-01-15', 'technology'),
('Climate Change Solutions', 'Renewable energy sources like solar and wind are becoming increasingly cost-effective solutions to combat climate change...', 'Jane Doe', '2024-02-20', 'environment');

-- 4. Create a user for the RAG system (recommended)
CREATE USER rag_user WITH PASSWORD 'secure_password';
GRANT SELECT ON articles TO rag_user;
```

### For MongoDB

**📄 Example Collection Setup:**
```javascript
// 1. Connect to MongoDB
use knowledge_base

// 2. Create sample collection with documents
db.articles.insertMany([
  {
    title: "Machine Learning Basics",
    content: "Machine learning is a subset of artificial intelligence that enables computers to learn and improve from experience without being explicitly programmed...",
    author: "Alex Johnson",
    created_date: new Date("2024-01-10"),
    tags: ["AI", "ML", "technology"]
  },
  {
    title: "Sustainable Development",
    content: "Sustainable development meets the needs of the present without compromising the ability of future generations to meet their own needs...",
    author: "Maria Garcia",
    created_date: new Date("2024-02-05"),
    tags: ["sustainability", "environment", "development"]
  }
])

// 3. Create an index for better performance
db.articles.createIndex({ "title": "text", "content": "text" })
```

## Step 3: Update Environment Configuration

**📝 Edit your `.env` file:**
```env
# Add database connection details
# PostgreSQL Example:
USER_DATABASE_TYPE=postgresql
USER_DATABASE_URL=postgresql://rag_user:secure_password@localhost:5432/knowledge_base

# MongoDB Example (comment out PostgreSQL if using MongoDB):
# USER_DATABASE_TYPE=mongodb  
# USER_MONGODB_URL=mongodb://localhost:27017/knowledge_base

# Keep your existing API keys
GEMINI_API_KEY=your_gemini_api_key_here
```

## Step 4: Test Database Connection

```bash
# Test PostgreSQL connection
curl -X POST "http://localhost:8000/datasources/test-connection" \
     -H "Content-Type: application/json" \
     -d '{
       "db_type": "postgresql",
       "connection_string": "postgresql://rag_user:secure_password@localhost:5432/knowledge_base",
       "database_name": "knowledge_base"
     }'

# Expected response:
# {"status": "success", "message": "Connection successful"}
```

## Step 5: Configure Data Source for RAG

### For PostgreSQL Table

```bash
# Get table schema first (optional, to see column names)
curl -X POST "http://localhost:8000/datasources/schema/articles" \
     -H "Content-Type: application/json" \
     -d '{
       "db_type": "postgresql",
       "connection_string": "postgresql://rag_user:secure_password@localhost:5432/knowledge_base",
       "database_name": "knowledge_base"
     }'

# Configure the data source
curl -X POST "http://localhost:8000/datasources" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Knowledge Base Articles",
       "database_config": {
         "db_type": "postgresql",
         "connection_string": "postgresql://rag_user:secure_password@localhost:5432/knowledge_base",
         "database_name": "knowledge_base"
       },
       "table_config": {
         "table_name": "articles",
         "text_columns": ["title", "content"],
         "metadata_columns": ["author", "created_date", "category"],
         "id_column": "id"
       }
     }'
```

### For MongoDB Collection

```bash
# Configure MongoDB data source
curl -X POST "http://localhost:8000/datasources" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Knowledge Base Collection",
       "database_config": {
         "db_type": "mongodb",
         "connection_string": "mongodb://localhost:27017/knowledge_base",
         "database_name": "knowledge_base"
       },
       "table_config": {
         "table_name": "articles",
         "text_columns": ["title", "content"],
         "metadata_columns": ["author", "created_date", "tags"],
         "id_column": "_id"
       }
     }'
```

**📝 Save the response - you'll need the `id`:**
```json
{
  "id": "your-datasource-id-here",
  "name": "Knowledge Base Articles", 
  "status": "configured",
  "records_processed": 0,
  "chunks_generated": 0
}
```

## Step 6: Sync Your Database Data

```bash
# Sync data from your database (replace with your actual datasource ID)
curl -X POST "http://localhost:8000/datasources/your-datasource-id-here/sync" \
     -H "Content-Type: application/json" \
     -d '{
       "data_source_id": "your-datasource-id-here",
       "full_sync": true
     }'

# Expected response:
# {"status": "success", "records_synced": 2, "chunks_created": 4}
```

## Step 7: Verify Data Integration

```bash
# Check configured data sources
curl http://localhost:8000/datasources

# List all processed data (documents + database records)
curl http://localhost:8000/documents
```

## Step 8: Ask Database-Specific Questions

```bash
# Ask questions about your database content
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{
       "question": "What articles do you have about AI?",
       "data_sources": ["your-datasource-id-here"]
     }'

# Ask for summaries
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{
       "question": "Summarize all the articles by Dr. Smith",
       "data_sources": ["your-datasource-id-here"]
     }'

# Ask without specifying data source (searches everything)
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{
       "question": "What do you know about climate change?"
     }'
```

## Advanced Database Configuration

### Multiple Tables/Collections

```bash
# Add multiple data sources
curl -X POST "http://localhost:8000/datasources" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Product Catalog",
       "database_config": {
         "db_type": "postgresql",
         "connection_string": "postgresql://rag_user:secure_password@localhost:5432/ecommerce",
         "database_name": "ecommerce"
       },
       "table_config": {
         "table_name": "products",
         "text_columns": ["name", "description", "specifications"],
         "metadata_columns": ["price", "category", "brand"],
         "id_column": "product_id",
         "filter_conditions": {"active": true, "in_stock": true}
       }
     }'
```

### Filtering Data

```json
{
  "table_config": {
    "table_name": "articles",
    "text_columns": ["title", "content"],
    "metadata_columns": ["author", "created_date"],
    "filter_conditions": {
      "category": "technology",
      "created_date": "2024-01-01"
    }
  }
}
```

---

# 🐳 PATH 3: Docker Deployment

Perfect for production environments and ensuring consistent deployments.

## Step 1: Prerequisites

### Required Software
```bash
# Check Docker
docker --version

# Check Docker Compose  
docker-compose --version
```

**If missing Docker:**
- **Docker Desktop**: [Download here](https://www.docker.com/products/docker-desktop/)
- **Docker Engine (Linux)**: [Install guide](https://docs.docker.com/engine/install/)

## Step 2: Get the Code

```bash
# Clone repository
git clone https://github.com/yourusername/plug-and-play-rag.git
cd plug-and-play-rag
```

## Step 3: Configure Environment

```bash
# 1. Create environment file
cp .env.example .env

# 2. Edit with your API keys
nano .env
```

**📝 Required `.env` configuration:**
```env
# At least one LLM API key is required
GEMINI_API_KEY=your_gemini_api_key_here
# OPENAI_API_KEY=your_openai_api_key_here

# Optional: Database connections
# USER_DATABASE_URL=postgresql://user:pass@host:5432/dbname
# USER_MONGODB_URL=mongodb://host:27017/dbname

# Docker-specific settings
DEBUG=false
```

## Step 4: Prepare Your Documents (Optional)

```bash
# Add documents that should be processed on startup
mkdir -p documents
cp /path/to/your/files/* documents/

# Or create sample documents
echo "This is a sample document about our company services." > documents/sample.txt
```

## Step 5: Deploy with Docker

### Option A: One-Command Deployment
```bash
# Build and start everything
docker-compose up -d

# View logs
docker-compose logs -f rag-api
```

### Option B: Step-by-Step Deployment
```bash
# 1. Build the image
docker-compose build

# 2. Start in foreground (to see logs)
docker-compose up

# 3. Or start in background
docker-compose up -d
```

## Step 6: Verify Deployment

```bash
# Check container status
docker-compose ps

# Expected output:
# Name                     Command               State           Ports
# rag-api                 uvicorn app.main:app     Up      0.0.0.0:8000->8000/tcp

# Test health endpoint
curl http://localhost:8000/health

# Expected: {"status":"healthy","version":"1.0.0"}
```

## Step 7: Test the Dockerized System

```bash
# Run the test script (from host machine)
./test.sh

# Or test manually
curl -X POST "http://localhost:8000/documents/upload" \
     -F "file=@documents/sample.txt"

curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "What services does the company provide?"}'
```

## Docker Management Commands

### Viewing Logs
```bash
# View all logs
docker-compose logs

# Follow logs in real-time
docker-compose logs -f

# View specific service logs
docker-compose logs rag-api
```

### Managing the System
```bash
# Stop the system
docker-compose stop

# Start the system
docker-compose start

# Restart the system
docker-compose restart

# Stop and remove containers
docker-compose down

# Stop and remove containers + volumes
docker-compose down -v
```

### Updating the System
```bash
# Pull latest changes
git pull

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## Production Docker Configuration

### Custom docker-compose.override.yml
```yaml
# Create docker-compose.override.yml for production settings
version: '3.8'
services:
  rag-api:
    restart: always
    environment:
      - DEBUG=false
      - WORKERS=4
    deploy:
      resources:
        limits:
          memory: 2G
          cpus: '1.0'
    networks:
      - rag_network

networks:
  rag_network:
    driver: bridge
```

### Health Checks and Monitoring
```bash
# Check container health
docker-compose exec rag-api curl -f http://localhost:8000/health

# Monitor resource usage
docker stats

# View system info
curl http://localhost:8000/docs
```

---

# ☁️ PATH 4: Cloud Deployment

Deploy your RAG system to cloud platforms for scalable production use.

## AWS Deployment (using ECS)

### Step 1: Prerequisites
```bash
# Install AWS CLI
pip install awscli

# Configure AWS credentials
aws configure
```

### Step 2: Build and Push Docker Image
```bash
# Build for production
docker build -t rag-system:latest .

# Tag for ECR
docker tag rag-system:latest your-account-id.dkr.ecr.region.amazonaws.com/rag-system:latest

# Push to ECR
aws ecr get-login-password --region your-region | docker login --username AWS --password-stdin your-account-id.dkr.ecr.region.amazonaws.com
docker push your-account-id.dkr.ecr.region.amazonaws.com/rag-system:latest
```

### Step 3: Create ECS Task Definition
```json
{
  "family": "rag-system",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "rag-api",
      "image": "your-account-id.dkr.ecr.region.amazonaws.com/rag-system:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "GEMINI_API_KEY",
          "value": "your-api-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/rag-system",
          "awslogs-region": "your-region",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

## Google Cloud Deployment (using Cloud Run)

### Step 1: Prerequisites
```bash
# Install gcloud CLI
# Follow: https://cloud.google.com/sdk/docs/install

# Authenticate
gcloud auth login
gcloud config set project your-project-id
```

### Step 2: Deploy to Cloud Run
```bash
# Build and deploy in one command
gcloud run deploy rag-system \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=your-api-key
```

## Azure Deployment (using Container Instances)

### Step 1: Prerequisites
```bash
# Install Azure CLI
pip install azure-cli

# Login
az login
```

### Step 2: Deploy Container
```bash
# Create resource group
az group create --name rag-system --location eastus

# Deploy container
az container create \
  --resource-group rag-system \
  --name rag-api \
  --image your-registry/rag-system:latest \
  --cpu 1 \
  --memory 2 \
  --ports 8000 \
  --environment-variables GEMINI_API_KEY=your-api-key \
  --dns-name-label rag-system-unique
```

---

# 🔧 API Reference

## Core Endpoints

### Health & Status
```bash
GET /health
# Response: {"status": "healthy", "version": "1.0.0"}

GET /
# Response: System information and available features
```

### Document Management
```bash
# Upload document
POST /documents/upload
Content-Type: multipart/form-data
Body: file=@document.pdf

# List documents
GET /documents
# Response: {"documents": [...]}

# Delete document
DELETE /documents/{doc_id}
```

### Chat & Q&A
```bash
# Ask questions
POST /chat
Content-Type: application/json
Body: {
  "question": "What is this about?",
  "context": "optional context",
  "stream": false,
  "data_sources": ["optional-source-filter"]
}
```

### Database Integration
```bash
# Test connection
POST /datasources/test-connection
Body: {
  "db_type": "postgresql",
  "connection_string": "postgresql://user:pass@host:5432/db",
  "database_name": "mydb"
}

# Configure data source
POST /datasources
Body: {
  "name": "My Data Source",
  "database_config": {...},
  "table_config": {...}
}

# Sync data
POST /datasources/{id}/sync
Body: {
  "data_source_id": "source-id",
  "full_sync": true
}

# List data sources
GET /datasources
```

### Folder Processing
```bash
# Scan all configured folders
POST /folders/scan

# Scan specific folder
POST /folders/scan/{folder_path}

# List folder contents
GET /folders/list
GET /folders/list/{folder_path}
```

---

# 🛠 Troubleshooting

## Common Issues

### 1. API Key Errors
**Error**: `API key not valid`
**Solution**: 
- Check your `.env` file has the correct API key
- Verify the key at the provider's dashboard
- Restart the server after changing `.env`

### 2. Python Version Issues
**Error**: `Python 3.11+ required`
**Solution**:
```bash
# Check version
python3 --version

# Install Python 3.11+ if needed
# Ubuntu/Debian:
sudo apt update && sudo apt install python3.11

# macOS with Homebrew:
brew install python@3.11
```

### 3. Docker Issues
**Error**: `Docker daemon not running`
**Solution**:
```bash
# Linux:
sudo systemctl start docker

# macOS/Windows:
# Start Docker Desktop application
```

### 4. Port Already in Use
**Error**: `Port 8000 already in use`
**Solution**:
```bash
# Find process using port
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use different port
uvicorn app.main:app --port 8001
```

### 5. Database Connection Issues
**Error**: `Connection refused`
**Solution**:
- Check database is running
- Verify connection string format
- Check firewall/network settings
- Ensure user has proper permissions

### 6. Memory Issues with Large Documents
**Error**: `Out of memory`
**Solution**:
```bash
# For Docker, increase memory limits
docker run -m 4g your-image

# For large files, process in smaller chunks
# Edit chunk_size in config
```

## Getting Help

### Debug Mode
```bash
# Enable debug logging
export DEBUG=true
uvicorn app.main:app --reload

# Or in .env file
DEBUG=true
```

### Log Analysis
```bash
# View application logs
tail -f app.log

# Docker logs
docker-compose logs -f
```

### API Documentation
Visit `http://localhost:8000/docs` for interactive API documentation

### Support Resources
- 📖 **Documentation**: Check this README
- 🐛 **Issues**: Create GitHub issues for bugs
- 💬 **Discussions**: Use GitHub Discussions for questions
- 📧 **Email**: [your-email] for enterprise support

---

# 📈 Performance Optimization

## Scaling Recommendations

### Small Scale (< 100 documents)
- **RAM**: 2GB minimum
- **CPU**: 1 core sufficient
- **Storage**: 1GB for vector database

### Medium Scale (100-1000 documents)
- **RAM**: 4GB recommended
- **CPU**: 2 cores
- **Storage**: 5GB for vectors + documents

### Large Scale (1000+ documents)
- **RAM**: 8GB+ recommended
- **CPU**: 4+ cores
- **Storage**: 10GB+ SSD storage
- **Database**: Consider external PostgreSQL/MongoDB

## Configuration Tuning

### Environment Variables
```env
# Performance settings
MAX_FILE_SIZE_MB=50
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
MAX_RESULTS=5

# Worker processes (for production)
WORKERS=4

# Cache settings
ENABLE_CACHE=true
CACHE_TTL=3600
```

### Docker Resources
```yaml
# docker-compose.yml
services:
  rag-api:
    deploy:
      resources:
        limits:
          memory: 4G
          cpus: '2.0'
        reservations:
          memory: 2G
          cpus: '1.0'
```

---

# 🔒 Security Considerations

## Production Security Checklist

### API Security
- [ ] Use environment variables for API keys
- [ ] Enable HTTPS in production
- [ ] Implement rate limiting
- [ ] Add authentication if needed
- [ ] Validate all inputs
- [ ] Use secrets management for sensitive data

### Docker Security
```dockerfile
# Use non-root user
USER appuser

# Minimize attack surface
RUN apt-get remove --purge -y wget curl && \
    rm -rf /var/lib/apt/lists/*
```

### Database Security
- [ ] Use dedicated database users with minimal permissions
- [ ] Enable SSL/TLS for database connections
- [ ] Regular security updates
- [ ] Network isolation/VPC

---

# 📊 Monitoring & Logging

## Health Monitoring
```bash
# Health check endpoint
curl http://localhost:8000/health

# Detailed system status
curl http://localhost:8000/docs
```

## Log Configuration
```python
# Custom logging in production
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

## Metrics Collection
- **Response times**: Monitor API response latencies
- **Error rates**: Track failed requests
- **Resource usage**: CPU, memory, disk usage
- **Document processing**: Track upload/processing success rates

---

This comprehensive README provides step-by-step instructions for every possible deployment scenario. Users can choose their path based on their technical expertise and requirements, with detailed troubleshooting and optimization guidance included.
