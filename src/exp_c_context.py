from client import chat

NEEDLE = "The secret code is 7421. "
FILLER = "The weather in the city was pleasant and the streets were busy with people. "
QUESTION = "\n\nQuestion: What is the secret code? Answer with only the number."

for num_ctx in (2048, 4096):
    for n in (10, 50, 150, 300):
        prompt = NEEDLE + FILLER * n + QUESTION
        r = chat([{"role": "user", "content": prompt}], temperature=0,
                 num_ctx=num_ctx, num_predict=20)
        found = "7421" in r["text"]
        print(f"num_ctx={num_ctx:>5} filler={n:>4} prompt_tokens={r['prompt_tokens']} "
              f"found={found} answer={r['text'].strip()[:40]!r}")
