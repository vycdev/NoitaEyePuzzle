"""Run the frozen practice gate and its single conditional Noita Eye score."""

import argparse
from collections import Counter
from itertools import product

from vd1852_setup import (DEPTHS, FRAME, GEO, LANGS, LAWS, N, OUT, Sources, check,
                         checkpoint, digest, framing, git, orders, pin, practice_deck,
                         read, stage0, write)
from vd1852_stat import CollisionScan, trie_pairs

ALPHA = 0.01
TRIALS = dict(dev_ordered=12, dev_random=24, reference=60, fresh_ordered=10)
FRESH_RANDOM = 20
PASS = dict(ordered_flags=8, planted_rank_one=7, random_flags_max=1)
CODE = [f"scripts/vd1852_{name}.py" for name in ("setup", "stat", "sources", "run")]
INHERITED = [
    "scripts/cz1759_sources.py", "scripts/cz1760_packets.py", "scripts/eg1279_generator.py",
    "scripts/el1774_model.py", "scripts/en1840_measure.py", "scripts/fd1847_setup.py",
    "scripts/fm1577_common.py", "scripts/ls1748_data.py", "scripts/nj1775_model.py",
    "scripts/rr1769_measure.py", "scripts/tq1283_common.py", "scripts/wd1259_model.py",
]


def tail(observed, reference):
    exceed = sum(value >= observed for value in reference)
    return (1 + exceed) / (1 + len(reference))


def leaders(scores, archived, count=5):
    flat = scores.ravel()
    inds = sorted(range(len(flat)), key=lambda n: (-int(flat[n]), n))[:count]
    result = []
    for index in inds:
        order, advance = divmod(index, N-1)
        result.append(dict(order=order, m=advance+1, collisions=int(flat[index]),
                           convention=archived[order]["convention"]))
    return result


def score_packet(scan, packet, options, meta, *, audit=False):
    results = {}
    for depth in options:
        scores = scan.scan(packet, depth)
        maximum = int(scores.max())
        order, advance = meta["order"], meta["advance"]
        planted = (None if order is None else int(scores[order, advance-1]))
        results[depth] = dict(maximum=maximum, planted_score=planted,
                              planted_rank=(None if planted is None else 1 + int((scores > planted).sum())),
                              max_ties=int((scores == maximum).sum()),
                              audit_cells=scan.audit(packet, depth, scores) if audit else 0)
    return results


def draw_and_score(source, scan, menu, frame, phase, lang, index, law, depths, *,
                   ordered, unique=False, audit=False):
    check()
    label = f"{phase}/{lang}/{law}/{index}"
    text, provenance = source.packet(label, lang, index, unique=unique)
    packet, meta = practice_deck(text, label, law, frame, menu, ordered=ordered)
    result = score_packet(scan, packet, depths, meta, audit=audit)
    # Book identity and packet/key hashes suffice for calibration; keep detailed fresh spans.
    stored = provenance if unique else {name: provenance[name] for name in ("book", "plaintext_sha256")}
    return dict(tag=label, language=lang, index=index, **meta, source=stored, score=result)


def development():
    checkpoint("stage1_start")
    framing_receipt = read(OUT / "STAGE0.json")
    assert not framing_receipt["exact_duplicate"]
    frame = framing_receipt["framing"]
    _, menu, inverse = orders()
    scan = CollisionScan(inverse, frame["opening_pairs"])
    sources = Sources(frame)
    dev = {kind: [] for kind in ("ordered", "random")}
    for kind in dev:
        for lang, law, index in product(LANGS, LAWS, range(TRIALS[f"dev_{kind}"])):
            dev[kind].append(draw_and_score(sources, scan, menu, frame, f"dev_{kind}", lang,
                                           index, law, DEPTHS, ordered=(kind == "ordered"),
                                           audit=(lang, law, index) == ("en", "L1249", 0)))
    selection = {}
    for k in DEPTHS:
        ref = [row["score"][k]["maximum"] for row in dev["random"]]
        cells = {}
        for law, lang in product(LAWS, LANGS):
            subset = [r["score"][k] for r in dev["ordered"] if (r["language"], r["law"]) == (lang, law)]
            flags = [tail(s["maximum"], ref) <= ALPHA for s in subset]
            first = [s["planted_rank"] == 1 for s in subset]
            cells[f"{law}/{lang}"] = dict(flags=sum(flags), rank_one=sum(first),
                                         both=sum(a and b for a, b in zip(flags, first)))
        narrow = [cell for key, cell in cells.items() if not key.startswith("W6/")]
        joint = [c["both"] for c in narrow]
        first = [c["rank_one"] for c in narrow]
        selection[k] = dict(cells=cells, null_range=[min(ref), max(ref)],
                            objective=[min(joint), sum(joint), min(first), sum(first), -k])
    chosen = max(DEPTHS, key=lambda k: selection[k]["objective"])
    write("DEVELOPMENT.json", dict(selected_k=chosen, per_k=selection,
                                  physical_roundtrip_glyphs=1027*sum(map(len, dev.values())),
                                  records=dev))
    checkpoint("stage1_k_selected", k=chosen, selection=selection[chosen])
    refs = []
    for lang, law, index in product(LANGS, LAWS, range(TRIALS["reference"])):
        refs.append(draw_and_score(sources, scan, menu, frame, "reference", lang,
                                   index, law, (chosen,), ordered=False))
    maxima = [r["score"][chosen]["maximum"] for r in refs]
    omitted = trie_pairs(frame["opening_pairs"], chosen, (1, 2)).shape[1]
    assert len(maxima) >= 200
    threshold = next(n for n in range(max(maxima)+2) if tail(n, maxima) <= ALPHA)
    write("REFERENCE.json", dict(k=chosen, alpha=ALPHA, inclusive_tail=True,
                                 flag_min_collisions=threshold, maxima=maxima,
                                 histogram=Counter(maxima), record_count=len(refs),
                                 physical_roundtrip_glyphs=1027*len(refs), records=refs))
    checkpoint("stage1_development_complete", k=chosen, references=len(maxima), threshold=threshold,
               primary_pairs=scan.pairs[(chosen, ())].shape[1], omission_pairs=omitted)


def freeze(fresh_specs):
    checkpoint("stage1_freeze_start")
    development = read(OUT / "DEVELOPMENT.json")
    reference = read(OUT / "REFERENCE.json")
    assert development["selected_k"] == reference["k"]
    assert {s["language"] for s in fresh_specs} == set(LANGS)
    for spec in fresh_specs:
        assert spec["raw"] == pin(spec["raw"]["path"])
    write("PROTOCOL.json", dict(
        k=reference["k"], alpha=ALPHA, references=reference["record_count"],
        flag_min_collisions=reference["flag_min_collisions"], pass_bars=PASS,
        pilot_ordered_per_language_law=TRIALS["fresh_ordered"],
        pilot_random_per_language=FRESH_RANDOM, pilot_random_law_cycle=LAWS,
        pilot_books=fresh_specs, books_selected_without_pilot=True,
        ranks="Competition rank 1 + number of hypotheses with strictly more collisions; "
              "every order has an exact reversal alias with m replaced by 83-m. Raw score leaders "
              "are ordered by score descending, then archived order ID and m ascending.",
        statistic="Maximum pooled within-message pair collisions of x=(q[glyph]-m*t) mod 83 "
                  "over 720 archived geometric orders and m=1..82. Count each pair of ancestor and "
                  "descendant opening-trie nodes once even if multiple messages share it. "
                  "The shorter prefix is a path, so any retained earlier node can pair with each "
                  "of its distinct later descendants.",
        selection="Among K=8,12,16,24,32 maximize lexicographically: minimum then total narrow-cell "
                  "counts with both rank one and flag; minimum then total narrow-cell rank-one counts; "
                  "prefer shorter K on ties. Choose only on development, then calibrate on disjoint "
                  "reference seed labels without recalibrating K.",
        distribution="All synthetic sources use the 1274 P-style 1774/1775 opening tree with normalized "
                     "Gutenberg prose from the middle half. No imposed body copies or closing field. "
                     "Each deck gets the same 27-reader non-adjacent layout law and independent uniform "
                     "m=1..82. Site, reader and move coordinates are conjugated by m. Ordered decks "
                     "choose a uniform geometric order; random decks choose an independent uniform permutation.",
        source_draw_schedule="Sort selected books within language by catalog ID. Use index mod book count, "
                             "seeds given by SHA-256 of VALUEDECK1852/<phase>/<lang>/<law>/<index>/<purpose>. "
                             "Phase is dev_ordered, dev_random, reference, fresh_ordered or fresh_random. "
                             "The text purpose is text/<attempt>; reject duplicate 136-token fragments "
                             "within or across fresh cases before playing decks. Other purposes are "
                             "advance, reset, bank and moves.",
        test_tail="(1 + reference maxima >= score) / (1 + reference count), inclusive ties, flag at <= .01. "
                  "References pool equal counts by law and language. All 59,040 hypotheses are included "
                  "in every maximum.",
        eye="One gated primary scan, plus an opening omission maximum dropping zero-based clocks 1 and 2 "
            "without changing the clock of any other glyph. Omission maximum is descriptive. "
            "Both use the same K, order menu and advances. No puzzle plaintext fit.",
        timing=dict(awake_cap_seconds=9000, workers=1),
        pins=[pin(p) for p in [*CODE, *INHERITED, GEO, FRAME,
                              *(OUT / n for n in ("START.json", "STAGE0.json", "DEVELOPMENT.json",
                                                 "REFERENCE.json", "SOURCES.json"))]],
    ))
    checkpoint("stage1_frozen_settings_written", k=reference["k"], threshold=reference["flag_min_collisions"])


def confirmed(revision):
    head = git("rev-parse", revision).decode().strip()
    git("merge-base", "--is-ancestor", head, "HEAD")
    git("fetch", "--no-tags", "origin", "main")
    git("merge-base", "--is-ancestor", head, "FETCH_HEAD")
    path = OUT / "PROTOCOL.json"
    assert path.read_bytes() == git("show", f"{head}:{path}")
    frozen = read(path)
    for record in frozen["pins"]:
        assert record == pin(record["path"], head), record
    assert frozen["pass_bars"] == PASS
    return head, frozen


def pilot(revision):
    checkpoint("stage2_start", freeze=revision)
    head, frozen = confirmed(revision)
    assert not (OUT / "PILOT.json").exists()
    frame = read(OUT / "STAGE0.json")["framing"]
    _, menu, inverse = orders()
    scan = CollisionScan(inverse, frame["opening_pairs"])
    depth = frozen["k"]
    source = Sources(frame, frozen["pilot_books"])
    maxima = read(OUT / "REFERENCE.json")["maxima"]
    records = []
    for lang in LANGS:
        for law, index in product(LAWS, range(TRIALS["fresh_ordered"])):
            records.append(draw_and_score(source, scan, menu, frame, "fresh_ordered", lang, index,
                                          law, (depth,), ordered=True, unique=True,
                                          audit=(index == 0 and law == "L1249")))
        for index in range(FRESH_RANDOM):
            law = LAWS[index % len(LAWS)]
            records.append(draw_and_score(source, scan, menu, frame, "fresh_random", lang, index,
                                          law, (depth,), ordered=False, unique=True,
                                          audit=(index == 0)))
    summaries = {}
    for row in records:
        metric = row["score"][depth]
        row["tail"] = tail(metric["maximum"], maxima)
        row["flag"] = row["tail"] <= ALPHA
        assert row["flag"] == (metric["maximum"] >= frozen["flag_min_collisions"])
        arm = row["law"] if row["order"] is not None else "random"
        key = f"{arm}/{row['language']}"
        summary = summaries.setdefault(key, dict(n=0, flags=0, rank_one=0, both=0))
        summary["n"] += 1
        summary["flags"] += row["flag"]
        summary["rank_one"] += metric["planted_rank"] == 1
        summary["both"] += row["flag"] and metric["planted_rank"] == 1
    assert all(summaries[f"{law}/{lang}"]["n"] == TRIALS["fresh_ordered"]
               for lang, law in product(LANGS, LAWS))
    assert all(summaries[f"random/{lang}"]["n"] == FRESH_RANDOM for lang in LANGS)
    assert len({r["source"]["plaintext_sha256"] for r in records}) == len(records)
    assert len(source.used_fragments) == len(records) * 14
    passed = all(summaries[f"{law}/{lang}"]["flags"] >= PASS["ordered_flags"]
                 and summaries[f"{law}/{lang}"]["rank_one"] >= PASS["planted_rank_one"]
                 for lang, law in product(LANGS, ("L1249", "W4"))) and all(
                     summaries[f"random/{lang}"]["flags"] <= PASS["random_flags_max"] for lang in LANGS)
    write("PILOT.json", dict(freeze=head, k=depth, passes=passed, summary=summaries,
                             eye_score_opened=False, roundtrip_glyphs=sum(row["replayed"] for row in records),
                             distinct_fragments=len(source.used_fragments), fragments_by_book=source.intervals,
                             fragment_hash_pool_sha256=digest(sorted(source.used_fragments)), records=records))
    checkpoint("stage2_complete", passes=passed, k=depth, summaries=summaries, eye_scores=0)
    if not passed:
        checkpoint("stage3_skipped", reason="mandatory_fresh_power_or_random_control_bar", eye_scores=0)


def eye(revision):
    checkpoint("stage3_start", freeze=revision)
    head, frozen = confirmed(revision)
    fresh = read(OUT / "PILOT.json")
    assert fresh["passes"] and fresh["freeze"] == head and fresh["k"] == frozen["k"]
    with (OUT / "EYE_OPENED.json").open("x") as marker:
        marker.write(head + "\n")
    packet, frame = framing()
    assert frame == read(OUT / "STAGE0.json")["framing"]
    archived, _, inverse = orders()
    scan = CollisionScan(inverse, frame["opening_pairs"])
    depth = frozen["k"]
    scores = scan.scan(packet, depth)
    maximum = int(scores.max())
    omission = scan.scan(packet, depth, (1, 2))
    maxima = read(OUT / "REFERENCE.json")["maxima"]
    p = tail(maximum, maxima)
    top = leaders(scores, archived)
    implied_sites = []
    if p <= ALPHA:
        for hypothesis in top:
            if hypothesis["collisions"] != maximum:
                break
            advance = hypothesis["m"]
            q = inverse[hypothesis["order"]]
            by_message = [[(int(q[glyph]) - advance*t) % N for t, glyph in enumerate(row[:depth])]
                          for row in packet]
            split = {g: (int(q[g]) - 2*advance) % N for g in (48, 49)}
            separation = (split[49] - split[48]) % N
            implied_sites.append(dict(order=hypothesis["order"], m=advance, by_message=by_message,
                                      body_2=split, distinct=separation != 0,
                                      nonadjacent_in_advance_units=separation not in (advance, N-advance)))
    write("EYE.json", dict(freeze=head, k=depth, opened_count=1, maximum=maximum,
                           inclusive_tail=p, exceedances=sum(v >= maximum for v in maxima),
                           flag=p <= ALPHA, top_five=top, ties_at_maximum=int((scores == maximum).sum()),
                           omission=dict(zero_based_positions=[1, 2], maximum=int(omission.max())),
                           implied_reader_sites_under_untouched_card_assumption=implied_sites))
    checkpoint("stage3_complete", maximum=maximum, tail=p, flag=p <= ALPHA,
               omission_max=int(omission.max()), eye_scores=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "development", "freeze", "pilot", "eye"))
    parser.add_argument("revision", nargs="?")
    args = parser.parse_args()
    if args.stage == "stage0":
        stage0()
    elif args.stage == "development":
        development()
    elif args.stage == "freeze":
        freeze(read(OUT / "SOURCES.json")["selected"])
    elif args.stage == "pilot":
        pilot(args.revision)
    else:
        eye(args.revision)


if __name__ == "__main__":
    main()
