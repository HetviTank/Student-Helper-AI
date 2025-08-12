import requests
import json

BASE_URL = "http://localhost:8000"

def test_admin_login():
  
    response = requests.post(f"{BASE_URL}/admin/login", 
                           json={"username": "admin", "password": "password123"})
    print("Login Response:", response.json())
    return response.json().get("access_token")

def test_upload_document(token):
  
    headers = {"Authorization": f"Bearer {token}"}
    
    # You need to have a PDF file to test this
    with open("test_document.pdf", "rb") as f:
        files = {"file": ("test_document.pdf", f, "application/pdf")}
        response = requests.post(f"{BASE_URL}/admin/upload-document", 
                               files=files, headers=headers)
    print("Upload Response:", response.json())

def test_chat(question):
   
    response = requests.post(f"{BASE_URL}/chat", 
                           json={"question": question})
    print("Chat Response:", response.json())

if __name__ == "__main__":
    
    token = test_admin_login()
   
    test_chat("What is this document about?")