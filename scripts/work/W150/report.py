"""Publish compact primary receipts and a manifest for W150's exact synthetic runs."""

import argparse
from collections import Counter
from statistics import median

import prepare
import run

GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS


def cap_count(raw, audit):
    return sum(result["status"] == "CAP" for result in raw["results"]) + sum(
        query["result"]["status"] == "CAP" for result in raw["results"]
        for query in result.get("alternatives", ())
    ) + sum(result["status"] == "CAP" for result in audit["results"])


def primary():
    editions = {}
    for edition in prepare.ALPHABET:
        stem = f"primary_{edition}"
        inputs = prepare.read(GENERATED / f"{stem}_input.json")
        sealed = prepare.read(GENERATED / f"{stem}_sealed.json")["records"]
        graded = prepare.read(GENERATED / f"{stem}_graded.json")["records"]
        records = []
        for input_row, fit, result in zip(inputs["packets"], sealed, graded):
            inference = {}
            for model in run.MODELS:
                primary = fit["primary"][model]
                audits = fit["audit"][model]
                held = result["detail"][model]
                projected = fit["inferred"][model]
                caps = cap_count(primary, audits)
                if "primary" in held:
                    caps += cap_count(held["primary"], held["audit"])
                stats = dict(status=projected["status"], complete=projected["complete"],
                             forced=len(projected["forced"]), bound=projected["bound"], aliases=projected["aliases"],
                             joint=held["status"], caps=caps, primary_nodes=primary["nodes"],
                             audit_nodes=audits["nodes"], training_negatives=len(audits["queries"]))
                if "primary" in held:
                    stats["primary_nodes"] += held["primary"]["nodes"]
                    stats["audit_nodes"] += held["audit"]["nodes"]
                stats["uncertified_queries"] = len(audits["queries"]) - sum(
                    cell["status"] == "UNSAT" for cell in audits["results"])
                inference[model] = stats
            records.append(dict(case=input_row["case"], arm=input_row["arm"], models=inference,
                                lengths=[window["length"] for window in input_row["windows"]],
                                distinct=len({g for window in input_row["windows"][:6]
                                              for g in window["glyphs"]}),
                                predictions=fit["predictions"], grade=result["grades"],
                                qualified=result["qualified"], uncertain=result["uncertain"],
                                cpu=result["charged"]))
        editions[edition] = records
    prepare.write(RESULTS / "primary.json", dict(time=prepare.utc(), editions=editions))


def manifest():
    files = [
        GENERATED / "primary_inputs.json",
        GENERATED / "primary_protocol_frozen.md",
        GENERATED / "ambiguity_witnesses.json",
        GENERATED / "primary_freeze.sha256",
        *(GENERATED / f"{cohort}_{edition}_{kind}.json"
          for cohort in ("primary", "open", "menu", "prediction", "novel")
          for edition in prepare.ALPHABET
          for kind in ("input", "answer", "sealed")),
        *(GENERATED / f"primary_{edition}_graded.json" for edition in prepare.ALPHABET),
        *(GENERATED / f"{cohort}_{edition}_sealed.json"
          for edition in prepare.ALPHABET for cohort in ("relaxed", "reset")),
        *(GENERATED / f"alphabet_EN_{kind}.json" for kind in ("input", "answer", "sealed")),
        *(GENERATED / f"{name}_freeze.sha256" for name in
          ("followup", "menu", "prediction", "relaxed", "alphabet", "repair", "hall", "novel", "ambiguity", "reset")),
    ]
    bulk = {str(path.relative_to(prepare.ROOT)): dict(sha256=prepare.sha(path.read_bytes()),
                                                     bytes=path.stat().st_size)
            for path in files}
    scripts = {str(path.relative_to(prepare.ROOT)): prepare.sha(path.read_bytes())
               for path in sorted(prepare.HERE.iterdir()) if path.is_file()}
    receipts = {path.name: dict(bytes=path.stat().st_size, sha256=prepare.sha(path.read_bytes()))
                for path in sorted(RESULTS.iterdir()) if path.name != "manifest.json"}
    assert all(value["bytes"] < (1 << 20) for value in receipts.values())
    assert sum(value["bytes"] for value in receipts.values()) < (5 << 20)
    prepare.write(RESULTS / "manifest.json",
                  dict(time=prepare.utc(), bulk=bulk, scripts=scripts, compact_before_manifest=receipts))


def print_summary():
    primary_rows = prepare.read(RESULTS / "primary.json")["editions"]
    for edition, rows in primary_rows.items():
        for arm in prepare.ARMS:
            picked = [row for row in rows if row["arm"] == arm]
            lo = min(length for row in picked for length in row["lengths"])
            hi = max(length for row in picked for length in row["lengths"])
            evidence = [g["score"] for row in picked for g in row["grade"] if g["score"] is not None]
            print(edition, arm, f"qualified {sum(r['qualified'] for r in picked)}", "length", (lo, hi),
                  "contexts", len(evidence), sum(e["correct"] for e in evidence),
                  sum(e["physical_units_equal"] for e in evidence),
                  "cpu", round(sum(r["cpu"] for r in picked), 4))
            for model in run.MODELS:
                cells = [row["models"][model] for row in picked]
                aliases = [cell["aliases"] for cell in cells if cell["aliases"] is not None]
                print(model, "training", Counter(cell["status"] for cell in cells),
                      "joint", Counter(cell["joint"] for cell in cells),
                      "caps", sum(cell["caps"] for cell in cells),
                      "aliases", (min(aliases), median(aliases), max(aliases)) if aliases else None,
                      "base/audit nodes", sum(c["primary_nodes"] for c in cells),
                      sum(c["audit_nodes"] for c in cells))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("primary", "summary", "manifest"))
    args = parser.parse_args()
    {"primary": primary, "summary": print_summary, "manifest": manifest}[args.stage]()
