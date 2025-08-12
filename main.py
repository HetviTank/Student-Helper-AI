from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationToken
from pydantic import BaseModel
import os
import PyPDF2
from sentence_transformers import SentenceTransformer
import chromadb
from openai import OpenAI
import io
from typing import Optional

app = FastAPI(title="Student Helper AI")
security = HTTPBearer()

embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
chroma_client = chromadb.Client()
collection = None
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", "your-openai-key"))

class LoginRequest(BaseModel):
    username: str
    password: str

class ChatRequest(BaseModel):
    question: str

class LoginResponse(BaseModel):
    access_token: str
    message: str

class ChatResponse(BaseModel):
    answer: str

ADMIN_CREDENTIALS = {"admin": "password123"}
ADMIN_TOKEN = "admin_token_123"

def verify_admin_token(token: HTTPAuthorizationToken = Depends(security)):
    if token.credentials != ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid token")
    return token

def extract_text_from_pdf(pdf_file):
   
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() + "\n"
    return text

def chunk_text(text, chunk_size=500):
  
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
    return chunks

@app.post("/admin/login", response_model=LoginResponse)
async def admin_login(request: LoginRequest):
    
    if request.username in ADMIN_CREDENTIALS and ADMIN_CREDENTIALS[request.username] == request.password:
        return LoginResponse(access_token=ADMIN_TOKEN, message="Login successful")
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.post("/admin/upload-document")
async def upload_document(
    file: UploadFile = File(...),
    token: HTTPAuthorizationToken = Depends(verify_admin_token)
):
   
    global collection
    
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    try:
       
        pdf_content = await file.read()
        pdf_file = io.BytesIO(pdf_content)
        

        text = extract_text_from_pdf(pdf_file)
        if not text.strip():
            raise HTTPException(status_code=400, detail="No text found in PDF")
        
       
        chunks = chunk_text(text)
        
        
        try:
            chroma_client.delete_collection("knowledge_base")
        except:
            pass
        
        collection = chroma_client.create_collection("knowledge_base")
        
       
        embeddings = embedding_model.encode(chunks)
        
       
        collection.add(
            embeddings=embeddings.tolist(),
            documents=chunks,
            ids=[f"chunk_{i}" for i in range(len(chunks))]
        )
        
        return {"message": f"Document uploaded successfully. Processed {len(chunks)} chunks."}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")

@app.post("/chat", response_model=ChatResponse)
async def chat_completion(request: ChatRequest):
   
    global collection
    
    if collection is None:
        raise HTTPException(status_code=400, detail="No knowledge document uploaded yet")
    
    try:
        
        question_embedding = embedding_model.encode([request.question])
        
        
        results = collection.query(
            query_embeddings=question_embedding.tolist(),
            n_results=3
        )
        
        if not results['documents'][0]:
            return ChatResponse(answer="I don't have information about this topic in the uploaded document. Please ask questions related to the document content.")
        
      
        context = "\n".join(results['documents'][0])
        
        
        prompt = f"""Based on the following document content, answer the user's question. If the question is not related to the document content, respond that this is outside the scope of the uploaded document.

Document Content:
{context}

Question: {request.question}

Answer in the same language as the question. If you cannot find relevant information in the document, say "This question is outside the scope of the uploaded document."
"""
        
      
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that answers questions based only on the provided document content."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500,
            temperature=0.3
        )
        
        answer = response.choices[0].message.content
        return ChatResponse(answer=answer)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat request: {str(e)}")

@app.get("/")
async def root():
    return {"message": "Student Helper AI is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)