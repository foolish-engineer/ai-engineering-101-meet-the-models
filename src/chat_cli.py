import json
import time
import requests
from client import URL, DEFAULT_MODEL


def stream_chat(messages, model=DEFAULT_MODEL, temperature=0.8, num_ctx=2048):
    """Stream a chat response from Ollama and return (reply, final_chunk, ttft_seconds)."""
    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
        "options": {"temperature": temperature, "num_ctx": num_ctx},
    }
    reply, final, first_token_at = "", {}, None
    start = time.perf_counter()
    with requests.post(URL, json=payload, stream=True, timeout=600) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if not line:
                continue
            chunk = json.loads(line)
            piece = chunk.get("message", {}).get("content", "")
            if piece and first_token_at is None:
                first_token_at = time.perf_counter() - start
            print(piece, end="", flush=True)
            reply += piece
            if chunk.get("done"):
                final = chunk
    print()
    return reply, final, first_token_at


def main():
    """Run an interactive streaming CLI chat session with /quit, /reset, and /temp commands."""
    messages, temperature = [], 0.8
    print("Commands: /quit  /reset  /temp 0.2")
    while True:
        try:
            user = input("\nyou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user:
            continue
        if user == "/quit":
            break
        if user == "/reset":
            messages = []
            print("(history cleared)")
            continue
        if user.startswith("/temp "):
            temperature = float(user.split()[1])
            print(f"(temperature = {temperature})")
            continue
        messages.append({"role": "user", "content": user})
        print("model> ", end="", flush=True)
        reply, final, ttft = stream_chat(messages, temperature=temperature)
        messages.append({"role": "assistant", "content": reply})
        secs = final.get("eval_duration", 0) / 1e9
        out = final.get("eval_count", 0)
        if final and ttft is not None and secs:
            print(
                f"[prompt tokens: {final.get('prompt_eval_count')} | output tokens: {out} | "
                f"first token: {ttft:.2f}s | speed: {out / secs:.1f} tok/s]"
            )
        else:
            print("[stats unavailable]")


if __name__ == "__main__":
    main()
