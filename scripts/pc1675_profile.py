"""Measure which move destinations can affect supplied L1249 reads."""

from collections import Counter, defaultdict
from pathlib import Path
from time import process_time

from cl1466_engine import load_case
from ft1578_runtime import ROOT, awake, pin, read, utc, verify, write
from nj1606_common import replay
from sp1665_search import prefix_case

WORK = ROOT / "generated/prefixclass37_1675"
OUT = ROOT / "results/prefixclass37_1675_20261123"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
ARCHIVE = LANE1 / "results/sealed37_1668_20261123"
TAGS = ("pilot-en-960", "fi0-960", "fi0-960-shuffle")


def checkpoint(name, **fields):
    elapsed = awake() - read(OUT / "START.json")["awake_clock"]
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(14400 - elapsed, 3), **fields)
    write(OUT / f"{name}.json", row)
    return row


def archived(tag, part):
    assert tag in TAGS
    manifest = read(ARCHIVE / "PACKETS.json")
    if part == "answer":
        assert tag in TAGS[:2]
        spec = manifest["answers"][tag.removesuffix("-960")]
    else:
        assert part in {"packet", "root"}
        spec = manifest["inputs"][tag][part if tag in TAGS[:2] or part == "packet" else "root"]
    path = LANE1 / spec["path"]
    verify(spec, path)
    return path


def footprints(case):
    """Collect future glyphs in each live subtree of the fixed-prefix trie."""
    future, known, states = defaultdict(int), defaultdict(dict), {(): 0}
    for cipher, letters in zip(case.ciphertext, case.crib, strict=True):
        glyph_mask = 0
        edges = [tuple(cipher[:t]) for t in range(len(cipher))]
        for edge in edges:
            states.setdefault(edge, len(states))
        for edge, glyph, letter in reversed(list(zip(edges, cipher, letters, strict=True))):
            site = case.readers[letter]
            assert known[edge].setdefault(site, glyph) == glyph
            glyph_mask |= 1 << glyph
            future[edge] |= glyph_mask
    rows = [[] for _ in range(case.a)]
    already = set()
    for cipher, letters in zip(case.ciphertext, case.crib, strict=True):
        for t, letter in enumerate(letters[:-1], 1):
            edge = tuple(cipher[:t])
            if edge not in already:
                rows[letter].append((edge, states[edge], future[edge], known[edge]))
                already.add(edge)
    return rows


def selected_observations(case, q, rows):
    """Trace observed destinations literally for an already valid prefix key."""
    observed = [0] * case.a
    for glyphs, letters in zip(case.ciphertext, case.crib, strict=True):
        needed = Counter(glyphs)
        deck = list(q)
        for t, (x, glyph) in enumerate(zip(letters, glyphs, strict=True)):
            assert deck[case.readers[x]] == glyph
            needed[glyph] -= 1
            if t + 1 == len(letters):
                break
            deck = [deck[(old + 1) % case.n] for old in rows[x]]
            for site, card in enumerate(deck):
                if needed[card] > 0:
                    observed[x] |= 1 << site
    return tuple(observed)


def observation_bounds(case, root, visits):
    fixed, optional = 0, 0
    n = case.n
    for _edge, state, visible, readers in visits:
        offset = (case.a + state) * n
        for site in range(n):
            mask = root["root_domains"][offset + site]
            if site in readers or (mask & ~visible) == 0:
                fixed |= 1 << site
            if site in readers or (mask & visible):
                optional |= 1 << site
    return fixed, optional


def profile(tag):
    packet, root_path, answer = (archived(tag, part) for part in ("packet", "root", "answer"))
    full, truth, root = read(packet), read(answer), read(root_path)
    physical = replay(full, truth, "L1249")
    case = prefix_case(load_case(packet))
    by_letter = footprints(case)
    exact = selected_observations(case, truth["q"], truth["T"])
    supplied = Counter(x for body in case.crib for x in body)
    counts = []
    for x, visits in enumerate(by_letter):
        low, high = observation_bounds(case, root, visits)
        assert not low & ~exact[x] and not exact[x] & ~high
        domains = root["root_domains"][x*case.n:(x+1)*case.n]
        counts.append(dict(letter=x, supplied=supplied[x], prefix_transitions=len(visits),
                           guaranteed=low.bit_count(), possible=high.bit_count(),
                           planted_observed=exact[x].bit_count(),
                           planted_observed_moved=sum(i != j and bool(exact[x] & (1 << i))
                                                      for i, j in enumerate(truth["T"][x])),
                           variable_pull_cells=sum(mask.bit_count() > 1 for mask in domains)))
    return dict(cards=case.n, supplied=sum(supplied.values()), used_rows=sum(bool(v) for v in by_letter),
                full_observed_rows=sum(mask.bit_count() == case.n for mask in exact),
                never_applied_rows=[x for x, v in enumerate(by_letter) if not v],
                rows=counts, physical=physical, pins=list(map(pin, (packet, root_path, answer))))


if __name__ == "__main__":
    start, cpu = awake(), process_time()
    checkpoint("STAGE0_START", status="RUNNING", deadline_awake=read(OUT / "START.json")["awake_clock"] + 1200)
    frozen = read(ARCHIVE / "PROTOCOL.json")
    verify(read(ARCHIVE / "PACKETS.json")["protocol"], ARCHIVE / "PROTOCOL.json")
    cases = {tag: profile(tag) for tag in TAGS[:2]}
    checkpoint("STAGE0", status="SYMMETRY_ABSENT_IN_STOCK", profiles=cases,
               frozen_split=frozen["prior_freeze"], cpu_seconds=process_time()-cpu,
               stage_seconds=awake()-start)
    for tag, row in cases.items():
        print(tag, "used", row["used_rows"], "full", row["full_observed_rows"], "unused", row["never_applied_rows"])
        print([(x["letter"], x["supplied"], x["guaranteed"], x["planted_observed"], x["possible"])
               for x in row["rows"]])
