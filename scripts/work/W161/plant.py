"""Draw paired registered packets and put the edit answers in a separate file."""

import random
import time
from collections import Counter

from design import (ARMS, BOUNDARY, BODY_WIDTH, CORPORA, DESIGN_SEED, EXCESSES,
                    HERE161, NOTE, RESULTS, SITES, SOURCE_SEED, STARTS, TYPES, WARM, WORK,
                    SourceDraws, apply, chart, draw_carrier, no_doubles, observed,
                    operations, read_book, record, save, substitute, tagged, utc)


def sample_sites(tracks, kind, alphabet, rng):
    sites = list(SITES) * 2
    rng.shuffle(sites)
    if kind != "deletion":
        return sites

    choices = [[j for j, site in enumerate(sites)
                if no_doubles(tagged(substitute(tract["text"], (site, kind, None))))]
               for tract in tracks]
    for row in choices:
        rng.shuffle(row)
    owners = {}

    def assign(tract, seen):
        for slot in choices[tract]:
            if slot in seen:
                continue
            seen.add(slot)
            if slot not in owners or assign(owners[slot], seen):
                owners[slot] = tract
                return True
        return False

    if not all(assign(tract, set()) for tract in range(len(tracks))):
        raise RuntimeError("exhausted balanced deletion site matching")
    return [next(sites[j] for j, tract in owners.items() if tract == i)
            for i in range(len(tracks))]


def edit_draw(text, kind, site, rng, alphabet):
    if kind == "deletion":
        change = None
    elif kind == "substitution":
        change = rng.choice([letter for letter in alphabet if letter != text[BOUNDARY + site]])
    else:
        change = rng.choice(alphabet)
    return site, kind, change


def choose_edits(text, kind, site, rng, alphabet, rejects):
    if kind == "none":
        return []
    singles = {substitute(text, (at, operation, letter))
               for at in SITES for operation, letter, _ in operations(text[BOUNDARY + at], alphabet)}
    for _ in range(10_000):
        if kind == "two_edits":
            edits = [edit_draw(text, rng.choice(TYPES), at, rng, alphabet)
                     for at in sorted(rng.sample(SITES, 2))]
        else:
            edits = [edit_draw(text, kind, site, rng, alphabet)]
        changed = apply(text, edits)
        if kind == "two_edits" and (changed == text or changed in singles):
            rejects[kind, "reducible"] += 1
        elif not no_doubles(tagged(changed)):
            rejects[kind, "double"] += 1
        else:
            return edits
    raise RuntimeError(f"exhausted draw cap for {kind}")


def carriers(a, c, starts, q, rng):
    lengths = [start - WARM for start in starts]
    a_front = draw_carrier(lengths[0], q, a[0], True, rng)
    a_tail = draw_carrier(16 - lengths[0], q, a[-1], False, rng)
    for _ in range(10_000):
        c_front = draw_carrier(lengths[2], q, c[0], True, rng)
        c_tail = draw_carrier(16 - lengths[2], q, c[-1], False, rng)
        if (all(x != y for x, y in zip(reversed(a_front), reversed(c_front)))
                and all(x != y for x, y in zip(a_tail, c_tail))):
            return (a_front, a_tail), (c_front, c_tail)
    raise RuntimeError("exhausted nonmatching carrier draw cap")


def make_cases(source, language, density, alphabet, sites, rng, rejects):
    intact = source["text"]
    a_chart = chart(alphabet, rng)
    shared = chart(alphabet, rng)
    while shared == a_chart:
        shared = chart(alphabet, rng)
    clean_a = [a_chart[kind] for kind in tagged(intact)]
    clean_c = [shared[kind] for kind in tagged(intact)]
    starts = (*STARTS[density], 12)
    q = len(shared)
    (a_front, a_tail), (c_front, c_tail) = carriers(clean_a, clean_c, starts, q, rng)
    b_front = draw_carrier(starts[1] - WARM, q, clean_c[0], True, rng)
    b_tail = draw_carrier(18 - len(b_front), q, clean_c[-1], False, rng)
    a, c = a_front + clean_a + a_tail, c_front + clean_c + c_tail
    charts = [[[letter, tag, glyph] for (letter, tag), glyph in table.items()]
              for table in (a_chart, shared)]
    for arm in ARMS:
        edits = choose_edits(intact, arm, sites.get(arm), rng, alphabet, rejects)
        changed = apply(intact, edits)
        clean_b = [shared[kind] for kind in tagged(changed)]
        use_tail = b_tail[:BODY_WIDTH - len(b_front) - len(clean_b)]
        b = b_front + clean_b + use_tail
        assert all(len(body) == BODY_WIDTH and no_doubles(body) for body in (a, b, c))
        packet = {"starts": starts, "alphabet": alphabet, "intact": intact,
                  "observed": observed((a, b, c), starts)}
        answer = {"source": source, "language": language, "density": density, "arm": arm,
                  "edits": edits, "charts": charts, "bodies": [a, b, c],
                  "carriers": [[a_front, a_tail], [b_front, use_tail], [c_front, c_tail]]}
        yield packet, answer


def main():
    utc_begin, clock = utc(), time.perf_counter()
    rng, source_rng = random.Random(DESIGN_SEED), random.Random(SOURCE_SEED)
    sources, draws, rejects, cases = {}, {}, Counter(), []
    for language in CORPORA:
        book, alphabet = read_book(language, sources)
        draw = SourceDraws(book, source_rng)
        for density, eligible in EXCESSES.items():
            def admit(_, types):
                if BOUNDARY - WARM - len(set(types[WARM:BOUNDARY])) not in eligible:
                    return "repeat_excess"
                if not no_doubles(types):
                    return "clean_double"
                return None

            tracks = [draw.draw(density, admit) for _ in range(8)]
            sites = {kind: sample_sites(tracks, kind, alphabet, rng) for kind in TYPES}
            for i, tract in enumerate(tracks):
                choose = {kind: positions[i] for kind, positions in sites.items()}
                cases.extend(make_cases(tract, language, density, alphabet, choose, rng, rejects))
        draws[language] = draw.receipt()
    assert len(cases) == 160
    rng.shuffle(cases)
    packets, truth = {}, {}
    for index, (packet, answer) in enumerate(cases, 1):
        ident = f"W161-{index:03}"
        packets[ident], truth[ident] = packet, answer
    manifest = {
        "packets": save(WORK / "packets.json", packets, compact=True),
        "edit_manifest": save(WORK / "edits.json", truth, compact=True),
        "corpora": sources, "source_draw": draws, "source_seed": SOURCE_SEED,
        "design_seed": DESIGN_SEED,
        "rejected_edit_draws": {" ".join(pair): count for pair, count in sorted(rejects.items())},
        "protocol_before_generation": record(NOTE),
        "code": [record(HERE161 / f"{name}.py") for name in ("design", "plant", "score")]
        + [record(HERE161.parent / name) for name in
           ("W137/common.py", "W137/generate.py", "W137/plaintext.py",
            "W137/source_certificates.py", "W099/model.py")],
        "start_utc": utc_begin, "end_utc": utc(), "seconds": time.perf_counter() - clock,
    }
    save(RESULTS / "inputs.json", manifest)
    print({"cases": len(cases), "seconds": manifest["seconds"], "draws": draws})


if __name__ == "__main__":
    main()
