#!/bin/bash

# Simple test script for the RAG API

set -e

API_URL="http://localhost:8000"

echo "🧪 Testing RAG System"
echo "==================="

# Check if service is running
echo "1. Health Check..."
if curl -s -f "${API_URL}/health" > /dev/null; then
    echo "✅ API is running"
else
    echo "❌ API is not running. Start with: uvicorn app.main:app --reload"
    exit 1
fi

# List current documents
echo "2. Current documents:"
curl -s "${API_URL}/documents" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    docs = data.get('documents', [])
    if docs:
        for doc in docs:
            print(f'   - {doc[\"filename\"]} ({doc[\"chunks\"]} chunks)')
    else:
        print('   No documents found')
except:
    print('   Could not parse response')
"

# Create and upload a test document
echo "3. Uploading test document..."
cat > /tmp/test_rag.txt << EOF
This is a test document for the RAG system.
It contains information about our company's AI services.
We specialize in building custom RAG solutions for businesses.
Our technology stack includes FastAPI, ChromaDB, and various LLM providers.
EOF

response=$(curl -s -X POST "${API_URL}/documents/upload" -F "file=@/tmp/test_rag.txt")
if echo "$response" | grep -q "success\|processed"; then
    echo "✅ Document uploaded successfully"
else
    echo "⚠️  Upload response: $response"
fi

# Test chat functionality
echo "4. Testing chat..."
sleep 2  # Wait for processing

chat_response=$(curl -s -X POST "${API_URL}/chat" \
    -H "Content-Type: application/json" \
    -d '{"question": "What services do you provide?"}')

if echo "$chat_response" | grep -q "answer"; then
    echo "✅ Chat is working"
    echo "   Response: $(echo "$chat_response" | python3 -c "import sys,json; print(json.load(sys.stdin)['answer'][:100])..."))"
else
    echo "❌ Chat failed: $chat_response"
fi

# Clean up
rm -f /tmp/test_rag.txt

echo ""
echo "🎉 Basic functionality test completed!"
echo "📖 Visit http://localhost:8000/docs for API documentation"