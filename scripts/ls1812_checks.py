"""Finite exhaustive and full-size soundness checks for suffix windows."""

from itertools import permutations
from random import Random

from ds1484_packets import encrypt
from el1774_model import IDENTITY, proposal
from ft1578_runtime import awake, pin, read
from lw1780_layout import physical
from nj1606_common import LENGTHS, mask
from nj1775_model import bank
from rg1797_rows import CAP
from se1731_panel import checked
from ls1812_rows import RowList, build
from ls1812_run import OUT, ROOT, WORK, begin, checkpoint, remaining
from ls1812_windows import pushes, trace
from wr1784_rule import bans, row_legal

OLD = ROOT / "results/w4low_1796_20261125"
FLOOR = ROOT / "results/sealw4na2_1791_20261125"
NONADJ = ROOT / "results/sealw4na720_1801_20261126"
LIBRARY = WORK / "assets/rows.dylib"


def independent(packet, key):
    """Check reads with a separate emit, rotate, and pull implementation."""
    texts = []
    for glyphs, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
        deck = list(key["q"])
        decoded = []
        for glyph, known in zip(glyphs, crib, strict=True):
            hits = [x for x, site in enumerate(packet["sites"]) if deck[site] == glyph]
            if not hits or (known is not None and hits[0] != known):
                break
            x = hits[0]
            decoded.append(x)
            rotated = deck[1:] + deck[:1]
            deck = [rotated[src] for src in key["T"][x]]
        texts.append(decoded)
    return texts


def complete(packet, text):
    return all(len(row) == len(body) for row, body in zip(text, packet["crib"], strict=True))


def tiny(native):
    rng = Random(18120001)
    checks = legal = learned = comparisons = 0
    for n in (3, 4, 5):
        sites = [0, n - 1]
        identity = tuple(range(n))
        all_q = list(permutations(range(n)))
        for trial in range(8):
            actual = [identity, rng.choice(all_q)]
            if sum(i != x for i, x in enumerate(actual[1])) > 4:
                actual[1] = identity
            text = [rng.choices(range(2), k=5 + trial % 3) for _ in range(1 + trial % 3)]
            cipher = encrypt(text, rng.choice(all_q), actual, sites)
            if trial % 4 == 0:
                cipher[0][-1] = (cipher[0][-1] + 1) % n
            crib = []
            for body in text:
                cut = rng.randrange(len(body))
                crib.append(body[:cut] + [None] * (len(body) - cut))
            packet = dict(n=n, a=2, sites=sites, crib=crib, ciphertext=cipher)
            moves = [row for row in all_q if row_legal(row, 1, sites, n, bans(crib, cipher, 2)[1])]
            models, windows = [], set()
            for row in moves:
                routes = pushes([identity, row])
                for q in all_q:
                    key = dict(q=q, T=[identity, row])
                    expected = independent(packet, key)
                    texts, failures = trace(packet, key)
                    assert expected == texts
                    assert complete(packet, texts) == (not failures)
                    for window in failures:
                        assert window.rejects(q, routes)
                    windows.update(failures)
                    if not failures:
                        models.append((q, row, routes))
                    checks += 1
            for window in windows:
                assert all(not window.rejects(q, routes) for q, _, routes in models)
            values, detail = native.list(packet, actual, 1)
            assert detail["status"] == "COMPLETE"
            assert set(map(tuple, values)) == {row for _, row, _ in models}
            learned += len(windows)
            legal += len(models)
            comparisons += len(windows) * len(models)
    return dict(decks=24, legal_keys=legal, tested_keys=checks, distinct_windows=learned,
                soundness_comparisons=comparisons, native_exhaustive_lists=24)


def practice_control(i, cuts):
    rng = Random(18120100 + i)
    sites = list(bank("floor" if i % 2 == 0 else "no-adjacent", 18120300 + i))
    last = len(sites) - 1
    text = [rng.choices(range(last), k=cut) + [last] + rng.choices(range(len(sites)), k=length-cut-1)
            for cut, length in zip(cuts, LENGTHS, strict=True)]
    key = dict(q=rng.sample(range(83), 83), T=[proposal("W4", x, rng) for x in range(len(sites))],
               plaintext=text)
    packet = mask(dict(n=83, a=len(sites), sites=sites, names=[], moves=[[0, IDENTITY]],
                       lm="-", source_model="-", crib=text,
                       ciphertext=encrypt(text, key["q"], key["T"], sites)), cuts)
    return packet, key, rng


def full_size():
    lengths = {600: read(OLD / "OPENED_PROTOCOL.json")["cuts"],
               720: read(FLOOR / "FLOOR_PROTOCOL.json")["cuts"]}
    rows = []
    for i in range(30):
        assert remaining() > 0
        supplied = 600 if i % 4 < 2 else 720
        packet, truth, rng = practice_control(i, lengths[supplied])
        assert physical(packet, truth, frozen_law=False)["messages"] == 9
        assert trace(packet, truth) == (truth["plaintext"], [])
        truth_routes = pushes(truth["T"])
        windows, suffix, hidden = 0, 0, 0
        for attempt in range(12):
            row = len(truth["T"]) - 1 if attempt < 8 else rng.randrange(1, len(truth["T"]))
            moves = truth["T"].copy()
            moves[row] = proposal("W4", row, rng)
            candidate = {"q": truth["q"], "T": moves}
            texts, cuts = trace(packet, candidate)
            assert texts == independent(packet, candidate)
            assert all(not window.rejects(truth["q"], truth_routes) for window in cuts)
            windows += len(cuts)
            suffix += sum(packet["crib"][w.message][w.end] is None for w in cuts)
            hidden += sum(len(row) - limit for row, limit in zip(texts, lengths[supplied])
                          if len(row) > limit)
        assert suffix > 0, i
        rows.append(dict(deck=i, layout="floor" if i % 2 == 0 else "non-adjacent",
                         supplied=supplied, windows=windows, suffix_windows=suffix,
                         forced_hidden_letters=hidden))
    return rows


def former_missing(directory, tag):
    if directory == NONADJ:
        return read(directory / f"ORACLE_{tag}.json")["absent_from_all_menus"]
    if directory == FLOOR:
        return read(ROOT / "results/rowgen_1797_20261126/REACH.json")["historical_cases"][tag]["absent_rows"]
    data = read(directory / f"ORACLE_{tag}.json")
    return data.get("menu", data)["absent_from_all_menus"]


def reach(native, packet, truth, rows, targets, seconds):
    details = {}
    for x in targets:
        if remaining() < 5:
            raise TimeoutError("Stage clock exhausted in row reach")
        options, result = native.list(packet, rows, x, seconds=min(seconds, remaining() - 3))
        counts = sum(line.count(x) for line in packet["crib"])
        details[x] = result | dict(planted_listed=options is not None and truth["T"][x] in options,
                                   supplied_occurrences=counts,
                                   suffix_occurrences=sum(line.count(x) for line in truth["plaintext"]) - counts)
    return dict(rows=details, listed=sum(r["planted_listed"] for r in details.values()),
                completed=sum(r["status"] == "COMPLETE" for r in details.values()), list_cap=CAP)


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin(1)
    build(LIBRARY)
    native = RowList(LIBRARY)
    finite = tiny(native)
    checkpoint("SMALL_DECKS", status="PASS", **finite)
    sound = full_size()
    checkpoint("SOUNDNESS", status="PASS", planted_cuts=0, decks=30, controls=sound,
               suffix_windows=sum(row["suffix_windows"] for row in sound),
               total_windows=sum(row["windows"] for row in sound))
    spec = read(OLD / "OPENED_PACKETS.json")
    tag = "opened-en0"
    packet = read(checked(spec["packets"][tag]))
    truth = read(checked(spec["answers"][tag]))
    targets = former_missing(OLD, tag)
    assert len(targets) == 9
    oracle = reach(native, packet, truth, truth["T"], targets, 45)
    checkpoint("REACH", status="COMPLETE", prior_prefix_listed=5, missing=len(targets),
               held="All other planted rows. No reset names supplied.", **oracle)
    assert remaining() > 0
    checkpoint("STAGE1", status="PASS", finite=pin(OUT / "SMALL_DECKS.json"),
               soundness=pin(OUT / "SOUNDNESS.json"), reach=pin(OUT / "REACH.json"),
               native=pin(LIBRARY), end_awake=awake())
