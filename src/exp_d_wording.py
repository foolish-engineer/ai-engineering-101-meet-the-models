from client import chat
from sentiment_data import DATA, PROMPTS, parse

for name, template in PROMPTS.items():
    correct = 0
    for text, label in DATA:
        r = chat([{"role": "user", "content": template.format(text=text)}],
                 temperature=0, seed=1, num_predict=60)
        got = parse(r["text"])
        correct += got == label
        if got != label:
            print(f"  [{name}] expected={label} got={got!r} output={r['text'].strip()[:60]!r}")
    print(f"{name}: {correct}/{len(DATA)} correct\n")
