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
    "strict": (
        "Classify the sentiment of the review as POSITIVE or NEGATIVE. "
        "Reply with exactly one word and nothing else.\n\nReview: {text}"
    ),
    "few_shot": (
        "Classify the sentiment of the review as POSITIVE or NEGATIVE. "
        "Reply with exactly one word and nothing else.\n\n"
        "Review: Fast service, very happy.\nAnswer: POSITIVE\n\n"
        "Review: The item broke on day one.\nAnswer: NEGATIVE\n\n"
        "Review: {text}\nAnswer:"
    ),
}


def parse(output):
    """Extract 'positive', 'negative', or 'unparseable' from raw model output."""
    low = output.lower()
    pos, neg = "positive" in low, "negative" in low
    if pos and not neg:
        return "positive"
    if neg and not pos:
        return "negative"
    return "unparseable"
