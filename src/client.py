import time
import requests

URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "llama3.2:3b"


def chat(messages, model=DEFAULT_MODEL, temperature=0.8, num_ctx=2048,
         num_predict=256, seed=None):
    """Send a non-streaming chat request to Ollama and return reply text and metrics."""
    options = {"temperature": temperature, "num_ctx": num_ctx, "num_predict": num_predict}
    if seed is not None:
        options["seed"] = seed
    payload = {"model": model, "messages": messages, "stream": False, "options": options}

    start = time.perf_counter()
    r = requests.post(URL, json=payload, timeout=600)
    r.raise_for_status()
    wall = time.perf_counter() - start

    d = r.json()
    eval_seconds = d.get("eval_duration", 0) / 1e9
    output_tokens = d.get("eval_count", 0)
    return {
        "text": d["message"]["content"],
        "prompt_tokens": d.get("prompt_eval_count"),
        "output_tokens": output_tokens,
        "wall_seconds": wall,
        "tokens_per_second": (output_tokens / eval_seconds) if eval_seconds else None,
        "done_reason": d.get("done_reason"),
    }
