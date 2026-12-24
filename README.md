# AI 101: Meet the Models

Understand what a Large Language Model looks like from the outside—and learn how to measure it—using a streaming local CLI chat tool and controlled experiments via [Ollama](https://ollama.com).

- **Build guide:** [`plans/ai-101-meet-the-models.md`](plans/ai-101-meet-the-models.md)
- **Results:** [`REPORT.md`](REPORT.md) (3-model comparison) and [`FAILURES.md`](FAILURES.md) (5 reproducible failures)

## Prerequisites

- **Python** 3.10+
- **Git**
- **[Ollama](https://ollama.com/download)** (local model runner exposing `http://localhost:11434`)
- **Hardware:** 8 GB RAM (no GPU required; use `llama3.2:1b` if `llama3.2:3b` is slow, and treat `mistral:7b` in `src/exp_e_compare.py` as optional on 8 GB machines)

## Setup

### 1. Install Ollama and pull models

Download Ollama from [ollama.com/download](https://ollama.com/download), then pull the models used across the scripts:

```bash
ollama pull llama3.2:3b
ollama pull llama3.2:1b
ollama pull mistral:7b   # optional (~4.4 GB, used in src/exp_e_compare.py)
```

Verify Ollama is running:

```bash
ollama run llama3.2:3b "Explain what a token is in one sentence."
```

Opening `http://localhost:11434` in a browser should return `Ollama is running`.

### 2. Clone and create a virtual environment

```bash
git clone https://github.com/foolish-engineer/ai-engineering-101-meet-the-models.git
cd ai-engineering-101-meet-the-models
python3 -m venv .venv
```

*(On Windows, use `python -m venv .venv` if `python3` is not available.)*

Activate `.venv`:

- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```
- **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
  If PowerShell blocks script execution, run `Set-ExecutionPolicy -Scope Process Bypass` first.

### 3. Install dependencies and verify

```bash
pip install -r requirements.txt
python src/01_raw_call.py
```

`01_raw_call.py` prints a raw JSON response from `llama3.2:3b` including `message`, `done_reason`, token counts, and nanosecond durations.

> **Windows users:** Run `$env:PYTHONUTF8 = "1"` in PowerShell before running scripts with non-ASCII text (such as Hindi in `exp_a_tokens.py`).

## Usage

All scripts in `src/` import sibling modules directly (`client`, `cost`, `sentiment_data`), so run them from inside `src/`:

```bash
cd src
python chat_cli.py
```

### Interactive Chat (`src/chat_cli.py`)

Streams responses token-by-token and prints per-turn prompt tokens, output tokens, time-to-first-token, and throughput (`tok/s`).

- `/temp 0.2` — update sampling temperature mid-session
- `/reset` — clear conversation history
- `/quit` — exit

### Experiments

| Script | Topic | What it measures |
|---|---|---|
| `python 01_raw_call.py` | Raw API | Single non-streaming `/api/chat` JSON payload and nanosecond timings |
| `python exp_a_tokens.py` | Tokens | English vs. Hindi character and token counts (`tiktoken` vs. Llama) |
| `python exp_b_temperature.py` | Temperature | Repeatability at `0.0` vs. diversity at `1.0` |
| `python exp_c_context.py` | Context limit | Silent truncation past `num_ctx` (`2048` and `4096`) |
| `python exp_c2_position.py` | Fact position | Needle recall at `start`, `middle`, and `end` within `4096` tokens |
| `python exp_d_wording.py` | Prompt wording | 10-review sentiment eval across `plain`, `strict`, and `few_shot` prompts |
| `python exp_e_compare.py` | Model comparison | Accuracy, latency, throughput, and hypothetical cost (`1b`, `3b`, `mistral:7b`) |

## Reports

- [`REPORT.md`](REPORT.md) — Benchmark table comparing `llama3.2:1b`, `llama3.2:3b`, and `mistral:7b` on sentiment classification, latency, throughput, and hypothetical hosted cost (`src/cost.py`).
- [`FAILURES.md`](FAILURES.md) — Five failures reproduced twice at `temperature=0` on `llama3.2:3b` across arithmetic, character counting, multi-rule formatting, Hindi word counting, and context truncation.

## Self-Check Questions

1. Why does the prompt token count grow on every turn of a multi-turn chat?
2. What does `temperature` change, and when should you set it to `0`?
3. What happens when input exceeds the model's context window (`num_ctx`)?
4. Why does the same sentence use more tokens in Hindi than in English?
5. Why evaluate prompts across 10+ examples instead of eyeballing one or two?

## Troubleshooting

| Symptom | Fix |
|---|---|
| `Connection refused` on `localhost:11434` | Start the Ollama app or run `ollama serve` in another terminal. |
| `404` or `model not found` | Run `ollama pull <model>` to match the tag in `src/client.py` or `src/exp_e_compare.py`. |
| `ModuleNotFoundError: No module named 'client'` | Run scripts from inside `src/` (`cd src`). |
| `ModuleNotFoundError: No module named 'requests'` | Activate `.venv` in your current terminal session. |
| Out of memory or slow responses | Use `llama3.2:1b`, reduce `num_ctx`, and close memory-heavy apps. |
| Hindi prints as `????` on Windows | Set `$env:PYTHONUTF8 = "1"` in PowerShell before running `exp_a_tokens.py`. |
| First call takes several seconds | Ollama is loading model weights into memory (`load_duration`); later calls are faster. |

## Repository Layout

```text
.
├── FAILURES.md                     # 5 reproducible model failures
├── LICENSE                         # MIT License
├── README.md
├── REPORT.md                       # 3-model benchmark and takeaways
├── plans/
│   └── ai-101-meet-the-models.md   # Step-by-step build guide
├── requirements.txt                # Pinned Python dependencies
└── src/
    ├── 01_raw_call.py              # Raw /api/chat request
    ├── chat_cli.py                 # Streaming terminal chat client
    ├── client.py                   # Reusable Ollama /api/chat wrapper
    ├── cost.py                     # Hypothetical hosted token cost helper
    ├── exp_a_tokens.py             # Experiment A: English vs. Hindi tokens
    ├── exp_b_temperature.py        # Experiment B: temperature 0.0 vs. 1.0
    ├── exp_c_context.py            # Experiment C1: context window truncation
    ├── exp_c2_position.py          # Experiment C2: fact position recall
    ├── exp_d_wording.py            # Experiment D: prompt wording eval
    ├── exp_e_compare.py            # Experiment E: 3-model benchmark
    └── sentiment_data.py           # 10-review dataset and prompt templates
```

## License

Licensed under the [MIT License](LICENSE).
