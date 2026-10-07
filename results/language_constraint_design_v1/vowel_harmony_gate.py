BACK = set("aou")
FRONT = set("??y")
NEUTRAL = set("ei")

def simple_finnish_word_ok(word: str) -> bool:
    w = word.lower()
    vowels = set(w) & (BACK | FRONT | NEUTRAL)
    return not (vowels & BACK and vowels & FRONT)

# Fixed tiny examples: simple words only; compounds are outside this predicate.
POSITIVE = ("talo", "talossa", "ty?", "ty?ss?", "retki", "vesi")
NEGATIVE = ("tal?ss?", "ty?ss?a", "kylassa", "k?ly")
