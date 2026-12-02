import os
import requests

api_key = os.environ.get("NVIDIA_API_KEY")

if not api_key:
    raise ValueError("NVIDIA_API_KEY is not configured")

url = "https://integrate.api.nvidia.com/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

payload = {
    "model": "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
    "messages": [
        {
            "role": "user",
            "content": "Explain what an AI agent is in three simple sentences."
        }
    ],
    "max_tokens": 150,
    "stream": False,
    "temperature": 0.6,
    "top_p": 0.95
}

response = requests.post(url, headers=headers, json=payload, timeout=60)

print("HTTP Status:", response.status_code)
print("Response:", response.text)
