import os
import json
import google.generativeai as genai
from openai import OpenAI

def get_gemini_models(api_key):
    try:
        genai.configure(api_key=api_key)
        models = genai.list_models()
        return [m.name.replace('models/', '') for m in models if 'generateContent' in m.supported_generation_methods]
    except Exception as e:
        return [f"Error: {e}"]

def get_openai_models(api_key):
    try:
        client = OpenAI(api_key=api_key)
        models = client.models.list()
        # Filter for GPT models to keep it clean
        return [m.id for m in models.data if 'gpt' in m.id]
    except Exception as e:
        return [f"Error: {e}"]

if __name__ == "__main__":
    # This is for testing purposes only
    test_key = os.getenv("GOOGLE_API_KEY")
    if test_key:
        print("Gemini Models:", get_gemini_models(test_key))
    
    test_openai = os.getenv("OPENAI_API_KEY")
    if test_openai:
        print("OpenAI Models:", get_openai_models(test_openai))
