# Hypothetical hosted-model pricing per 1M tokens (USD).
# Example reference: Gemini 3.5 Flash-Lite ($0.30 / 1M input, $2.50 / 1M output).
# Update from the official pricing page if comparing against a different model.
PRICE_PER_M_INPUT = 0.30
PRICE_PER_M_OUTPUT = 2.50


def hypothetical_cost(prompt_tokens, output_tokens):
    """Calculate what prompt + output tokens would cost at the configured hosted rates."""
    return (prompt_tokens * PRICE_PER_M_INPUT + output_tokens * PRICE_PER_M_OUTPUT) / 1_000_000
