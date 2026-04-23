import httpx
import json

print("Testing Anspire API...")

# Test with /v6 endpoint (as provided by user)
try:
    response = httpx.post(
        'https://open-gateway.anspire.cn/v6/chat/completions',
        headers={
            'Authorization': 'Bearer sk-UyEM6w8BkrXcnVpVs8EUj9brLJ59LH0X',
            'Content-Type': 'application/json'
        },
        json={
            'model': 'Doubao-Seed-2.0-pro',
            'messages': [{'role': 'user', 'content': 'Hello'}],
            'max_tokens': 100
        },
        timeout=30
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text[:500]}")
except Exception as e:
    print(f"Error: {e}")
