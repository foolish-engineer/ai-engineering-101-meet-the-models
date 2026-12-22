# Experiment Report: Model Comparison

Measured on the 10-review sentiment eval (`PROMPTS["strict"]` in `src/sentiment_data.py`, `temperature=0`, `seed=1`, `num_predict=30`) using `src/exp_e_compare.py`, with hypothetical hosted pricing from `src/cost.py` (`$0.30` / 1M input tokens, `$2.50` / 1M output tokens — Gemini 3.5 Flash-Lite rates).

| model | accuracy | prompt tokens | output tokens | avg seconds | tokens/sec | hypothetical cost |
|---|---|---|---|---|---|---|
| llama3.2:1b | 10/10 | 599 | 20 | 0.07 | 113.5 | $0.000230 |
| llama3.2:3b | 10/10 | 599 | 30 | 0.14 | 59.2 | $0.000255 |
| mistral:7b | 10/10 | 463 | 50 | 0.38 | 24.3 | $0.000264 |

## Takeaways

1. **What changed between the models, and by how much:** All three models scored `10/10`. `llama3.2:1b` was fastest (`0.07s` avg, `113.5 tok/s`) with the fewest output tokens (`20`), roughly `2x` faster than `llama3.2:3b` (`0.14s`, `59.2 tok/s`, `30` output tokens) and `5.4x` faster than `mistral:7b` (`0.38s`, `24.3 tok/s`, `50` output tokens). Interestingly, `mistral:7b` used `22.7%` fewer prompt tokens (`463` vs `599`), yet its higher output token count made its hypothetical cost slightly highest (`$0.000264` vs `$0.000255` and `$0.000230`).
2. **Is the faster setting good enough for this task:** Yes—for straightforward binary sentiment classification with strict one-word output formatting, `llama3.2:1b` matched both larger models at `10/10` accuracy while running more than `5x` faster than `mistral:7b`.
3. **Cost for 10,000 requests at the hypothetical price:** Scaling the 10-request batch by `1,000x` gives **`$0.23`** (`$0.2297`) for `llama3.2:1b`, **`$0.25`** (`$0.2547`) for `llama3.2:3b`, and **`$0.26`** (`$0.2639`) for `mistral:7b`.
4. **What I learned from each experiment:**
   - **Tokens:** Non-English scripts like Hindi fragment into far more tokens per character than English, and exact token counts vary by model/chat template (`463` on `mistral:7b` vs `599` on Llama 3.2 for the exact same prompts).
   - **Temperature:** `0.0` produces repeatable outputs (5/5 identical replies), whereas `1.0` introduces noticeable variety across runs.
   - **Context:** Exceeding `num_ctx` causes silent prompt truncation (`prompt_eval_count` capped at `1026` for `num_ctx=2048` and `2050` for `num_ctx=4096`) and confident wrong answers without raising an error.
   - **Prompt wording:** Adding strict formatting instructions turned a `9/10` score (due to a verbose `unparseable` reply under `plain`) into `10/10` under `strict` and `few_shot`.
5. **What I'd test next:** Evaluate all three models (`1b`, `3b`, and `mistral:7b`) on a harder 20-review set with sarcasm, mixed sentiment, and Hinglish to see where accuracy separates the 7B model from the 1B and 3B models.
