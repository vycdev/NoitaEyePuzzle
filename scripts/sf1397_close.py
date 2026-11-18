"""Check sealed SPARSE83 outputs and write a compact bulk manifest."""
from math import comb

from sf1397_run import (BULK, FREQ, HARD, PRIOR, RECEIPTS, ROOT, RSS_CAP,
                        checkpoint, clock, lines, pin, read, save, setup, verify_pin)


def catalogue_counts(n, readers):
    structural = 1+2*comb(n,3)+3*comb(n,4)
    moved = 2*comb(n-1,2)+3*comb(n-1,3)
    one_pair = (n-2)+comb(n-2,2)
    counts = []
    for x, reader in enumerate(readers):
        predecessor = (reader-1)%n
        if x==0:
            counts.append(int(predecessor not in readers))
        elif predecessor in readers:
            counts.append(moved-(len(readers)-1)*one_pair)
        else:
            counts.append(structural-len(readers)*one_pair)
    return counts


def audit_root(seal, freeze):
    root = seal["root"]
    if not root or not root["consistent"]:
        return
    n = freeze["cards"]
    readers = freeze["readers"]
    initial = root["initial_rows"]
    assert initial==catalogue_counts(n,readers)
    assert sum(initial)==145780857
    assert root["universal_rows"]==1+2*comb(n,3)+3*comb(n,4)
    assert root["posting_ids"]==6*comb(n,3)+12*comb(n,4)
    previous = initial
    for sweep in root["passes"]:
        survivors = sweep["rows"]
        assert all(0<=after<=before for before,after in zip(previous,survivors))
        assert sum(previous)-sum(survivors)==sweep["rows_removed"]
        previous = survivors
    assert root["complete"] and root["counts_reconciled"] and root["rows"]==previous


def check_full_text_roots():
    checked = {}
    for lang in ("en", "fi"):
        roots = []
        planted = read(FREQ/"inputs"/(lang+"_answer.json"))["key"]["T"]
        for cap in (600,1800):
            output = BULK/"outputs"/f"{lang}100_{cap}.json"
            if not output.is_file():
                continue
            metrics = read(output)
            if not metrics["root_complete"] or not metrics["root_consistent"]:
                continue
            domains = metrics["root_domains"]
            rows = read(output.with_suffix(".json.root.json"))["rows"]
            assert len(domains)==83*28 and len(rows)==27
            assert all(domains[83*x+r] & (1 << ((row[r]+1)%83))
                       for x,row in enumerate(planted) for r in range(83))
            roots.append((domains,rows))
        assert not roots or all(root==roots[0] for root in roots)
        checked[lang] = len(roots)
    return checked


def main():
    setup()
    clock("before_closeout")
    freeze = read(RECEIPTS/"FREEZE.json")
    build = read(RECEIPTS/"BUILD.json")
    sealed = [read(path) for path in sorted(RECEIPTS.glob("SEAL_*.json"))]
    for name in ("baseline_binary", "baseline_source", "sparse_binary", "sparse_source",
                 "sparse_index", "dense_audit_source", "dense_audit_binary", "source_diff"):
        verify_pin(ROOT/build[name]["path"],build[name])

    kind = ("tables", "inputs")
    all_pins = [row for field in kind for row in freeze[field].values()]
    for seal in sealed:
        assert seal["child"]["peak_rss_bytes"]<=RSS_CAP
        all_pins.extend(seal["files"])
        if any("/en100_" in row["path"] or "/fi100_" in row["path"] for row in seal["files"]):
            audit_root(seal,freeze)
    for row in all_pins:
        verify_pin(ROOT/row["path"],row)

    events = list(lines(RECEIPTS/"CLOCK.jsonl"))
    launched = {(r["tag"],r["pid"]) for r in events if r["event"]=="child_started"}
    reaped = {(r["tag"],r["pid"]) for r in events if r["event"]=="child_reaped"}
    assert launched==reaped
    active = set()
    for r in events:
        if r["event"]=="child_started":
            assert not active
            active.add(r["pid"])
        elif r["event"]=="child_reaped":
            active.remove(r["pid"])
    assert not active
    replay = read(RECEIPTS/"REPLAY29.json")
    historical_prefix = replay["historical_prefix"]
    assert ROOT/historical_prefix["path"]==FREQ/"outputs/replay29.json.expansions.jsonl"
    verify_pin(ROOT/historical_prefix["path"],historical_prefix)
    assert replay["prefix_sha256"]==read(PRIOR/"REPLAY29.json")["branch_prefix_sha256"]
    root_repeats = check_full_text_roots()

    bulk = {item["path"]:item for item in all_pins if (ROOT/item["path"]).is_relative_to(BULK)}
    for path in sorted((BULK/"tables").glob("*.txt")):
        item = pin(path)
        bulk[item["path"]] = item
    for name in ("sparse_binary", "dense_audit_source", "dense_audit_binary"):
        item = build[name]
        bulk[item["path"]] = item
    bank = read(RECEIPTS/"RESTRICTED83.json")["bank"]
    bulk[bank["path"]] = bank
    save("BULK_MANIFEST", dict(files=[bulk[k] for k in sorted(bulk)],
                               dependencies="macOS arm64, Python 3.12, NumPy, Apple clang 21",
                               regeneration="REPRODUCE.md",
                               seeds=dict(toy=1397007,bank=1397083,en=1366001,fi=1366002,null=1366099)))
    # The launch record captures exact executable input paths. The pins above
    # bind the bytes of every native input and sealed output.
    checkpoint("CLOSE", status="PASS", child_launches_and_reaps=len(launched),
               peak_rss_bytes=max(seal["child"]["peak_rss_bytes"] for seal in sealed),
               hard_awake_cap=HARD, historical_pins_preserved=True, synthetic_only=True,
               exact_row_count_audit=True, full_text_roots_with_all_planted_rows=root_repeats,
               no_eye_run=True)
    clock("after_closeout")


if __name__=="__main__":
    main()
