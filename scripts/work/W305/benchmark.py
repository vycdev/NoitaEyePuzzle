"""Prepare and score W305. The score command opens only disclosures and training."""

import argparse
from itertools import permutations
from math import fsum
import time

from common import (
    ALPHABET, DOMAINS, LENGTHS, NAME_NONE, NOTE, OFFSET, OUT, ROOT, TALES, TOL, VERSE, WIDTH,
    TicketCap, dump, file, load, pack, phase, pin, stream, utc,
)
from packets import WindowDraws, bodies, disclose, encode_source, hidden_names, historical
from score import Tetragrams, tables_for
from match import scheduled_groups
from exposure import choose, dp
from decoys import book_runes
from experiment import read_tales, split_chapters


def prepare():
    begun = time.monotonic()
    OUT.mkdir(exist_ok=False)
    protocol = OUT / "protocol.md"
    protocol.write_text((ROOT / NOTE).read_text(encoding="utf-8"), encoding="utf-8")
    inputs = [TALES, VERSE, "data/raw/manifest.json", "data/reference_texts/kalevala_manifest.json",
              "scripts/work/W268/experiment.py", "scripts/work/W268/metrics.py",
              "scripts/work/W089/paired.py", "scripts/work/W089/decoys.py",
              "scripts/work/W028/hidden_cuts.py"]
    inputs.extend(f"scripts/work/W144/{name}.py"
                  for name in ("packets", "score", "match", "exposure", "verify", "template"))
    inputs.extend(f"scripts/work/W305/{name}.py" for name in ("common", "benchmark", "replay"))
    from packets import RETOOL
    dump(OUT / "freeze.json", dict(utc=utc(), files=[pin(ROOT / path) for path in inputs + list(RETOOL)],
                                   protocol=pin(protocol)))
    runes, _ = book_runes("FI")
    anthology, _ = read_tales()
    parts = {
        "prose": split_chapters(anthology)["eval"],
        "verse": [(i, 0, text) for i, text in enumerate(runes, 1) if i >= 26],
    }
    draws = {domain: WindowDraws([text for _, _, text in parts[domain]]) for domain in DOMAINS}
    rng = {domain: stream("windows", domain) for domain in DOMAINS}
    withheld = hidden_names(runes[:16], ALPHABET)
    encoder = historical()

    def make_pair(ticket):
        key = encoder["single83"](stream("key", ticket), len(ALPHABET))
        ring = encoder["ring_key"](key)
        assert encoder["ring_legal"](ring)
        inverse = {name: site for site, name in enumerate(ring["lambda_"]) if name >= 0}
        public = dict(language="FI", sites=sorted(inverse.values()),
                      mapping=disclose(ring, withheld), hidden_names=withheld)
        packets, answers = {}, {}
        # Continue scheduling the other domain even if one domain has a sampler cap.
        errors = []
        for domain in DOMAINS:
            text, positions = [], []
            try:
                for width in LENGTHS:
                    body, (part, at, n) = draws[domain].draw(width, rng[domain])
                    section, origin, _ = parts[domain][part]
                    positions.append((section, origin + at, n))
                    text.append(body)
            except RuntimeError as err:
                errors.append(str(err))
                continue
            vector = encode_source(text, ALPHABET, inverse)
            ciphertext = encoder["encrypt_ring"](ring, list(bodies(vector)))
            assert all(a != b for row in ciphertext for a, b in zip(row, row[1:]))
            packets[domain] = dict(vector=vector.hex(), **public)
            answers[domain] = dict(positions=positions, text=text, ciphertext=ciphertext)
        if errors:
            raise TicketCap("; ".join(errors))
        target = file("answer", ticket)
        dump(target, dict(ticket=ticket, key=key, ring=ring, **answers))
        source = file("input", ticket)
        dump(source, dict(ticket=ticket, packets=packets))
        return dict(solver=pin(source), evaluator=pin(target))

    phase("prepare", None, make_pair)
    print("prepare including shared setup", round(time.monotonic() - begun, 3), flush=True)


def subsets(counts, single):
    """Match total exposure only, with the same nonoverlap as the strict match."""
    tables = [{0: ()} for _ in range(len(counts) + 4)]
    for i in reversed(range(len(counts))):
        tables[i] = tables[i + 1].copy()
        n = counts[i]
        if (n == 1 if single else n >= 2):
            for tail, starts in tables[i + 4].items():
                candidate = (i, *starts)
                previous = tables[i].get(tail + n)
                if previous is None or candidate < previous:
                    tables[i][tail + n] = candidate
    return tables[0]


def windows(donor, hidden, rng):
    grams = [donor[i:i+4] for i in range(len(donor) - 3)]
    signatures = [tuple(gram.count(site) for site in hidden) for gram in grams]
    counts = [sum(signature) for signature in signatures]
    groups = scheduled_groups(counts, rng)
    singles = dp([row if n == 1 else None for row, n in zip(signatures, counts)])
    multiples = dp([row if n >= 2 else None for row, n in zip(signatures, counts)])
    exposure, one, many = choose(singles, multiples)
    singles_total, multiples_total = subsets(counts, True), subsets(counts, False)
    total = max(singles_total.keys() & multiples_total.keys())
    groups.update(
        total_single=[singles_total[total]], total_multi=[multiples_total[total]],
        exact_single=[one], exact_multi=[many], reverse_single=[one], reverse_multi=[many],
    )
    for arm in ("partial", "full", "exact_single", "exact_multi"):
        groups["wrong_" + arm] = groups[arm]
    return grams, groups, exposure, total


def consensus(mappings, winners, sites):
    agreed = []
    for site in sites:
        options = {mappings[i][site] for i in winners}
        agreed.append(options.pop() if len(options) == 1 else NAME_NONE)
    return bytes(agreed).hex()


def score_fold(grams, groups, mappings, model, wrong, target, hidden):
    weights = {
        kind: [[model.log(transform(gram).translate(mapping)) for gram in grams] for mapping in mappings]
        for kind, transform in (("normal", lambda gram: gram), ("reverse", lambda gram: gram[::-1]),
                                ("wrong", lambda gram: gram.translate(wrong)))
    }
    forecasts = {}
    sites = [site for site in target if site in hidden]
    for arm, batches in groups.items():
        kind = arm.split("_", 1)[0]
        columns = weights[kind] if kind in weights else weights["normal"]
        forecasts[arm] = []
        for offsets in batches:
            scores = [sum_at(column, offsets) for column in columns] if offsets else []
            maximum = max(scores, default=0.0)
            winners = [i for i, score in enumerate(scores) if maximum - score <= TOL]
            calls = consensus(mappings, winners, sites)
            forecasts[arm].append(dict(starts=offsets, scores=scores, winners=winners, calls=calls))
    return forecasts


def sum_at(column, offsets):
    return fsum(column[i] for i in offsets) / len(offsets)


def score_packet(packet, model, ticket, domain):
    hidden, mappings = tables_for(packet)
    rows = list(bodies(bytes.fromhex(packet["vector"])))
    masks = stream("masks", ticket, domain)
    options = [order for order in permutations(hidden) if all(a != b for a, b in zip(order, hidden))]
    assert len(options) == 44
    wrong_order = stream("wrong-chart", ticket, domain).choice(options)
    wrong = bytes.maketrans(bytes(hidden), bytes(wrong_order))
    folds = []
    for index, row in enumerate(rows):
        crop = rows[(index + 1) % len(rows)][OFFSET:OFFSET + WIDTH]
        grams, groups, exposure, total = windows(crop, hidden, masks)
        forecasts = score_fold(grams, groups, mappings, model, wrong, row, hidden)
        folds.append(dict(counts=exposure, total=total, arms=forecasts))
    return dict(wrong_chart=wrong_order, folds=folds)


def score():
    begun = time.monotonic()
    committed = {row["ticket"]: row for row in load(OUT / "prepare.json")["tickets"]}
    runes, _ = book_runes("FI")
    model = Tetragrams(runes[:16], ALPHABET)
    print("training positions", sum(model.joint.values()), "distinct", len(model.joint), flush=True)

    def forecasts(ticket):
        source = file("input", ticket)
        assert pin(source) == committed[ticket]["solver"]
        payload = load(source)
        assert payload["ticket"] == ticket
        dst = file("forecasts", ticket, zipped=True)
        predictions = {domain: score_packet(payload["packets"][domain], model, ticket, domain)
                       for domain in DOMAINS}
        pack(dst, dict(ticket=ticket, **predictions))
        return dict(forecasts=pin(dst), solver=pin(source))

    phase("seal", "prepare", forecasts)
    print("score including shared setup", round(time.monotonic() - begun, 3), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "score"))
    stage = parser.parse_args().stage
    {"prepare": prepare, "score": score}[stage]()
