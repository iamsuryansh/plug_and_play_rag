#!/usr/bin/env python3
"""
Simple example showing how to use the RAG API
"""
import requests
import json

API_BASE = "http://localhost:8000"

def test_health():
    """Test if the API is running"""
    response = requests.get(f"{API_BASE}/health")
    print(f"Health: {response.json()}")
    
def upload_document(file_path):
    """Upload a document for processing"""
    with open(file_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(f"{API_BASE}/documents/upload", files=files)
        print(f"Upload result: {response.json()}")
        return response.json()

def list_documents():
    """List all processed documents"""
    response = requests.get(f"{API_BASE}/documents")
    print(f"Documents: {response.json()}")

def ask_question(question):
    """Ask a question using RAG"""
    data = {"question": question}
    response = requests.post(f"{API_BASE}/chat", json=data)
    print(f"Q: {question}")
    print(f"A: {response.json()['answer']}")

if __name__ == "__main__":
    # Test the system
    test_health()
    
    # Create a sample document if it doesn't exist
    sample_content = """
    This is a sample document about our company.
    We provide RAG solutions for businesses.
    Our main products include document processing and AI-powered Q&A systems.
    """
    
    with open("sample_doc.txt", "w") as f:
        f.write(sample_content)
    
    # Upload and process
    upload_document("sample_doc.txt")
    list_documents()
    
    # Ask questions
    ask_question("What does your company provide?")
    ask_question("Tell me about your products.")