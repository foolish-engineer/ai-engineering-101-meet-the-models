from client import chat

FILLER = "The weather in the city was pleasant and the streets were busy with people. "
QUESTION = "\n\nQuestion: What is the secret code? Answer with only the number."
CODES = ["7421", "3086", "5539"]

for n in (60, 200):  # about 900 and 3000 tokens: both fit in a 4096 window
    print(f"=== filler sentences: {n} ===")
    for where in ("start", "middle", "end"):
        position = {"start": 0, "middle": n // 2, "end": n}[where]
        found = 0
        for code in CODES:
            parts = [FILLER] * n
            parts.insert(position, f"The secret code is {code}. ")
            prompt = "".join(parts) + QUESTION
            r = chat([{"role": "user", "content": prompt}], temperature=0,
                     num_ctx=4096, num_predict=20)
            ok = code in r["text"]
            found += ok
            print(f"  {where:>6} code={code} found={ok} answer={r['text'].strip()[:30]!r}")
        print(f"{where}: {found}/{len(CODES)} found\n")
