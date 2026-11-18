"""Frozen language scoring and selection for synthetic puzzle certificates."""
from collections import Counter
from pathlib import Path

import numpy as np

from cn1420_stages import FLOOR, MARGIN, applyrule
from lb1394_common import select_r2
from sc1409_replay_io import text_hash

RULES = ("C1", "R2", "R0_guarded")
ALPHABET = 27


class Model:
    def __init__(self, case):
        self.hidden = [[i for i, x in enumerate(crib) if x is None] for crib in case.crib]
        self.tables = {order: np.memmap(path, mode="r", dtype="<f8")
                       for order, path in ((4, case.lm), (5, case.source_model))}
        self.offsets = {order: [sum(ALPHABET**j for j in range(1, min(order, i + 1)))
                                for i in range(max(map(len, case.crib)))] for order in self.tables}
        self.language = Path(case.lm).stem.removeprefix("lm_")

    def terms(self, line, order):
        modulus = ALPHABET**order
        code = 0
        table = self.tables[order]
        values = []
        for offset, letter in zip(self.offsets[order], line):
            code = (code * ALPHABET + letter) % modulus
            values.append(float(table[offset + code]))
        return values

    def score(self, text, order=5):
        total, count = 0.0, 0
        for line, hidden in zip(text, self.hidden, strict=True):
            values = self.terms(line, order)
            for i in hidden:
                total += values[i]
                count += 1
        return total / max(1, count)

    def worst(self, text):
        means = []
        for line, hidden in zip(text, self.hidden, strict=True):
            if hidden:
                values = self.terms(line, 4)
                means.append(float(np.asarray(values)[hidden].mean()))
        return min(means, default=0.0)

    def surprise_order(self, text):
        scores = []
        for message, (line, hidden) in enumerate(zip(text, self.hidden, strict=True)):
            terms = self.terms(line, 5)
            scores.extend((terms[i], message, i) for i in hidden)
        return [(message, i) for _, message, i in sorted(scores)]


def select(model, records, thresholds):
    """Keep the historical encounter order for ties in the unmodified C1 rules."""
    rows = []
    strings = []
    for row in records:
        text = row["witness"]["plaintext"]
        strings.append(bytes(x for body in text for x in body))
        rows.append(dict(sha256=text_hash(text), old4=model.score(text, 4), S=model.score(text)))
    if not rows:
        return dict.fromkeys(RULES), rows
    texts = np.array([list(line) for line in strings], dtype=np.uint8)
    old4 = [r["old4"] for r in rows]
    s5 = [r["S"] for r in rows]
    r2 = applyrule("R2", texts, s5, old4)
    r0 = applyrule("R0", texts, s5, old4)
    top = sorted(range(len(rows)), key=lambda index: (-s5[index], index))[:20]
    assert (None if r2 is None else rows[r2]) == select_r2([(rows[i], strings[i]) for i in top])
    if r0 is not None:
        row = rows[r0]
        quality = model.worst(records[r0]["witness"]["plaintext"])
        floor = thresholds[model.language]
        row.update(worst_message=quality, worst_message_floor=floor)
        if quality < floor:
            r0 = None
    indices = {"C1": r2 if r2 is not None else r0, "R2": r2, "R0_guarded": r0}
    return indices, rows
