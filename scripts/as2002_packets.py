"""Prepare Separator pattern packets using an opening length for each message."""
from jl1966_cases import hide


def packet(ciphertext, plaintext, lengths, *, n=83, width=16, reader_count=27):
    prefixes = []
    for glyphs, letters, k in zip(ciphertext, plaintext, lengths, strict=True):
        if not 0 <= k <= len(letters) == len(glyphs):
            raise ValueError("Invalid per-message crib length")
        prefixes.append(letters[:k])
    return hide(dict(n=n, width=width, reader_count=reader_count,
                     ciphertext=ciphertext, prefixes=prefixes))


def reshape(existing, plaintext, lengths):
    return packet(existing["ciphertext"], plaintext, lengths, n=existing["n"],
                  width=existing["width"], reader_count=existing["reader_count"])


def crib_vector(ciphertext, long, short):
    # Body starts after the longest opening genuinely shared with another row.
    def body_length(i):
        row = ciphertext[i]
        shared = 0
        for j, other in enumerate(ciphertext):
            if j == i:
                continue
            length = next((t for t, (a, b) in enumerate(zip(row, other)) if a != b),
                          min(len(row), len(other)))
            shared = max(shared, length)
        return len(row) - shared

    count = len(ciphertext)
    index = max(range(count), key=body_length)
    lengths = [short] * count
    lengths[index] = len(ciphertext[index]) if long == "whole" else long
    return lengths, index
