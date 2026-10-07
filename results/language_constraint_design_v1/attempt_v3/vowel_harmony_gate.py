BACK = set("aou")
FRONT = set("\u00e4\u00f6y")
NEUTRAL = set("ei")

def simple_finnish_word_ok(word: str) -> bool:
    w = word.lower()
    vowels = set(w) & (BACK | FRONT | NEUTRAL)
    return not (vowels & BACK and vowels & FRONT)

POSITIVE = ("talo", "talossa", "ty\u00f6", "ty\u00f6ss\u00e4", "retki", "vesi")
NEGATIVE = ("tal\u00f6ss\u00e4", "ty\u00f6ss\u00e4a", "kylassa", "k\u00e4la")
