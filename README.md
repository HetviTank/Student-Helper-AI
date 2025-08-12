# Student Helper AI

A FastAPI-based document Q&A system that allows admins to upload PDF documents and students to ask questions based on the content.

## Features

- Admin authentication
- PDF document upload and processing
- Vector-based document search
- Multi-language support (including Gujarati)
- Out-of-scope question detection

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set your OpenAI API key in `.env` file:
```
OPENAI_API_KEY=your-actual-openai-api-key
```

3. Run the application:
```bash
python main.py
```

## API Endpoints

### 1. Admin Login
```
POST /admin/login
{
    "username": "admin",
    "password": "password123"
}
```

### 2. Upload Document
```
POST /admin/upload-document
Headers: Authorization: Bearer <token>
Body: multipart/form-data with PDF file
```

### 3. Chat Completion
```
POST /chat
{
    "question": "Your question here"
}
```

## Usage

1. Login as admin to get access token
2. Upload a PDF document using the token
3. Ask questions related to the document content
4. System will respond in the same language as the question
5. Out-of-scope questions will be rejected

## Default Admin Credentials
- Username: admin
- Password: password123

## Notes

- Supports Gujarati and other languages
- Uses sentence-transformers for embeddings
- ChromaDB for vector storage
- OpenAI GPT-3.5-turbo for responses
- Automatically chunks documents for better retrieval