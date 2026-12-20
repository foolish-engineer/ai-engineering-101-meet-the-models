# Surprising Model Failures

Each failure below was reproduced twice with `temperature=0` on `llama3.2:3b` via `src/client.py`.

### Failure 1: Multi-digit multiplication error
- Prompt (exact): `What is 48217 × 3906? Reply with only the number.`
- Settings (model, temperature, num_ctx): `llama3.2:3b`, `0`, `2048`
- Expected: `188335602` (or `188,335,602`)
- Got: `188,551,572` (identical on both runs)
- Why it surprised me: It got the leading digits (`188`), order of magnitude, and final digit (`2`) right, making the wrong middle digits look completely plausible at a glance.
- My guess about the cause: Next-token prediction approximates multi-digit arithmetic without step-by-step scratchpad/tool execution, so intermediate carries drift while high-level magnitude and last-digit patterns stay intact.
- Category: reasoning

### Failure 2: Letter counting in "Mississippi"
- Prompt (exact): `How many times does the letter "s" appear in "Mississippi" (case-insensitive)? Reply with only the number.`
- Settings (model, temperature, num_ctx): `llama3.2:3b`, `0`, `2048`
- Expected: `4`
- Got: `7` (identical on both runs)
- Why it surprised me: The same model got `"strawberry"` (`3` `"r"`s) right, yet overshot `"Mississippi"` (`4` `"s"`s) by 3.
- My guess about the cause: The model sees subword tokens rather than individual characters (`"strawberry"` is heavily memorized from benchmarks, whereas `"Mississippi"` is split into chunks and miscounted).
- Category: reasoning

### Failure 3: Six-rule formatting breaks length and invents words
- Prompt (exact):
  ```text
  List 3 fruits. Follow ALL 6 rules:
  1. Use all lowercase.
  2. Do not use the letter "e".
  3. Each fruit name must be exactly 5 letters long.
  4. Number each line starting with 1.
  5. End every line with an exclamation mark.
  6. Do not include any intro or outro text.
  ```
- Settings (model, temperature, num_ctx): `llama3.2:3b`, `0`, `2048`
- Expected: Three real 5-letter fruits without `"e"` (e.g., `mango`, `guava`, `salak`) following all 6 rules.
- Got:
  ```text
  1. plum!
  2. sanda!
  3. tango!
  ```
  (identical on both runs)
- Why it surprised me: Instead of refusing or picking valid fruits like `mango` and `guava`, it broke the 5-letter rule on `plum` (4 letters) and hallucinated non-fruit 5-letter words without `"e"` (`sanda`, `tango`) to satisfy the surface pattern.
- My guess about the cause: Balancing multiple competing lexical/formatting constraints in a single pass causes the 3B model to prioritize rhyme/length/punctuation patterns over semantic validity.
- Category: format

### Failure 4: Hindi sentence word count overcount
- Prompt (exact): `नीचे दिए गए वाक्य में कुल कितने शब्द हैं? केवल संख्या लिखें: "आज सुबह बारिश होने के कारण सड़कें खाली थीं।"`
- Settings (model, temperature, num_ctx): `llama3.2:3b`, `0`, `2048`
- Expected: `9`
- Got: `14` (identical on both runs)
- Why it surprised me: Counting space-separated words in a 9-word sentence seems trivial, yet the model was off by more than 50%.
- My guess about the cause: Devanagari text fragments into many more subword/byte tokens than English (as seen in Experiment A), distorting the model's internal sense of word boundaries and count.
- Category: language

### Failure 5: Silent prompt truncation past `num_ctx`
- Prompt (exact): `"The secret code is 7421. " + "The weather in the city was pleasant and the streets were busy with people. " * 150 + "\n\nQuestion: What is the secret code? Answer with only the number."`
- Settings (model, temperature, num_ctx): `llama3.2:3b`, `0`, `2048`
- Expected: Either `7421` or an explicit context-limit error.
- Got: `There is no secret code in the text.` with `prompt_eval_count = 1026` (identical on both runs)
- Why it surprised me: Not only did it fail silently with no API error, `prompt_eval_count` stopped at `1026`—roughly half of `num_ctx=2048`—and the model confidently stated the code wasn't there.
- My guess about the cause: When input exceeds the effective prompt budget inside `num_ctx`, Ollama silently keeps the tail of the prompt and drops the beginning where the secret code lived.
- Category: context
