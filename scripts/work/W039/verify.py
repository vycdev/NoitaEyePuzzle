"""Encode W039 plaintext from completed space-separated runs."""

from string import ascii_uppercase


def encode(text, primer, feedback, chart):
    letters = ascii_uppercase + "ÅÄÖ"
    alphabet = letters + " " + "".join(
        chr(codepoint) for codepoint in range(33, 127)
        if chr(codepoint) not in ascii_uppercase
    )[:53]
    shift = letters.index(primer)
    glyphs = []
    runs = text.split(" ")
    for run in runs[:-1]:
        glyphs.extend(chart[(alphabet.index(char) + shift) % 83] for char in run + " ")
        candidates = [char for char in run if char in letters]
        if candidates:
            selected = candidates[0] if feedback == "initial" else candidates[-1]
            shift = letters.index(selected)
    glyphs.extend(chart[(alphabet.index(char) + shift) % 83] for char in runs[-1])
    return glyphs
