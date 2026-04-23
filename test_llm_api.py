# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')

import requests

# 测试LLM API连接
url = 'https://open-gateway.anspire.cn/v6/chat/completions'
headers = {
    'Authorization': 'Bearer sk-UyEM6w8BkrXcnVpVs8EUj9brLJ59LH0X',
    'Content-Type': 'application/json'
}
data = {
    'model': 'Doubao-Seed-2.0-pro',
    'messages': [{'role': 'user', 'content': 'Say hello briefly'}],
    'max_tokens': 20
}

try:
    r = requests.post(url, json=data, headers=headers, timeout=10)
    print('Status:', r.status_code)
    print('Response:', r.text[:500])
except Exception as e:
    print('Error:', str(e))
