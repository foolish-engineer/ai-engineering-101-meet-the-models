from client import chat

PROMPT = "Give me a name of a color. Reply with only the name."

for temp in (0.0, 1.0):
    print(f"temperature {temp}")
    for _ in range(5):
        r = chat([{"role": "user", "content": PROMPT}], temperature=temp, num_predict=20)
        print("  ", r["text"].strip())
