import requests
import time

start = time.time()

response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "qwen2.5:3b",
        "prompt": "Return only JSON {'status':'ok'}",
        "stream": False
    },
    timeout=120
)

print(response.json()["response"])
print("Time:", time.time() - start)