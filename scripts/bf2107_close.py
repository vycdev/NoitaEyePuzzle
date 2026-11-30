"""Verify shallow population estimates and publish lane-one research records."""
from argparse import ArgumentParser
import json
from math import log2
import re

from bf2107_runtime import (OUT, ROOT, WORK, begin, checkpoint, cpu, git, initialize, opened,
                            pinned_json)
from bf2107_run import verified
from bf2107_search import SPACE, Lexicon, Refuter, Tree, canonical, choices
from ft1578_runtime import pin, read, verify, write

LEDGER = ROOT / "notes/IDEAS.md"
MAP = ROOT / "data/research-map.json"
REPORT = "BANKFREEOPEN_20261130.md"
REL = OUT.relative_to(ROOT)
MARKER = "<!-- Step 2107 daily entry -->"
END = "<!-- End step 2107 daily entry -->"
NODE = "bankfreeopen-2107-prefix"
NEXT = ("Benchmark a best-first search that ranks whole opening prefixes by cumulative word-pattern "
        "likelihood on the eight retained practice sheets.")


def exact5():
    begin("SHALLOW_AUDIT")
    start = cpu()
    plan = verified()
    tree = Tree.published(pinned_json(plan["geometry"]))
    lexicon = Lexicon()
    pilot = read(OUT / "STAGE1.json")
    k = sum(depth <= 5 for depth in tree.depths)

    def count(refute, target):
        calls = 0
        active = [(b"", 0)]
        for i in range(k):
            passed = []
            for prefix, used in active:
                if target is not None and prefix == target[:i]:
                    order = lexicon.order(tree, prefix, used)
                    head = order[:order.index(target[i]) + 1]
                else:
                    head = choices(tree, prefix, used)
                for a in head:
                    candidate = prefix + bytes([a])
                    calls += 1
                    if refute(candidate) == 0:
                        passed.append((candidate, used + (a == used and a != SPACE)))
            active = passed
        spines = 0 if target is None else sum(prefix == target[:k] for prefix, _ in active)
        assert spines == (1 if target is not None else 0)
        return dict(calls=calls, survivors=len(active) - spines)

    structural = count(lambda _: 0, None)
    assert structural["survivors"] == int(pilot["geometry"][0]["opening_patterns"])
    rows = {}
    for name, spec in plan["opened"].items():
        glyphs, plaintext, _ = opened(name, spec)
        refute = Refuter(tree, glyphs)
        truth = canonical(tree.gather(plaintext), SPACE)
        rows[name] = dict(full=count(refute, None), before_truth=count(refute, truth))
    checkpoint("SHALLOW_AUDIT", status="PASS", cells=k, structural=structural, rows=rows,
               cpu_s=round(cpu() - start, 6))


def fold():
    previous = read(OUT / "LEDGER_FOLD.json") or {"folded": []}
    ledger = LEDGER.read_text()
    pending = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    on_origin = git("ls-tree", "-r", "--name-only", "origin/main", "--", "notes/pending").splitlines()
    for path in pending:
        record = pin(path)
        body = path.read_text().strip().replace("(../../results/", "(../results/").replace("(../notes/", "(")
        body = re.sub(r"\(\.\./([^/()]+\.md)(?=[)#])", r"(\1", body)
        if record["sha256"] not in ledger:
            ledger += f"\n\n<!-- Folded in step 2107 · {record['path']} · {record['sha256']} -->\n\n{body}\n"
        if record not in previous["folded"]:
            previous["folded"].append(record)
    if pending:
        LEDGER.write_text(ledger)
        for path in pending:
            path.unlink()
    requested = [f"notes/pending/step{step}_IDEAS_ROWS.md" for step in (2102, 2106)]
    result = dict(origin_revision=git("rev-parse", "origin/main").strip(),
                  pending_on_origin=on_origin, requested_absent=[p for p in requested if p not in on_origin])
    if any(previous.get(key) != val for key, val in result.items()):
        write(OUT / "LEDGER_FOLD.json", previous | result)


def ledger():
    fold()
    pilot = read(OUT / "STAGE1.json")
    dev = read(OUT / "STAGE2.json")
    close = read(OUT / "CLOSEOUT.json")
    text = LEDGER.read_text()
    if MARKER in text:
        before, after = text.split(MARKER, 1)
        text = before + after.split(END, 1)[1].lstrip("\n")
    daily = close["daily"]
    assert len(daily) == 5 and all(sentence.endswith(".") for sentence in daily)
    tracked = read(OUT / "TRACKED_ROW.json")
    observed = tracked["result"]
    table = f"""{MARKER}

## Daily summary on November 30, 2026 UTC for step 2107

{chr(10).join(daily)}

| Step / tier | Hypothesis | Test | Result |
| --- | --- | --- | --- |
| 2107 / 1 | A word-pattern order and a partial-crib contradiction check make a bank-free Separator opening search affordable. | Check every true prefix on eight opened synthetic sheets, compare matched wrong extensions, and project the two-worker cost. | **{close['ledger_status']}.** {observed} [Report]({REPORT}) |

| Date | Step | Reader | Setting | Cells per body | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-30 | 2107 | bf2107-v1 | Move size withheld, 8–16 cards | 30 | {observed} | 2,400 CPU seconds per sheet and up to 40 hours at two workers. [Tracked row](../{REL}/TRACKED_ROW.json) |

{END}

"""
    LEDGER.write_text(table + text)

    node = dict(id=NODE, parent="sizefreecrib-2097-portfolio", kind="test", status="calibration",
                title="Bank-free Separator opening prefix search",
                entryCondition="Eight opened nine-body synthetic sheets with 30-cell openings and support withheld across 8–16.",
                rule="Keep all true prefixes, project truth within 2,400 CPU seconds on at least four sheets, and keep the full search within 40 two-worker hours.",
                observed=observed,
                description="Tier 1 evaluation of corpus-ordered equality and space proposals on the published fork tree.",
                limits="The relaxation supplies only necessary conditions. Search costs extrapolate finite resamples of synthetic sheets. No Eye glyphs entered the pilot.",
                next=NEXT,
                evidence=[dict(label="Step 2107 report", path=f"notes/{REPORT}"),
                          dict(label="Frozen prefix search", path=f"{REL}/BF2107_V1_SHA256.json"),
                          dict(label="Pruning and cost", path=f"{REL}/STAGE1.json"),
                          dict(label="Development disposition", path=f"{REL}/STAGE2.json")])
    content = MAP.read_text()
    existing = {entry["id"]: entry for entry in json.loads(content)["nodes"]}
    if NODE in existing:
        assert existing[NODE] == node
    else:
        i = content.rfind("\n  ]")
        assert i > 0
        rendered = "\n".join("    " + line for line in json.dumps(node, ensure_ascii=False, indent=2).splitlines())
        MAP.write_text(content[:i] + ",\n" + rendered + content[i:])
    checkpoint("LEDGER", status="UPDATED", fold=pin(OUT / "LEDGER_FOLD.json"), pilot=pilot["status"],
               development=dev["status"])


def retain():
    begin("CLOSEOUT")
    plan = verified()
    pilot = read(OUT / "STAGE1.json")
    stage2 = read(OUT / "STAGE2.json")
    files = [plan["build"], plan["lexicon"]["file"], *plan["readers"][:2],
             read(OUT / "KNOWN.json")["file"], *(row["trace"] for row in pilot["sheets"].values()),
             pin(WORK / "stage1-progress.json")]
    if (WORK / "development").is_dir():
        files += [pin(path) for path in (WORK / "development").rglob("*") if path.is_file()]
        files.append(pin(WORK / "stage2-progress.json"))
    for row in files:
        verify(row)
    needed = {row["path"] for row in files}
    trimmed = []
    for path in WORK.rglob("*"):
        if not path.is_file() or path.stat().st_size <= 1 << 30 or str(path.relative_to(ROOT)) in needed:
            continue
        trimmed.append(dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size))
        path.unlink()
    write(OUT / "RETAINED.json", dict(files=files, bytes=sum(row["bytes"] for row in files), removed=trimmed))

    audit = read(OUT / "SHALLOW_AUDIT.json")
    stages = ("STAGE0", "FREEZE", "STAGE1", "STAGE2", "SHALLOW_AUDIT")
    total_cpu = sum(read(OUT / f"{name}.json")["cpu_s"] for name in stages)
    stats = dict(cpu_s=round(total_cpu, 2), measured_stages=stages, next=NEXT,
                 exploratory_setup="The initial build, oracle and lexicon smoke commands preceded the formal "
                                   "rerun and were separately unmetered.")
    if pilot["status"] == "FAIL":
        eye = pilot["eye"]
        result = (f"All {pilot['true_prefixes']:,} true prefixes survived across {pilot['safe']}/8 sheets. "
                  f"{pilot['in_budget']}/8 sheets projected within 2,400 CPU seconds. "
                  f"The full search projected {eye['two_worker_h']:.2e} two-worker hours, "
                  f"{eye['gap_bits']:.1f} bits above budget. Stage 2 stayed closed.")
        stats.update(ledger_status="NOTHING", daily=[
            "We used public books to order opening guesses on eight practice sheets.",
            "The card check kept every correct partial opening.",
            "The search still grew too quickly to reach a correct opening within the practice budget.",
            "We stopped before asking the reader for a continuation, and no readable text appeared.",
            "The next test should prioritize whole openings by how closely their word patterns resemble prose.",
        ])
    else:
        result = (f"{pilot['in_budget']}/8 sheets projected within budget, and "
                  f"{stage2['reads']}/4 development sheets produced certified reads.")
        stats.update(ledger_status="UNCLEAR", daily=[
            "We used public books to order opening guesses on eight practice sheets.",
            "The card check kept every correct partial opening.",
            "The predicted search met both cost limits.",
            "The development run then measured how many openings yielded verified practice text.",
            "The next test should check whether ranking whole openings improves the search.",
        ])
    shallow = []
    for name, row in audit["rows"].items():
        for scope, actual in row.items():
            estimate = pilot["sheets"][name][scope]["snapshots"]["5"]["survivors"]
            if actual["survivors"] and estimate:
                shallow.append(log2(estimate / actual["survivors"]))
    checkpoint("CLOSEOUT", status="COMPLETE", retained=pin(OUT / "RETAINED.json"),
               shallow_log2_error_range=[min(shallow), max(shallow)], **stats)
    write(OUT / "TRACKED_ROW.json", dict(step=2107, tier=1, reader="bf2107-v1", cells_per_body=30,
                                        result=result, report=f"notes/{REPORT}"))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("exact5", "retain", "ledger"))
    initialize()
    globals()[parser.parse_args().phase]()


if __name__ == "__main__":
    main()
