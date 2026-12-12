import json
import requests

URL = "http://localhost:11434/api/chat"
payload = {
    "model": "llama3.2:3b",
    "messages": [{"role": "user", "content": "Explain what a token is in one sentence."}],
    "stream": False,
}
r = requests.post(URL, json=payload, timeout=300)
r.raise_for_status()
print(json.dumps(r.json(), indent=2))
