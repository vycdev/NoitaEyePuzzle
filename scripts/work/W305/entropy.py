"""Blind selection from all maximal exact-exposure masks on the fresh tickets."""

import argparse
from collections import Counter
from fractions import Fraction
import math

from common import (
    ALPHABET, DOMAINS, NAME_NONE, NOTE, OUT, RESULTS, ROOT, TOL,
    dump, load, pack, phase, pin, unpack, utc,
)
from masks import score_domain, verify_domain
from interaction import DATA, process_status, ticket_path
from replay import Literal, decode_rows, epic, naming_menu, sign_test
from score import Tetragrams


def score_entropy(record):
    size = len(record["starts"])
    log_weights = [v * size for v in record["scores"]]
    peak = max(log_weights)
    centered = [v - peak for v in log_weights]
    weights = [math.exp(v) for v in centered]
    total = math.fsum(weights)
    return math.log(total) - math.fsum(w * v for w, v in zip(weights, centered)) / total


def direct_entropy(record):
    size = len(record["starts"])
    top = max(record["scores"])
    raw = [math.exp(size * (v - top)) for v in record["scores"]]
    probability = [v / sum(raw) for v in raw]
    return -sum(p * math.log(p) for p in probability if p)


def select(values, key):
    best = min(values.values())
    return min((x for x, v in values.items() if v <= best + TOL), key=key)


def outcomes_by_mask(fold):
    return {arm: {tuple(record["starts"]): record for record in fold["scores"].get(arm, [])}
            for arm in ("single", "multi")}


def choose(fold):
    menu = fold["maxima"]
    if not any(menu[0][0]):
        return None
    outcomes = outcomes_by_mask(fold)
    entropies = {arm: {starts: score_entropy(record) for starts, record in rows.items()}
                 for arm, rows in outcomes.items()}
    ranked = {}
    for exposure, one, many in menu:
        best = [select({tuple(starts): entropies[a][tuple(starts)] for starts in sets}, tuple)
                for a, sets in zip(("single", "multi"), (one, many))]
        values = [entropies[a][starts] for a, starts in zip(("single", "multi"), best)]
        ranked[tuple(exposure)] = dict(single=best[0], multi=best[1], entropy=values)
    ordered = {signature: max(entry["entropy"]) for signature, entry in ranked.items()}
    selected = select(ordered, tuple)
    diverse, s, m = min(menu, key=lambda row: (-sum(bool(v) for v in row[0]), row[0], row[1], row[2]))
    exposure, one, many = menu[0]
    return dict(
        entropy=dict(counts=selected, **ranked[selected]),
        diverse=dict(counts=diverse, single=min(s), multi=min(m)),
        lex=dict(counts=exposure, single=min(one), multi=min(many)),
        entropy_table={a: [[mask, h] for mask, h in sorted(entries.items())] for a, entries in entropies.items()},
    )


def manifest(kind):
    return OUT / f"entropy_{kind}.json"


def build():
    prepared = process_status("prepare")
    train = unpack(DATA / "training.json.gz")["epic"]
    model = Tetragrams(train, ALPHABET)
    dump(DATA / "entropy_freeze.json", dict(utc=utc(), note=pin(ROOT / NOTE),
                                           script=pin(ROOT / "scripts/work/W305/entropy.py"),
                                           forecast_input=pin(OUT / "interaction_prepare.json")))

    def work(ticket):
        src = ticket_path("input", ticket)
        assert pin(src) == prepared[ticket]["disclosure"]
        report = {}
        for domain, packet in unpack(src).items():
            folds = score_domain(packet, model)
            report[domain] = [dict(fold, choices=choose(fold)) for fold in folds]
        target = ticket_path("entropy", ticket)
        pack(target, report)
        return dict(disclosure=pin(src), forecast=pin(target))

    phase("entropy_seal", "interaction_audit", work)


def replay_selection(fold):
    choices = fold["choices"]
    menu = fold["maxima"]
    if not choices:
        assert not any(menu[0][0])
        return 0
    outcomes = outcomes_by_mask(fold)
    literals = {a: {mask: direct_entropy(r) for mask, r in rows.items()} for a, rows in outcomes.items()}
    entries = 0
    for a, rows in choices["entropy_table"].items():
        assert len(rows) == len(literals[a])
        for mask, h in rows:
            assert abs(literals[a][tuple(mask)] - h) < TOL
            entries += 1
    selected = []
    for counts, single, multi in menu:
        arms = []
        for label, masks in (("single", single), ("multi", multi)):
            recorded = sorted((literals[label][tuple(mask)], mask) for mask in masks)
            best = recorded[0][0]
            key = min(mask for value, mask in recorded if abs(value - best) <= TOL)
            arms.append((literals[label][tuple(key)], key))
        selected.append((max(arms[0][0], arms[1][0]), counts, arms[0][1], arms[1][1]))
    best = min(selected)[0]
    bounds, counts, one, many = min((row for row in selected if row[0] - best <= TOL),
                                    key=lambda row: (row[1], row[2], row[3]))
    assert bounds >= 0
    assert (counts, one, many) == tuple(choices["entropy"][key] for key in ("counts", "single", "multi"))
    for control, match in (("lex", menu[0]), ("diverse", sorted(menu, key=lambda row:
                           (-len([x for x in row[0] if x]), row[0], row[1], row[2]))[0])):
        assert choices[control] == dict(counts=match[0], single=match[1][0], multi=match[2][0])
    return entries


def audit(digest):
    assert pin(manifest("seal"))["sha256"] == digest
    sealed = {r["ticket"]: r for r in load(manifest("seal"))["tickets"]}
    model = Literal(epic()[:16])

    def work(ticket):
        src, forecasts = ticket_path("input", ticket), ticket_path("entropy", ticket)
        assert pin(src) == sealed[ticket]["disclosure"] and pin(forecasts) == sealed[ticket]["forecast"]
        packets, all_folds = unpack(src), unpack(forecasts)
        checks = {}
        for domain in DOMAINS:
            scores, error = verify_domain(packets[domain], all_folds[domain], model)
            checks[domain] = dict(scores, entropy=sum(replay_selection(fold) for fold in all_folds[domain]),
                                  error=error)
        return dict(checks=checks)

    phase("entropy_audit", "entropy_seal", work)


def results_for(packet, folds, generating):
    hidden, _ = naming_menu(packet)
    paired = Counter()
    groups = {name: Counter() for name in ("entropy", "diverse", "lex")}
    uniform = Fraction()
    distinct_bound, always_known = Counter(), Counter()
    for row, fold in zip(decode_rows(packet["vector"]), folds):
        if not fold["choices"]:
            continue
        target = [s for s in row if s in hidden]
        truth = [generating["lambda_"][s] for s in target]
        by_mask = outcomes_by_mask(fold)
        per_mask = {}
        for a in ("single", "multi"):
            per_mask[a] = {}
            for mask, record in by_mask[a].items():
                calls = bytes.fromhex(record["calls"])
                assert len(calls) == len(truth)
                per_mask[a][mask] = sum(v == t for v, t in zip(calls, truth))
        exposure, lex_one, lex_many = fold["maxima"][0]
        paired.update(cells=len(truth), folds=1, signatures=len(fold["maxima"]),
                      masks=sum(map(len, by_mask.values())), exposure=sum(exposure))
        for name, acc in groups.items():
            choice = fold["choices"][name]
            exposed = {site for site, count in zip(hidden, choice["counts"]) if count}
            ceiling = 0
            for site in target:
                if site in exposed or len(exposed) >= 4:
                    ceiling += 1
            distinct_bound[name] += ceiling
            for a in ("single", "multi"):
                key = tuple(choice[a])
                entry = by_mask[a][key]
                calls = bytes.fromhex(entry["calls"])
                acc[a] += per_mask[a][key]
                acc[a + "_called"] += sum(value != NAME_NONE for value in calls)
                acc[a + "_absent_cells"] += sum(site not in exposed for site in target)
                acc[a + "_absent_correct"] += sum(v == t and s not in exposed
                                                   for v, t, s in zip(calls, truth, target))
                if len(exposed) <= 3:
                    assert all(value == NAME_NONE for value, site in zip(calls, target) if site not in exposed)
            acc["changed_folds"] += (choice["single"], choice["multi"]) != (lex_one[0], lex_many[0])
            always_known[name] += len(exposed) >= 4
        effects = []
        for _, one, many in fold["maxima"]:
            correct_one = sum(per_mask["single"][tuple(key)] for key in one)
            correct_many = sum(per_mask["multi"][tuple(key)] for key in many)
            effects.append(Fraction(correct_many, len(many)) - Fraction(correct_one, len(one)))
        uniform += sum(effects, Fraction()) / len(effects)
    return dict(paired=paired, groups=groups, uniform=[uniform.numerator, uniform.denominator],
                ceiling=distinct_bound, enough_exposed_folds=always_known)


def reveal(digest):
    audit_path = manifest("audit")
    assert pin(audit_path)["sha256"] == digest
    sealed = {r["ticket"]: r for r in load(manifest("seal"))["tickets"]}
    prepared = process_status("prepare")

    def work(ticket):
        src, pred = ticket_path("input", ticket), ticket_path("entropy", ticket)
        gold = ticket_path("answer", ticket)
        assert pin(src) == sealed[ticket]["disclosure"] and pin(pred) == sealed[ticket]["forecast"]
        assert pin(gold) == prepared[ticket]["evaluator"]
        packets, all_folds, ring = unpack(src), unpack(pred), unpack(gold)["ring"]
        findings = {d: results_for(packets[d], all_folds[d], ring) for d in DOMAINS}
        return dict(findings=findings)

    rows = phase("entropy_reveal", "interaction_reveal", work)
    pairs = [row for row in rows if row["status"] == "complete"
             and all(row["findings"][d]["paired"]["folds"] for d in DOMAINS)]
    summaries = {}
    for d in DOMAINS:
        by_choice = {k: Counter() for k in ("entropy", "diverse", "lex")}
        paired, bound, known = Counter(), Counter(), Counter()
        changes = []
        uniform = Fraction()
        for row in pairs:
            values = row["findings"][d]
            paired.update(values["paired"])
            bound.update(values["ceiling"])
            known.update(values["enough_exposed_folds"])
            for name in by_choice:
                by_choice[name].update(values["groups"][name])
            entropy = values["groups"]["entropy"]
            changes.append(entropy["multi"] - entropy["single"])
            uniform += Fraction(*values["uniform"])
        summaries[d] = dict(paired=paired, groups=by_choice, tail=sign_test(changes), ceiling=bound,
                            enough_exposed_folds=known, uniform_difference=float(uniform))
    prose = summaries["prose"]
    gain = prose["tail"]["observed"] / prose["paired"]["cells"] if prose["paired"]["cells"] else None
    effect = len(pairs) >= 18 and gain >= .10 and prose["tail"]["p"] <= .05
    dump(RESULTS / "entropy.json", dict(
        pairs=len(pairs), effect=effect, gain=gain, summaries=summaries, tickets=rows,
        receipts=[pin(manifest(k)) for k in ("seal", "audit", "reveal")],
        audit=load(audit_path)["tickets"], freeze=pin(DATA / "entropy_freeze.json"),
    ))
    print("gain", gain, "effect", effect, "tail", prose["tail"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("score", "audit", "reveal"))
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args()
    if args.step == "score":
        build()
    else:
        if not args.digest:
            parser.error("this stage requires a digest")
        {"audit": audit, "reveal": reveal}[args.step](args.digest)
