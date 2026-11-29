"""Audit the frozen reader's existing space-site screen on synthetic sheets."""

from hashlib import sha256
from itertools import combinations, pairwise, permutations
from math import gcd
from random import Random
import subprocess
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/sitescreen_2066_20261129"
WORK = OUT / "generated"
READER = ROOT / "results/deckready_2012_20261128"
REACH = ROOT / "results/readerreach_2056_20261129"
DEV = ROOT / "results/movelazy_2063_20261129"
BINARY = WORK / "co2012-v1"
SOURCE = ROOT / "scripts/dr2012_v1.cpp"
TAGS = ("en-size08", "fi-size10", "en-size12", "fi-size14")

environment(WORK / "tmp")
with patch("ft1578_runtime.environment", lambda _: None):
    import dr2012_run as archived
from dr2012_model import CELLS, LENGTHS, N, SPACE, replay, split, support
from rr2056_sheets import Practice, seed
from sz1996_practice import digest


def check():
    start = read(OUT / "START.json")
    if awake() >= start["start_awake"] + start["hard_awake_s"] - 180:
        raise TimeoutError("Measured awake deadline reached its closeout reserve")


def wire(case, seed_value, budget, deadline, known=False):
    key = case["key"]
    rows = [[-1 if known else 0, key["advance"], seed_value, budget, deadline], key["physical"]]
    rows.extend([len(body), *body] for body in case["glyphs"])
    if known:
        rows.extend([key["sites"], key["row"]])
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def native(name, case, known=False):
    check()
    incoming = WORK / f"{name}.in"
    incoming.write_text(wire(case, 0, 0, awake() + 30, known))
    command = [str(BINARY), *(str(WORK / f"{lang}.lm") for lang in ("en", "fi"))]
    result = subprocess.run(command, input=incoming.read_text(), text=True, capture_output=True,
                            check=True, timeout=30)
    output = WORK / f"{name}.out"
    output.write_text(result.stdout)
    transcript = dict(input=pin(incoming), output=pin(output))
    if known:
        summary, tokens = result.stdout.splitlines()
        assert summary.split()[:2] == ["decode", str(CELLS)]
        decoded = split(list(map(int, tokens.split())), case["glyphs"])
        assert decoded == case["plain"]
        return dict(transcript, correct=CELLS, lengths=replay(case["key"], decoded, case["glyphs"]))
    stat, exact, coverage = archived.unpack(output, case["key"]["advance"])
    assert not exact and coverage is None and stat["proposals"] == stat["epochs"] == 0
    return dict(transcript, **stat)


def prelude(deck, advance, glyphs, readers):
    """Mirror the frozen ordering using greedy path packing after mandatory sites."""
    cards = len(deck)
    inverse_advance = pow(advance, -1, cards)
    reset_sites = {glyph: (slot * inverse_advance) % cards for slot, glyph in enumerate(deck)}
    straight = [[(reset_sites[glyph] - i) % cards for i, glyph in enumerate(body)]
                for body in glyphs]
    surviving = []
    for space in range(cards):
        required = {space}
        for body in straight:
            for site in body:
                required.add(site)
                if site == space:
                    break
        if len(required) > readers or any((site + 1) % cards in required for site in required):
            continue
        chosen = required.copy()
        for offset in range(2, cards - 1):
            site = (space + offset) % cards
            if (site - 1) % cards not in chosen and (site + 1) % cards not in chosen:
                chosen.add(site)
        if len(chosen) >= readers:
            surviving.append((-len(required), space))
    return [site for _, site in sorted(surviving)]


def emit(deck, move, space, sites):
    state = deck[:]
    glyphs = []
    for site in sites:
        glyphs.append(state[site])
        state = state[1:] + state[:1]
        if site == space:
            state = [state[p] for p in move]
    return glyphs


def tiny_moves(cards):
    for size in (2, 3):
        for chosen in combinations(range(cards), size):
            for order in permutations(chosen[1:]):
                ring = (chosen[0], *order)
                move = list(range(cards))
                for vertex, after in zip(ring, ring[1:] + ring[:1], strict=True):
                    move[vertex] = after
                yield move


def brute_sites(reset, glyphs, banks, moves):
    supported = []
    cards = len(reset)
    for space in range(cards):
        for move in moves:
            required = {space}
            for body in glyphs:
                state = reset[:]
                for glyph in body:
                    site = state.index(glyph)
                    required.add(site)
                    state = state[1:] + state[:1]
                    if site == space:
                        state = [state[p] for p in move]
            illegal = next(p for p, site in enumerate(move) if (site + 1) % cards == space)
            if any(required <= bank and illegal not in bank for bank in banks):
                supported.append(space)
                break
    return supported


def toys():
    rng = Random(2066)
    results = []
    for cards in list(range(13, 18)) * 3:
        check()
        readers = 4 + rng.randrange(2)
        banks = [frozenset(sites) for sites in combinations(range(cards), readers)
                 if all((p + 1) % cards not in sites for p in sites)]
        reset = rng.sample(range(cards), cards)
        advance = rng.choice([a for a in range(1, cards) if gcd(a, cards) == 1])
        physical = [None] * cards
        for p, g in enumerate(reset):
            physical[p * advance % cards] = g
        bank = sorted(rng.choice(banks))
        space = rng.choice(bank)
        moves = list(tiny_moves(cards))
        legal = [move for move in moves if all((move[site] + 1) % cards != space for site in bank)]
        move = rng.choice(legal)
        prefix = rng.choices(bank, k=2)
        glyphs = [emit(reset, move, space, prefix + rng.choices(bank, k=9)) for _ in range(3)]
        assert all(a != b for body in glyphs for a, b in pairwise(body))
        ranked = prelude(physical, advance, glyphs, readers)
        full = brute_sites(reset, glyphs, banks, moves)
        assert space in full and set(full) <= set(ranked)
        results.append(dict(cards=cards, readers=readers, advance=advance, planted_site=space,
                            moves_per_site=len(moves), screened_sites=ranked, brute_force_sites=full))
    return results


def reach_reconstruction():
    plan = read(REACH / "FREEZE.json")
    sealed = read(REACH / "STAGE2_SEAL.json")["cases"]
    report = read(REACH / "STAGE2.json")["rows"]
    old_start = read(REACH / "START.json")["start_awake"]
    practice = Practice("fresh", check, plan["books"])
    practice.source.known_fragments.update(plan["prior_source_fragments"])
    result = {}
    for tag, language, size in plan["plant_cases"]:
        case = practice.separator(language, size, tag)
        worker_seed = seed(f"fresh/search/{tag}")
        packet = sealed[tag]
        text = wire(case, worker_seed, plan["specifications"]["cpu_budget_s"], old_start + 12600 - 180)
        assert worker_seed == packet["search_seed"]
        assert digest(case) == packet["answer_sha256"] and digest(case["glyphs"]) == packet["glyph_sha256"]
        assert len(text) == packet["input"]["bytes"]
        assert sha256(text.encode()).hexdigest() == packet["input"]["sha256"]
        ranked = prelude(case["key"]["physical"], case["key"]["advance"], case["glyphs"], SPACE + 1)
        assert ranked == report[tag]["prelude_spaces"]
        fields = {k: report[tag][k] for k in ("read", "correct_chars", "cpu_s", "replayed_bodies")}
        result[tag] = dict(fields, size=size, sealed_input=packet["input"], candidate_sites=ranked,
                           planted_site_rank=ranked.index(case["key"]["sites"][SPACE]) + 1)
    return result


def main():
    check()
    free = free_disk()
    freeze = read(READER / "FREEZE.json")
    source = verify(next(item for item in freeze["source_pins"] if item["path"] == str(SOURCE.relative_to(ROOT))))
    subprocess.run([*freeze["build"], str(SOURCE), "-o", str(BINARY)], check=True, timeout=60)
    binary = verify(freeze["executable"], BINARY)
    with patch.object(archived, "OLD", WORK), patch.object(archived, "check", check):
        models = archived.rebuild_models()
    for language, model in models.items():
        verify(freeze["models"][language], ROOT / model["path"])

    pins = {item["path"]: item for item in read(DEV / "RETAINED.json")["primary"]}
    dev = {}
    for tag in TAGS:
        folder = DEV / "generated/baseline" / tag
        packet_pin, answer_pin = [verify(pins[str((folder / f"{t}.json").relative_to(ROOT))])
                                  for t in ("packet", "answer")]
        packet, case = (read(ROOT / spec["path"]) for spec in (packet_pin, answer_pin))
        key = case["key"]
        assert packet["deck"] == key["physical"] and packet["glyphs"] == case["glyphs"]
        assert packet["space"] == key["sites"][SPACE] and replay(key, case["plain"], case["glyphs"]) == LENGTHS
        ran = native(tag, case)
        ranked = prelude(key["physical"], key["advance"], case["glyphs"], SPACE + 1)
        assert ranked == ran["prelude_spaces"]
        dev[tag] = dict(ran, packet=packet_pin, answer=answer_pin, size=support(key),
                        planted_site_rank=ranked.index(key["sites"][SPACE]) + 1)
        if tag == TAGS[0]:
            known = native(f"{tag}-known-key", case, known=True)

    toy = toys()
    previous = reach_reconstruction()
    check()
    elapsed = awake() - read(OUT / "START.json")["start_awake"]
    write(OUT / "STAGE0.json", dict(status="EXACT_REPEAT_STOP", utc=utc(), awake_s=round(elapsed, 3),
                                  free_bytes=free, source=source, binary=binary, models=models,
                                  known_key=known, toy_checks=toy, dev_prelude_only=dev,
                                  archived_2056=previous, new_recovery_runs=0))
    print(f"Stage 0 complete at {elapsed:.3f} awake seconds. Exact repeat verified.", flush=True)


if __name__ == "__main__":
    main()
