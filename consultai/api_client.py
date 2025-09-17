# consultai/api_client.py
import os
import requests
import json
from typing import Optional

class APIClient:
    def __init__(self):
        self.groq_api_key = os.getenv('GROQ_API_KEY')
        self.hf_api_key = os.getenv('HF_API_KEY')
        
    def get_groq_response(self, prompt: str) -> Optional[str]:
        """Get response from Groq API (fast and free)"""
        if not self.groq_api_key:
            return None
            
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.groq_api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "llama-3.1-8b-instant",  # Fast free model
            "messages": [
                {
                    "role": "system", 
                    "content": "You are a helpful assistant. Provide clear, concise answers. If you don't know something, say so."
                },
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 500,
            "temperature": 0.7
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=10)
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content'].strip()
        except Exception as e:
            print(f"Groq API error: {e}")
        return None
    
    def get_huggingface_response(self, prompt: str) -> Optional[str]:
        """Get response from Hugging Face Inference API"""
        if not self.hf_api_key:
            return None
            
        # Using a good free model
        url = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-large"
        headers = {"Authorization": f"Bearer {self.hf_api_key}"}
        
        data = {"inputs": prompt}
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=15)
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get('generated_text', '').strip()
        except Exception as e:
            print(f"HuggingFace API error: {e}")
        return None
    
    def get_local_ollama_response(self, prompt: str) -> Optional[str]:
        """Get response from local Ollama (if running)"""
        url = "http://localhost:11434/api/generate"
        
        data = {
            "model": "llama3.2:1b",  # Lightweight model
            "prompt": prompt,
            "stream": False
        }
        
        try:
            response = requests.post(url, json=data, timeout=30)
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '').strip()
        except Exception as e:
            print(f"Ollama API error: {e}")
        return None
    
    def get_fallback_response(self, prompt: str) -> str:
        """Try multiple APIs in order of preference"""
        
        # Try Groq first (fastest)
        response = self.get_groq_response(prompt)
        if response:
            return response
            
        # Try Hugging Face
        response = self.get_huggingface_response(prompt)
        if response:
            return response
            
        # Try local Ollama
        response = self.get_local_ollama_response(prompt)
        if response:
            return response
            
        # Fallback message
        return ("I don't have enough information in the uploaded documents to answer this question. "
                "To get better answers for general questions, please set up a free API key for Groq or Hugging Face. "
                "Check the README for setup instructions.")