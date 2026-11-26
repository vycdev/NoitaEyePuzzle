"""Compare the actual directed-entry search with a literal small-deck key set."""

from itertools import permutations, product
from random import Random
import signal
from unittest.mock import patch

import ch1704_native
import sh1723_read_compat
import sp1710_search
import wr1784_rule
import ws1846_search
from cl1466_engine import LayoutCase
from ft1578_runtime import awake
from rr1702_solver import timed_out
from ws1846_inputs import WORK
from ws1846_search import EntryBounds, distance, search

ASSETS = WORK / "assets"


def forward(text, reset, rows, sites):
    """Independent scratch-deck emit, rotate, then rearrange."""
    deck = list(reset)
    result = []
    for letter in text:
        result.append(deck[sites[letter]])
        rotated = deck[1:] + deck[:1]
        deck = [rotated[s] for s in rows[letter]]
    return result


def literal_decode(case, reset, rows):
    result = []
    for glyphs, supplied in zip(case.ciphertext, case.crib, strict=True):
        deck = list(reset)
        body = []
        for glyph, need in zip(glyphs, supplied, strict=True):
            choices = [x for x, site in enumerate(case.readers) if deck[site] == glyph]
            if not choices or (need is not None and need != choices[0]):
                break
            letter = choices[0]
            body.append(letter)
            rotated = deck[1:] + deck[:1]
            deck = [rotated[s] for s in rows[letter]]
        if len(body) != len(glyphs):
            return None
        result.append(body)
    return result


def test(end):
    def certify(case, key):
        text = key["plaintext"]
        assert [forward(row, key["q"], key["T"], case.sites) for row in text] == case.ciphertext
        assert literal_decode(case, key["q"], key["T"]) == text

    rng = Random(1846)
    n, a, sites = 6, 3, [0, 2, 4]
    ident = tuple(range(n))
    bank = [row for row in permutations(ident) if distance([row], [ident]) <= 4]
    reset = [2, 3, 5, 1, 4, 0]
    planted = [ident, (1, 0, 5, 3, 4, 2), (0, 5, 2, 3, 4, 1)]
    proposal = dict(q=reset[::-1], T=[ident, (1, 0, 2, 3, 4, 5), ident])
    # Four fixed reset entries leave two reset permutations while both mutable
    # move rows span the full width-four law.
    names = {i: reset[i] for i in range(4)}
    bodies = [([row] + [rng.randrange(a) for _ in range(11)])[:6] for row in range(a)]
    ciphertext = [forward(body, reset, planted, sites) for body in bodies]
    resets = [q for q in permutations(ident) if all(q[i] == g for i, g in names.items())]
    universe = len(resets) * len(bank) ** 2
    summaries = []
    signal.signal(signal.SIGALRM, timed_out)
    sh1723_read_compat.install()

    class LargeTopBounds(EntryBounds):
        def __init__(self, pool, rows, largest):
            super().__init__(pool, rows, 100 if largest >= 0 else largest)

    with wr1784_rule.exact(), patch.object(sp1710_search, "checked", certify), patch.object(
        ch1704_native, "NATIVE_LIBRARY", ASSETS / "sound-root.dylib"
    ):
        native = ch1704_native.NativeRoot(WORK / "toy.native")
        for cut in (1, 5):
            crib = [body[:cut] + [None] * (len(body) - cut) for body in bodies]
            case = LayoutCase(n, a, names, {0: list(ident)}, ciphertext, crib, "-", "-", sites)
            expected = {(q, (ident, r, s)) for q, r, s in product(resets, bank, bank)
                        if literal_decode(case, q, (ident, r, s)) is not None}
            assert (tuple(reset), tuple(planted)) in expected
            root = native.propagate(case, proposal["T"], (), 6)
            assert root and root["root_consistent"]
            radius_rows = []
            for radius in (3, 4, 8, None):
                found = set()
                # Call the production search, with a single isolated bound.
                # The block clauses are loaded by a test-only wrapper.
                from sp1710_search import PrefixReplay

                class BlockedReader(PrefixReplay):
                    def __init__(self, *args, **kwargs):
                        super().__init__(*args, **kwargs)
                        for q, rows in found:
                            key = {"q": q, "T": rows}
                            pushes = [[0] * n for _ in rows]
                            for push, row in zip(pushes, rows, strict=True):
                                for target, old in enumerate(row):
                                    push[(old + 1) % n] = target
                            self.pool.block(key, pushes)

                while True:
                    state = {}

                    def publish(row):
                        state.update(row)

                    rounds = ((radius, 2),)
                    with (patch.object(sp1710_search, "PrefixReplay", BlockedReader),
                          patch.object(ws1846_search, "EntryBounds", LargeTopBounds)):
                        search(case, root, proposal, end, ASSETS / "deadline.dylib", publish,
                               rounds=rounds)
                    if not state["key"]:
                        assert (state["global_unsat"] or (radius is not None and
                                state["maximum_proved_radius"] == radius)), state
                        break
                    key = state["key"]
                    decoded = tuple(key["q"]), tuple(map(tuple, key["T"]))
                    assert decoded not in found
                    found.add(decoded)

                wanted = {key for key in expected
                          if radius is None or distance(key[1], proposal["T"]) <= radius}
                assert found == wanted, (cut, radius, len(wanted), len(found))
                radius_rows.append(dict(radius=radius, exact_keys=len(found)))
            summaries.append(dict(known=cut * len(crib), literal_tuples=universe,
                                  scope_counts=radius_rows))
    return dict(status="PASSED", cards=n, alphabet=a, messages=len(bodies), comparisons=summaries)
