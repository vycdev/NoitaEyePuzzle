import itertools
import json
from pathlib import Path

ALPHABET = "AB"
MAX_LENGTH = 10


def encode(text):
    table = {ch: i for i, ch in enumerate(ALPHABET)}
    next_code = len(table)
    if not text:
        return []
    phrase = text[0]
    output = []
    for ch in text[1:]:
        extended = phrase + ch
        if extended in table:
            phrase = extended
        else:
            output.append(table[phrase])
            table[extended] = next_code
            next_code += 1
            phrase = ch
    output.append(table[phrase])
    return output


def decode(codes):
    table = {i: ch for i, ch in enumerate(ALPHABET)}
    next_code = len(table)
    if not codes:
        return ""
    if codes[0] not in table:
        raise ValueError("first code is not an initial symbol")
    previous = table[codes[0]]
    output = [previous]
    for code in codes[1:]:
        if code in table:
            phrase = table[code]
        elif code == next_code:
            phrase = previous + previous[0]
        else:
            raise ValueError("code exceeds the next available dictionary index")
        output.append(phrase)
        table[next_code] = previous + phrase[0]
        next_code += 1
        previous = phrase
    return "".join(output)


def has_repeated_pair(codes):
    pairs = list(zip(codes, codes[1:]))
    return len(pairs) != len(set(pairs))


cases = 0
for length in range(MAX_LENGTH + 1):
    for chars in itertools.product(ALPHABET, repeat=length):
        text = "".join(chars)
        codes = encode(text)
        assert decode(codes) == text, (text, codes)
        assert not has_repeated_pair(codes), (text, codes)
        cases += 1

# Decoder-valid but noncanonical stream: it repeats (0,1), and the permissive
# decoder creates a duplicate phrase entry while decoding it to ABAB.
malformed = [0, 1, 0, 1]
malformed_text = decode(malformed)
assert malformed_text == "ABAB", malformed_text
assert has_repeated_pair(malformed), malformed

print(json.dumps({
    "canonical_generated_cases": cases,
    "alphabet": ALPHABET,
    "max_plaintext_length": MAX_LENGTH,
    "canonical_pair_repeats": 0,
    "decoder_valid_noncanonical_codes": malformed,
    "decoder_valid_noncanonical_plaintext": malformed_text,
    "noncanonical_pair_repeat": [0, 1],
}, sort_keys=True))
