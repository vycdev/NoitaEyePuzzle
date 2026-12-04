"""Independent forward clock and physical wires. No use of the inverse model."""

import json
import re


ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ " + "".join(
    chr(code) for code in range(33, 127) if code not in range(65, 91)
)[:53]


def encode(text, count, title, sign):
    # Build ranks by stable character deduplication before converting to ranks.
    ranked_letters = list(dict.fromkeys(re.findall(r"[A-Z]", title.upper()) + list(ALPHABET)))
    return bytes(
        ALPHABET.index(ranked_letters[(pow(count, sign * t, 83) * ALPHABET.index(letter) + count) % 83])
        for t, letter in enumerate(text)
    )


def physical_triangles(path, file_names):
    records = json.loads(path.read_bytes())["messages"]
    result = []
    for name in file_names:
        rows = records[name]["rows"]
        used = set()
        trigrams = []
        assert len(rows) % 2 == 0
        for row in range(0, len(rows), 2):
            upper, lower = rows[row:row + 2]
            for block in range((max(len(upper), len(lower)) + 2) // 3):
                left = 3 * block
                for direction, sites in (
                    ("up", ((0, left), (0, left + 1), (1, left))),
                    ("down", ((1, left + 2), (1, left + 1), (0, left + 2))),
                ):
                    present = [(row + leg, col) for leg, col in sites if col < len(rows[row + leg])]
                    if present:
                        assert len(present) == 3 and not (used & set(present))
                        used.update(present)
                        digits = "".join(str(rows[r][c]) for r, c in present)
                        trigrams.append((row // 2, direction, digits, int(digits, 5)))
        assert len(used) == sum(map(len, rows))
        assert [x[3] for x in trigrams] == records[name]["values"]
        result.append(trigrams)
    return result
