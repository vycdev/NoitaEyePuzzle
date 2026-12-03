"""Replay W066 with closed-form clock offsets and physical-row input."""

import json
import string

CORE = string.ascii_uppercase + "ÅÄÖ "
SYMBOLS = CORE + "".join(sorted(set(map(chr, range(32, 127))) - set(CORE)))[:53]


def physical_panels(path):
    messages = json.loads(path.read_text(encoding="utf-8"))["messages"]
    panels = {}
    for name, message in messages.items():
        rows = message["rows"]
        assert len(rows) % 2 == 0
        glyphs = []
        for top, bottom in zip(rows[::2], rows[1::2]):
            assert len(top) - len(bottom) in (0, 1)
            for left in range(0, len(top), 3):
                up = (top[left], top[left + 1], bottom[left])
                glyphs.append(int("".join(map(str, up)), 5))
                if left + 2 < len(top):
                    down = (bottom[left + 2], bottom[left + 1], top[left + 2])
                    glyphs.append(int("".join(map(str, down)), 5))
        assert 3 * len(glyphs) == sum(map(len, rows))
        assert glyphs == message["values"]
        panels[name] = glyphs
    return panels


def mixed_chart(keyword, chart):
    ranks = {SYMBOLS.index(letter): keyword.index(letter) for letter in set(keyword)}
    return [chart[i] for i in sorted(range(83), key=lambda i: ranks.get(i, len(keyword) + i))]


def prefix(schedule, t, phase=0):
    whole_cycles, leftover = divmod(t + phase, len(schedule))
    return whole_cycles * sum(schedule) + sum(schedule[:leftover]) - sum(schedule[:phase])


def encode(text, keyword, schedule, chart):
    glyphs = mixed_chart(keyword, chart)
    return [glyphs[(SYMBOLS.index(letter) + prefix(schedule, t)) % 83]
            for t, letter in enumerate(text)]
