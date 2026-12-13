# AI 101: Meet the Models: Step-by-Step Build Guide

**Project:** Model explorer. A command-line chat tool on a small local LLM, plus four small experiments on tokens, temperature, context limits and prompt wording.
**Repo name:** `ai-engineering-101-meet-the-models`
**Goal:** understand what an LLM is from the outside, and learn to measure it.

## Definition of done
- [ ] A working command-line chat tool that streams replies and shows token and speed stats
- [ ] Four experiments run and written up (A tokens, B temperature, C context limit and fact position, D prompt wording)
- [ ] `FAILURES.md` with **5 surprising failures** (exact prompt, settings, what you expected, what you got)
- [ ] `REPORT.md` with a table comparing **two settings** (two models) on tokens, latency and cost for the same task
- [ ] Everything committed to GitHub with a README

## How to use this guide
- **Type the code yourself.** Don't paste it. Typing is how it sticks.
- **Don't skip checkpoints.** Each step ends with something you should see. If you don't see it, fix it before moving on.
- **Commit after every step** (`git add . && git commit -m "step N"`).
- I wrote the code and API details from the Ollama docs. If a field or option behaves differently on your version, check https://docs.ollama.com/api/chat and trust the docs.

## What you need
- Python 3.10+, Git, a terminal (from the SE series)
- An ordinary laptop with 8 GB RAM. No GPU needed
- Internet for the one-time downloads (Ollama, a model, Python packages, tiktoken's vocabulary)

---

## Step 1: Install Ollama and run a model
Ollama runs open models on your own machine and exposes them through a local web API.

1. Install Ollama from https://ollama.com/download (Windows, Mac or Linux).
2. Pull a small model. Check https://ollama.com/library for current names; these two are small enough for 8 GB:
   ```
   ollama pull llama3.2:3b
   ollama pull llama3.2:1b
   ```
3. Try it:
   ```
   ollama run llama3.2:3b "Explain what a token is in one sentence."
   ```
4. Open http://localhost:11434 in a browser. It should say "Ollama is running".

**Checkpoint:** you got a sentence back from a model running on your own laptop.
**If stuck:** "connection refused" means Ollama isn't running (start the app, or run `ollama serve`). Very slow or out of memory? Use the 1b model for everything and close other apps.

## Step 2: Create the project
```
mkdir ai-engineering-101-meet-the-models
cd ai-engineering-101-meet-the-models
git init
python -m venv .venv
```
Activate the environment:
- Mac/Linux: `source .venv/bin/activate`
- Windows: `.venv\Scripts\activate` (if PowerShell blocks it, run `Set-ExecutionPolicy -Scope Process Bypass` first)

Then:
```
pip install requests tiktoken
pip freeze > requirements.txt
mkdir src
```
Create `.gitignore` containing:
```
.venv/
__pycache__/
```
**Windows only:** to print Hindi in the console, set `PYTHONUTF8=1` (PowerShell: `$env:PYTHONUTF8 = "1"`) before running scripts.

**Checkpoint:** `python --version` works inside the activated environment, and `git status` shows your files.

## Step 3: Make your first raw API call
Create `src/01_raw_call.py`:
```python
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
```
Run it: `python src/01_raw_call.py`

**Checkpoint:** you see a JSON response. Find these fields: `message`, `done_reason`, `prompt_eval_count`, `eval_count`, `prompt_eval_duration`, `eval_duration`, `total_duration`.

**Do this:** create `NOTES.md` and write one line for each field saying what you think it means. Timings are in **nanoseconds** (divide by 1,000,000,000 for seconds). `prompt_eval_count` is the number of input tokens, `eval_count` the number of output tokens. Confirm against the usage page in the Ollama docs.

## Step 4: Build a reusable client
Create `src/client.py`:
```python
import time
import requests

URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "llama3.2:3b"  # change to the model you pulled


def chat(messages, model=DEFAULT_MODEL, temperature=0.8, num_ctx=2048,
         num_predict=256, seed=None):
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
```
Create `src/cost.py`:
```python
# Look up the CURRENT price per 1 million tokens for any hosted model you want
# to compare against (check its official pricing page; prices change).
PRICE_PER_M_INPUT = 0.0
PRICE_PER_M_OUTPUT = 0.0


def hypothetical_cost(prompt_tokens, output_tokens):
    return (prompt_tokens * PRICE_PER_M_INPUT + output_tokens * PRICE_PER_M_OUTPUT) / 1_000_000
```
Fill in the two prices now. Your local model costs nothing, so this number answers: "what would this have cost on a hosted model?"

Quick test, in a Python shell from `src/`:
```
cd src
python -c "from client import chat; print(chat([{'role':'user','content':'Say hi'}]))"
```
**Checkpoint:** you get a dictionary with text, token counts, seconds and `done_reason`.
**Learn:** `done_reason` is `stop` when the model finished and `length` when it was cut off by `num_predict`. Try `num_predict=5` and see.

## Step 5: Build the streaming chat tool
Create `src/chat_cli.py`:
```python
import json
import time
import requests
from client import URL, DEFAULT_MODEL


def stream_chat(messages, model=DEFAULT_MODEL, temperature=0.8, num_ctx=2048):
    payload = {
        "model": model, "messages": messages, "stream": True,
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
    messages, temperature = [], 0.8
    print("Commands: /quit  /reset  /temp 0.2")
    while True:
        user = input("\nyou> ").strip()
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
            print(f"[prompt tokens: {final.get('prompt_eval_count')} | output tokens: {out} | "
                  f"first token: {ttft:.2f}s | speed: {out / secs:.1f} tok/s]")
        else:
            print("[stats unavailable]")


if __name__ == "__main__":
    main()
```
Run: `python src/chat_cli.py`

**Checkpoint:** replies appear word by word, and a stats line appears after each reply.
**Do this:** ask five questions in a row without `/reset`. Watch the **prompt tokens** number. It grows every turn. Write down why in `NOTES.md`. (Hint: the model remembers nothing. The tool sends the whole conversation again each time.)
Then try `/temp 0` and `/temp 1.5` on the same question.

## Step 6: Experiment A, tokens
Create `src/exp_a_tokens.py`:
```python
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
```
Run it from `src/`.

**Checkpoint:** two lines of output.
**Write in `NOTES.md`:**
- Which sentence uses more tokens per character? By how much?
- The model's prompt token count includes a fixed instruction and chat template, so compare the **difference** between the two lines, not the absolute numbers.
- `tiktoken` is a different tokenizer from your model's. Do the counts match? What does that tell you about "how many tokens is this text"?

## Step 7: Experiment B, temperature
Create `src/exp_b_temperature.py`:
```python
from client import chat

PROMPT = "Give me a name for a chai stall. Reply with only the name."

for temp in (0.0, 1.0):
    print(f"temperature {temp}")
    for _ in range(5):
        r = chat([{"role": "user", "content": PROMPT}], temperature=temp, num_predict=20)
        print("  ", r["text"].strip())
```
**Checkpoint:** at 0.0 the five answers are the same or almost; at 1.0 they differ.
**Write in `NOTES.md`:** three sentences on what temperature does and when you'd use 0.

## Step 8: Experiment C, the context limit and where a fact sits
Models can only read a limited number of tokens at once (the context window). Part 1 shows what happens past the limit. Part 2 asks a subtler question: when everything fits, does it matter *where* in the text a fact sits?

### Part 1: past the limit
Create `src/exp_c_context.py`:
```python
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
```
The secret code sits at the **start** of the text. If the text grows past the window, the start can be cut off.

**Checkpoint:** a table of 8 lines.
**Write in `NOTES.md`:**
- At which filler size does the model stop finding the code, for each `num_ctx`?
- Does `prompt_tokens` stop growing near `num_ctx` while the text keeps growing? What does that suggest happened to the beginning of your text?
- Did you get an error or a wrong answer with no warning? Which is worse for a real product?

**If your laptop struggles:** drop to the 1b model, or only test 2048.

### Part 2: does position matter when everything fits?
Here the whole text fits in the window. We hide the secret code at the **start**, **middle** or **end** and test each position with three different codes, so one lucky answer can't fool you. Create `src/exp_c2_position.py`:
```python
from client import chat

FILLER = "The weather in the city was pleasant and the streets were busy with people. "
QUESTION = "\n\nQuestion: What is the secret code? Answer with only the number."
CODES = ["7421", "3086", "5539"]

for n in (60, 200):                          # about 900 and 3000 tokens: both fit in a 4096 window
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
```
**Predict first:** for each text length, which position will be found most reliably? Write your guess in `NOTES.md`.
**Checkpoint:** two blocks of three lines, each ending in something like `middle: 2/3 found`.
**What to expect (a guess, not a measurement):** some models are less reliable at using facts buried in the middle of a long text than facts at the start or end. Small models, short tests and only three trials per position are noisy, so you may see no pattern at all. **That is a valid result**: write down exactly what you saw, and say how many trials you would need before trusting a pattern.
**Write in `NOTES.md`:**
- Did position change the result for the short text? For the long one?
- With only 3 trials per position, how sure can you be? What would you change to be surer?
- If a real product pastes a long document into the prompt, what does this suggest about where to put the most important instruction or fact?

## Step 9: Experiment D, prompt wording (your first mini-eval)
Create `src/sentiment_data.py`:
```python
DATA = [
    ("The delivery was quick and the food was still hot.", "positive"),
    ("Waited two hours and nobody answered my calls.", "negative"),
    ("Great value for the price, will order again.", "positive"),
    ("The phone stopped working after three days.", "negative"),
    ("Staff was polite and fixed my issue in minutes.", "positive"),
    ("Packaging was torn and half the items were missing.", "negative"),
    ("Loved the fit, the fabric feels really soft.", "positive"),
    ("Oh great, another delay. Just what I needed.", "negative"),
    ("The app is smooth and the payment went through instantly.", "positive"),
    ("Battery drains by afternoon, very disappointed.", "negative"),
]

PROMPTS = {
    "plain": "Is this review positive or negative?\n\n{text}",
    "strict": ("Classify the sentiment of the review as POSITIVE or NEGATIVE. "
               "Reply with exactly one word and nothing else.\n\nReview: {text}"),
    "few_shot": ("Classify the sentiment of the review as POSITIVE or NEGATIVE. "
                 "Reply with exactly one word and nothing else.\n\n"
                 "Review: Fast service, very happy.\nAnswer: POSITIVE\n\n"
                 "Review: The item broke on day one.\nAnswer: NEGATIVE\n\n"
                 "Review: {text}\nAnswer:"),
}


def parse(output):
    low = output.lower()
    pos, neg = "positive" in low, "negative" in low
    if pos and not neg:
        return "positive"
    if neg and not pos:
        return "negative"
    return "unparseable"
```
Create `src/exp_d_wording.py`:
```python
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
```
**Checkpoint:** three scores like `strict: 9/10 correct`, plus the wrong cases printed.
**Write in `NOTES.md`:**
- Which wording scored best? Why do you think so?
- Look at the wrong ones. Was the model wrong about the sentiment, or wrong about the **format** (rambling, unparseable)?
- You now have a number instead of an opinion. This habit is the start of evals (AI 105).

**Extension:** add 5 harder reviews (mixed feelings, sarcasm, Hinglish) and re-run.

## Step 10: Hunt for 5 surprising failures
Create `FAILURES.md` with this template, one block per failure:
```
### Failure N: short title
- Prompt (exact):
- Settings (model, temperature, num_ctx):
- Expected:
- Got:
- Why it surprised me:
- My guess about the cause:
- Category: knowledge / reasoning / format / context / language
```
Try prompts like these and keep the ones that go wrong:
- Arithmetic: `What is 48217 × 3906?` (check the answer with Python)
- Letter counting: `How many times does the letter "r" appear in "strawberry"?`
- Format: `Reply with only YES or NO: Is Mumbai the capital of India?` (does it add extra words?)
- Made-up source: ask it to summarize a paper title you invented and see if it invents details
- Recent facts: ask about something recent (it may answer confidently and wrongly)
- Language: ask the same question in Hindi, then in English. Compare quality
- Long instructions: give 6 formatting rules and check how many it follows

**Checkpoint:** five entries. Reproduce each one at least twice so you know it isn't a one-off. Use `temperature=0` to make reproduction easier.

## Step 11: Compare two settings (the measured number)
Create `src/exp_e_compare.py`:
```python
from client import chat
from cost import hypothetical_cost
from sentiment_data import DATA, PROMPTS, parse

MODELS = ["llama3.2:1b", "llama3.2:3b"]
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
```
Run it and paste the printed table into `REPORT.md`.

**Checkpoint:** a two-row table with real numbers.
**Add to `REPORT.md`:** five short lines:
1. What changed between the two settings, and by how much?
2. Is the faster setting good enough for this task?
3. What would 10,000 requests cost at your hypothetical price?
4. One thing you learned about tokens, temperature, context and prompt wording each.
5. One thing you'd test next.

## Step 12: Write the README and publish
Create `README.md` using this structure:
- **Goal** (one line)
- **Prerequisites** (SE series basics, 8 GB laptop)
- **What you'll learn**
- **Setup** (install Ollama, pull the model, create the environment, install requirements)
- **Milestones** (Steps 3 to 11, each with its checkpoint)
- **Self-check questions** (below)
- **Common mistakes** (write down the ones you hit while building)
- **Extensions**
- Link to `FAILURES.md` and `REPORT.md`

Self-check questions:
1. Why does the prompt token count grow on every turn of a chat?
2. What does temperature change, and when would you set it to 0?
3. What can happen when your text is longer than the context window?
4. Why can the same sentence cost more tokens in Hindi than in English?
5. Why measure 10 examples instead of trying a few prompts by eye?

Push to GitHub:
```
git add .
git commit -m "AI 101: Meet the Models"
git branch -M main
git remote add origin https://github.com/<your-username>/ai-engineering-101-meet-the-models.git
git push -u origin main
```

## Final structure
```
ai-engineering-101-meet-the-models/
  README.md
  NOTES.md
  FAILURES.md
  REPORT.md
  requirements.txt
  .gitignore
  src/
    01_raw_call.py
    client.py
    cost.py
    chat_cli.py
    exp_a_tokens.py
    exp_b_temperature.py
    exp_c_context.py
    exp_c2_position.py
    sentiment_data.py
    exp_d_wording.py
    exp_e_compare.py
```

## Common problems
| Problem | Fix |
|---|---|
| `Connection refused` | Ollama isn't running. Start the app or run `ollama serve` |
| `404` or "model not found" | Run `ollama pull <model>` and match the name in `client.py` |
| Out of memory or very slow | Use `llama3.2:1b`, lower `num_ctx`, close other apps |
| Hindi shows as `????` on Windows | Set `PYTHONUTF8=1` and use Windows Terminal |
| `ModuleNotFoundError: client` | Run scripts from the `src/` folder |
| First call is very slow | The model is loading. The warm-up call in Step 11 handles this |
| Different numbers every run | Use `temperature=0` and a fixed `seed`. Small variation can still happen |

## After you finish (teaching version)
When you turn this into the public course for students, keep your own notes: the surprises, the errors you hit and how you fixed them. Those become the "Common mistakes" section, and they're the most valuable part for beginners. Then ask 2 or 3 real students to follow the README cold and fix wherever they get stuck.