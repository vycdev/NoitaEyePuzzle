"""Generate step 2056 practice sheets with step 2052's Separator law."""

from hashlib import sha256
from random import Random
from unittest.mock import patch

from dr2012_model import CELLS, LENGTHS, SPACE, make_key, replay, shuffle_control, trace, w4_control
from el1774_model import universal_no_double
from ft1578_runtime import ROOT, verify
from ls1748_data import encode
from nj1775_run import parse_body
import oc2052_practice as ordercal
from os2049_practice import geometry, seed as order_seed
from pl1988_model import Sheets
from sz1996_practice import digest
from ws1993_cases import separator_key

BOOKS = {
    "en": (5186, "data/reference_texts/kalevala_english_pg5186.txt"),
    "fi": (13691, "results/near_class_recovery_gate_20261025/generated/sources/pg13691.txt"),
}
SEED_ROOT = "noita-eye-practice/2026-11-29/step2056/9b281a44"


def seed(label):
    return int.from_bytes(sha256(f"{SEED_ROOT}/{label}".encode()).digest()[:8], "big")


class Practice(ordercal.Practice):
    def __init__(self, phase, check, books):
        self.phase = f"{SEED_ROOT}/{phase}"
        self.check = check
        self.frame = geometry()["frame"]
        self.source = Sheets(self.frame, ())
        self.corpora = {}
        for language, spec in books.items():
            path = ROOT / verify(spec)["path"]
            _, plain = parse_body(path.read_text(encoding="utf-8-sig"))
            self.corpora[language] = list(encode(plain, SPACE + 1))

    def separator(self, language, size, tag):
        with patch.object(ordercal, "BOOKS", {lang: book for lang, (book, _) in BOOKS.items()}):
            parent = self.plaintext(language, tag)
        arm = f"SEP{size}"
        encoded = self.deck(arm, parent)
        label = encoded["label"]
        # Recover the generator's accepted key from its two committed draw labels.
        q, rows, sites = separator_key(
            order_seed(f"oc2052-v1/{label}/bank"),
            order_seed(f"oc2052-v1/{label}/move/{encoded['attempt']}"), size,
        )
        assert digest([q, rows, sites]) == encoded["key_sha256"]
        assert universal_no_double(rows[SPACE], SPACE, sites)
        # Unit advance matches 2052. Re-express the same deck in physical slots
        # at a separately drawn nonzero advance for the supplied-advance reader.
        advance = Random(seed(f"{label}/advance")).randrange(1, 83)
        key = make_key(q, advance, sites, rows[SPACE])
        plain, glyphs = parent.pop("plaintext"), encoded["glyphs"]
        assert list(map(len, glyphs)) == LENGTHS and sum(map(len, glyphs)) == CELLS
        assert trace(key, glyphs) == plain
        replay(key, plain, glyphs)
        parent.update(key_draw_label=label, move_rejections=encoded["attempt"])
        return dict(role="plant", glyphs=glyphs, key=key, plain=plain, source=parent)


def control(role, parent, tag, check):
    if role == "W4":
        return w4_control(parent, seed(f"{tag}/W4"), check)
    if role == "shuffle":
        return shuffle_control(parent, seed(f"{tag}/shuffle"))
    assert role == "wrong-deck"
    deck = parent["key"]["physical"][:]
    slots = Random(seed(f"{tag}/swaps")).sample(range(len(deck)), 16)
    swaps = list(zip(slots[::2], slots[1::2], strict=True))
    for a, b in swaps:
        deck[a], deck[b] = deck[b], deck[a]
    return dict(role=role, glyphs=parent["glyphs"],
                key=dict(physical=deck, advance=parent["key"]["advance"]),
                matching=dict(swaps=swaps, unchanged_glyphs=True))
