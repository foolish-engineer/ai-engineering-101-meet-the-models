import tiktoken
from client import chat

SENTENCES = {
    "English": "The train to Pune leaves at six in the morning.",
    "Hindi": "पुणे जाने वाली ट्रेन सुबह छह बजे निकलती है।",
}
enc = tiktoken.get_encoding("cl100k_base")

for lang, text in SENTENCES.items():
    n_tiktoken = len(enc.encode(text))
    r = chat([{"role": "user", "content": f"Repeat this sentence exactly: {text}"}],
             temperature=0, seed=1, num_predict=80)
    print(f"{lang}: {len(text)} chars | tiktoken tokens: {n_tiktoken} | "
          f"model prompt tokens: {r['prompt_tokens']} | model output tokens: {r['output_tokens']}")
