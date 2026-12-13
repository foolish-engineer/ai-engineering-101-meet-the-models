# AI 101: Meet the Models

A hands-on introduction to how Large Language Models behave from the outside—measuring tokens, latency, temperature, context limits, and prompt wording using a local model via [Ollama](https://ollama.com).

Full step-by-step instructions and starter code live in [`plans/ai-101-meet-the-models.md`](plans/ai-101-meet-the-models.md).

## Prerequisites

- **Python** 3.10 or higher
- **Git**
- **[Ollama](https://ollama.com/download)** (runs local models over a REST API at `http://localhost:11434`)
- **Hardware:** 8 GB RAM (no GPU required; use `llama3.2:1b` if `llama3.2:3b` is slow)

## Setup

### 1. Install Ollama and pull models

Download Ollama from [ollama.com/download](https://ollama.com/download), then pull the models used in the experiments:

```bash
ollama pull llama3.2:3b
ollama pull llama3.2:1b
```

Verify Ollama is running:

```bash
ollama run llama3.2:3b "Explain what a token is in one sentence."
```

You can also open `http://localhost:11434` in a browser; it should return `Ollama is running`.

### 2. Clone and create a virtual environment

```bash
git clone https://github.com/foolish-engineer/ai-engineering-101-meet-the-models.git
cd ai-engineering-101-meet-the-models
python3 -m venv .venv
```

*(On Windows, use `python -m venv .venv` if `python3` is not available.)*

Activate the virtual environment:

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

With `(.venv)` active:

```bash
pip install -r requirements.txt
python src/01_raw_call.py
```

If setup succeeded, `01_raw_call.py` prints a JSON response from `llama3.2:3b` containing `message`, `done_reason`, token counts, and nanosecond timings.

> **Windows users:** Run `$env:PYTHONUTF8 = "1"` in PowerShell before running scripts that print non-ASCII text (such as Hindi in Experiment A).

## Curriculum & Experiments

Follow [`plans/ai-101-meet-the-models.md`](plans/ai-101-meet-the-models.md) step by step, verifying each checkpoint before moving on:

| Steps | Module / Deliverable | Focus |
|---|---|---|
| 1–3 | `src/01_raw_call.py`, `NOTES.md` | Local setup and raw `/api/chat` response fields |
| 4–5 | `src/client.py`, `src/cost.py`, `src/chat_cli.py` | Reusable client, cost estimation, streaming CLI chat |
| 6 | `src/exp_a_tokens.py` | Tokenization across English, Hindi, and `tiktoken` |
| 7 | `src/exp_b_temperature.py` | Output variance at `temperature=0.0` vs. `1.0` |
| 8 | `src/exp_c_context.py`, `src/exp_c2_position.py` | Context window (`num_ctx`) truncation and fact position (start, middle, end) |
| 9 | `src/sentiment_data.py`, `src/exp_d_wording.py` | Prompt wording accuracy and formatting eval |
| 10 | `FAILURES.md` | Five reproducible model failures |
| 11–12 | `src/exp_e_compare.py`, `REPORT.md` | Model comparison (`1b` vs. `3b`) on accuracy, latency, and cost |

From Step 4 onward, scripts import `client` directly, so run them from inside `src/`:

```bash
cd src
python chat_cli.py
```

## Repository Layout

```text
.
├── LICENSE                         # MIT License
├── README.md
├── plans/
│   └── ai-101-meet-the-models.md   # Step-by-step build guide
├── requirements.txt                # Pinned Python dependencies
└── src/
    └── 01_raw_call.py              # Raw Ollama /api/chat example
```

Additional scripts (`client.py`, `chat_cli.py`, `exp_*.py`) and markdown reports (`NOTES.md`, `FAILURES.md`, `REPORT.md`) are added as you progress through the guide.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `Connection refused` on `localhost:11434` | Start the Ollama app or run `ollama serve` in a separate terminal. |
| `404` or `model not found` | Pull the exact model tag with `ollama pull <model>` or update `DEFAULT_MODEL` in `src/client.py`. |
| `ModuleNotFoundError: No module named 'client'` | Run scripts from the `src/` directory (`cd src`). |
| `ModuleNotFoundError: No module named 'requests'` | Ensure `.venv` is activated in your current shell. |
| High memory usage or slow responses | Switch to `llama3.2:1b`, lower `num_ctx`, and close background apps. |
| First request takes several seconds | Ollama is loading the model into memory (`load_duration`); subsequent calls are faster. |

## License

This project is licensed under the [MIT License](LICENSE).
