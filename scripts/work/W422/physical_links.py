"""Classify equality of physical actions on the frozen catalogue links."""

import argparse
from collections import defaultdict
from time import process_time

from classify import Independent, RESULTS, load, store
from frontier_replay import link_set
from repair_audit import archive_eye, historical
from replay import direct_prefix, grouped_replay


def restored(audit, kept, omitted, link):
    labels = audit.labels(kept)
    merged = {labels[cell] for cell in link}
    return [col for col in sorted(omitted)
            if len({-1 if labels[cell] in merged else labels[cell] for cell in audit.columns[col]}) == 1]


def replay_closure(audit, kept, missing, link):
    """Use a separate fixed-point expansion of the original column incidence."""
    columns = [set(audit.columns[col]) for col in kept]
    reached = set(link)
    while True:
        expanded = reached.union(*(cells for cells in columns if cells & reached))
        if expanded == reached:
            break
        reached = expanded
    return missing <= reached


def qualify():
    rows = ((0, 1, 2, 3),)
    a, b, c, d = ((0, t) for t in (1, 2, 3, 4))
    audit = Independent(rows, {0: (a, b), 1: (b, c), 2: (b, c), 3: (a, b, d)}, ())
    assert restored(audit, {0}, (1, 2, 3), (a, c)) == [1, 2]
    assert replay_closure(audit, {0}, {b, c}, (a, c))
    assert not replay_closure(audit, {0}, {a, b, d}, (a, c))
    assert restored(audit, {0}, (1, 2, 3), (b, d)) == [3]
    assert replay_closure(audit, {0}, {a, b, d}, (b, d))
    return 3


def run(include_counterexample):
    began = process_time()
    control = qualify()
    audit, _ = archive_eye()
    records = load(RESULTS / "classification.json")["decisions"]
    assert len(records) == 7 and all(row["status"] == "FEASIBLE" for row in records)
    universe = link_set(audit, ())
    always = set.intersection(*(link_set(audit, row["deletions"]) for row in records))
    direct_any = set.union(*(link_set(audit, row["deletions"]) for row in records))
    absent_everywhere = universe - direct_any
    equality_witnesses, inequality_witnesses = defaultdict(list), defaultdict(list)
    historical_supports, _ = historical(load)
    supports = [(set(item["support"]), item) for item in historical_supports]
    closure_notes = []
    for row in records:
        assert process_time() < began + 30
        removed = set(row["deletions"])
        kept = set(audit.columns) - removed
        labels = audit.labels(kept)
        shifts = dict(row["witness"]["action_scalars"])
        for link in universe:
            left, right = link
            equal = shifts[labels[left]] == shifts[labels[right]]
            (equality_witnesses if equal else inequality_witnesses)[link].append(row["deletions"])
        for link in sorted(absent_everywhere):
            candidates = restored(audit, kept, removed, link)
            if not candidates:
                continue
            col = min(candidates)
            restore = removed - {col}
            active = next((item for support, item in supports if not support & restore), None)
            assert active is not None and col in active["support"]
            closure_notes.append({"mask": row["deletions"], "link": link,
                                  "restored_column": col, "certificate": active})
    if include_counterexample:
        extra = load(RESULTS / "link_counterexample.json")
        if extra["status"] == "FEASIBLE":
            selected = extra["candidate"]
            links = words_for_extra(audit, selected, universe)
            for link, equal in links:
                group = equality_witnesses if equal else inequality_witnesses
                if selected["deletions"] not in group[link]:
                    group[link].append(selected["deletions"])
    search_cpu = process_time() - began
    deadline = process_time() + 30
    closed = defaultdict(set)
    term_count = 0
    for entry in closure_notes:
        assert process_time() < deadline
        mask = set(entry["mask"])
        kept = set(audit.columns) - mask
        col = entry["restored_column"]
        link = entry["link"]
        assert col in mask and replay_closure(audit, kept, set(audit.columns[col]), link)
        cert = entry["certificate"]
        assert not set(cert["support"]) & (mask - {col})
        count = direct_prefix(audit, cert)
        assert count == audit.proof(cert)
        term_count += count
        closed[link].add(tuple(entry["mask"]))
    never = {link for link, masks in closed.items() if len(masks) == len(records)}
    variable = set(equality_witnesses) & set(inequality_witnesses)
    assert not always & variable and not never & set(equality_witnesses)
    remaining = universe - (always | variable | never)
    basename = "physical_links.json" if include_counterexample else "physical_links_initial.json"
    store(RESULTS / basename, {"controls": control, "closure_proofs": closure_notes,
                                           "closure_replay_terms": term_count,
                                           "always": sorted(always), "never": sorted(never),
                                           "variable": [{"link": link, "equal": equality_witnesses[link],
                                                         "unequal": inequality_witnesses[link]}
                                                        for link in sorted(variable)],
                                           "unknown": sorted(remaining), "search_cpu": search_cpu,
                                           "replay_cpu": process_time() - began - search_cpu})
    print(len(always), len(variable), len(never), len(remaining), flush=True)


def words_for_extra(audit, selected, universe):
    audit.witness(selected)
    grouped_replay(audit, selected)
    labels = audit.labels(set(audit.columns) - set(selected["deletions"]))
    actions = dict(selected["witness"]["action_scalars"])
    return [(link, actions[labels[link[0]]] == actions[labels[link[1]]]) for link in universe]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-counterexample", action="store_true")
    run(parser.parse_args().include_counterexample)
