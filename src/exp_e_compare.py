from client import chat
from cost import hypothetical_cost
from sentiment_data import DATA, PROMPTS, parse

MODELS = ["llama3.2:1b", "llama3.2:3b", "mistral:7b"]
TEMPLATE = PROMPTS["strict"]

print("| model | accuracy | prompt tokens | output tokens | avg seconds | tokens/sec | hypothetical cost |")
print("|---|---|---|---|---|---|---|")
for model in MODELS:
    chat([{"role": "user", "content": "hi"}], model=model, num_predict=1)  # warm-up: loads the model
    correct = p_tok = o_tok = 0
    secs, speeds = [], []
    for text, label in DATA:
        r = chat([{"role": "user", "content": TEMPLATE.format(text=text)}],
                 model=model, temperature=0, seed=1, num_predict=30)
        correct += parse(r["text"]) == label
        p_tok += r["prompt_tokens"] or 0
        o_tok += r["output_tokens"]
        secs.append(r["wall_seconds"])
        if r["tokens_per_second"]:
            speeds.append(r["tokens_per_second"])
    cost = hypothetical_cost(p_tok, o_tok)
    avg_secs = sum(secs) / len(secs)
    avg_speed = sum(speeds) / len(speeds) if speeds else 0
    print(f"| {model} | {correct}/{len(DATA)} | {p_tok} | {o_tok} | {avg_secs:.2f} | {avg_speed:.1f} | ${cost:.6f} |")
