"""Synthetic control for the runic group/rank branch-count rule."""

# Declared toy Elder-Futhark-sized table; the ordering is illustrative only.
ROWS = [list("abcdefgh"), list("ijklmnop"), list("qrstuvwx")]

if len(ROWS) != 3 or any(len(row) != 8 for row in ROWS):
    raise RuntimeError("toy alphabet must contain three rows of eight")
if len(set(ch for row in ROWS for ch in row)) != 24:
    raise RuntimeError("toy alphabet symbols must be unique")

# Proposed drawing convention: left branches = 1-based row, right branches =
# 1-based position. Source supports the coordinates; this side choice is a
# declared toy convention, not a universal historical claim.
def encode(letter):
    for group, row in enumerate(ROWS, 1):
        if letter in row:
            return group, row.index(letter) + 1
    raise ValueError(letter)

def decode(left_branches, right_branches):
    if not 1 <= left_branches <= 3 or not 1 <= right_branches <= 8:
        raise ValueError("coordinate out of range")
    return ROWS[left_branches - 1][right_branches - 1]

for letter in (ch for row in ROWS for ch in row):
    if decode(*encode(letter)) != letter:
        raise RuntimeError("roundtrip failure")

letter = ROWS[1][3]
pair = encode(letter)
perturbed = pair[0], pair[1] + 1
if decode(*perturbed) == letter:
    raise RuntimeError("negative control failed to change decoded rune")
print({"status": "PASS", "alphabet_size": 24, "roundtrips": 24,
       "negative_control": {"symbol": letter, "coordinate": pair,
                            "perturbed": perturbed,
                            "different_output": decode(*perturbed)}})
