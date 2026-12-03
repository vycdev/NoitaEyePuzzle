"""Synthetic census of joins between independently feasible ASCII32 windows."""

import itertools
from collections import Counter, defaultdict

import run as core


GEOMETRIES = ((5, 5, 4), (6, 6, 4), (7, 7, 4), (8, 8, 6))
LIMIT = 384
ANONYMOUS = -1
SHARED = 0
OUTER = 1


def shapes(width):
    for word in itertools.product((ANONYMOUS, SHARED, OUTER), repeat=width):
        if any(a == b != ANONYMOUS for a, b in zip(word, word[1:])):
            continue
        shared = [i for i, v in enumerate(word) if v == SHARED]
        outer = [i for i, v in enumerate(word) if v == OUTER]
        if any(min(a, c) == 0 and max(b, d) == width - 1
               for (a, b), (c, d) in itertools.product(zip(shared, shared[1:]), zip(outer, outer[1:]))):
            yield word


def pair_job(word):
    w = core.Window("synthetic", 0, len(word), (SHARED, OUTER))
    return core.make_job(83, word, (w,), (core.ASCII32,) * len(word))


def span_signature(word, start, width):
    value = word[start:start + width]
    return (sum(1 << t for t, name in enumerate(value) if name == SHARED),
            sum(1 << t for t, name in enumerate(value) if name == OUTER))


def candidate_words(left, right, overlap):
    right_groups = defaultdict(list)
    for word in right:
        shared, outer = span_signature(word, 0, overlap)
        right_groups[shared].append((outer, word))
    for lead in left:
        cut = len(lead) - overlap
        shared, outer = span_signature(lead, cut, overlap)
        for other_mask, tail in right_groups[shared]:
            if outer & other_mask:
                continue
            partner = tuple(2 if v == OUTER else v for v in tail)
            middle = tuple(a if a >= 0 else b for a, b in zip(lead[cut:], partner[:overlap]))
            raw = lead[:cut] + middle + partner[overlap:]
            yield tuple(3 + t if v < 0 else v for t, v in enumerate(raw)), lead, tail


def main():
    start, begun = core.cpu(), core.utc()
    groups = {w: tuple(shapes(w)) for w in sorted({v for a, b, _ in GEOMETRIES for v in (a, b)})}
    bank_words = sorted(set(itertools.chain.from_iterable(groups.values())))
    bank_jobs = [pair_job(w) for w in bank_words]
    bank, bank_cpu = core.batch("reach", bank_jobs, 45_000, 6_000)
    certs = {}
    for word, job, result in zip(bank_words, bank_jobs, bank):
        core.replay(job, result)
        certs[word] = result
    print("Pair bank:", len(bank), Counter(r["status"] for r in bank), flush=True)
    metadata, jobs = [], []
    for geometry in GEOMETRIES:
        a, b, overlap = geometry
        left_good = [w for w in groups[a] if certs[w]["status"] == "Y"]
        right_good = [w for w in groups[b] if certs[w]["status"] == "Y"]
        candidates = list(candidate_words(left_good, right_good, overlap))
        assert len({word for word, _, _ in candidates}) == len(candidates)
        candidates.sort(key=lambda triple: core.sha_bytes(repr((geometry, triple[0])).encode()))
        heading = {"geometry": geometry, "eligible_recombinations": len(candidates),
                   "left_feasible": len(left_good), "right_feasible": len(right_good)}
        for word, lead, tail in candidates[:LIMIT]:
            lw = core.Window("synthetic", 0, a, (0, 1))
            rw = core.Window("synthetic", a - overlap, a - overlap + b, (0, 2))
            menu = core.ascii_domains(word)
            assert all(menu) and lw in core.historic_windows({"synthetic": word}) and rw in core.historic_windows({"synthetic": word})
            for full in (False, True):
                jobs.append(core.make_job(83, word, (lw, rw), menu, full_union=full))
            metadata.append((heading, word, lead, tail))
    print(f"Recombinations: {len(jobs) // 2} candidates, two membership arms", flush=True)
    results, joint_cpu = core.batch("reach", jobs, 375_000, 4_000)
    neg_indices = [i for i, r in enumerate(results) if r["status"] == "N"]
    checks, audit_cpu = core.batch("audit", [jobs[i] for i in neg_indices], 240_000, 8_000)
    audits = dict(zip(neg_indices, checks))
    members = defaultdict(list)
    summaries = {}
    for pair_index, (heading, word, lead, tail) in enumerate(metadata):
        geometry = heading["geometry"]
        summaries[geometry] = heading
        row = {"word": word, "results": []}
        for i in (2 * pair_index, 2 * pair_index + 1):
            producer = results[i]
            core.replay(jobs[i], producer)
            audit = audits.get(i)
            if producer["status"] == "N" and core.agree(producer, audit):
                status = "N"
            elif producer["status"] == "Y":
                status = "Y"
            else:
                status = "C"
            row["results"].append({"status": status, "event": producer["index"], "producer": producer, "audit": audit})
        members[geometry].append((row, lead, tail))
    checked_cells = 0
    compact = []
    for geom in GEOMETRIES:
        group = members[geom]
        overview = summaries[geom]
        overview["tested"] = len(group)
        overview["outcomes"] = [dict(Counter(r["results"][arm]["status"] for r, _, _ in group)) for arm in (0, 1)]
        overview["outcome_hash"] = core.sha_bytes(repr([(r["word"], [z["status"] for z in r["results"]]) for r, _, _ in group]).encode())
        overview["cases"] = [[r["word"], [z["status"] for z in r["results"]], [z["event"] for z in r["results"]]] for r, _, _ in group]
        compact.append(overview)
        checked_cells += sum(len(r["results"]) for r, _, _ in group)
    certificates = []
    for arm in (0, 1):
        candidates = [(r, left, right, geometry) for geometry, g in members.items() for r, left, right in g
                      if r["results"][arm]["status"] == "N"]
        if candidates:
            row, left, right, geometry = min(candidates, key=lambda x: (len(x[0]["word"]), x[0]["word"], x[3]))
            certificates.append({"arm": arm, "geometry": geometry, **row,
                                 "left_pair_word": left, "left_pair_certificate": certs[left],
                                 "right_pair_word": right, "right_pair_certificate": certs[right]})
    core.save("recombine.json", {"started_utc": begun, "finished_utc": core.utc(), "geometries": compact,
                                 "pair_bank": dict(Counter(r["status"] for r in bank)), "checked_cells": checked_cells,
                                 "minimum_audited_certificates": certificates, "bank_cpu_s": bank_cpu,
                                 "joint_cpu_s": joint_cpu, "negative_audit_cpu_s": audit_cpu,
                                 "total_cpu_s": round(core.cpu() - start, 6)})
    for group in compact:
        print(group["geometry"], group["eligible_recombinations"], group["tested"], group["outcomes"], flush=True)


if __name__ == "__main__":
    main()
