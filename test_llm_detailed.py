import os
import sys
sys.path.insert(0, 'D:/CodeBuddy/Finally_Project/backend')

# 切换到正确目录
os.chdir('D:/CodeBuddy/Finally_Project/backend')

from app.core.config import settings
from openai import OpenAI

print(f"Working directory: {os.getcwd()}")
print(f"API Key loaded: {settings.OPENAI_API_KEY is not None}")
if settings.OPENAI_API_KEY:
    print(f"API Key: {settings.OPENAI_API_KEY[:10]}...")
print(f"Base URL: {settings.OPENAI_BASE_URL}")
print(f"Model: {settings.MODEL_NAME}")

try:
    client = OpenAI(
        api_key=settings.OPENAI_API_KEY,
        base_url=settings.OPENAI_BASE_URL
    )
    
    print("\nCalling API...")
    response = client.chat.completions.create(
        model=settings.MODEL_NAME,
        messages=[{"role": "user", "content": "Hello"}],
        max_tokens=100,
        stream=False
    )
    
    print(f"Success! Response: {response.choices[0].message.content}")
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
