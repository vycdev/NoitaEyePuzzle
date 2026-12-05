"""Verify W409 seals and finite decision scopes, then record regeneration digests."""

import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
BULK = ROOT / "generated/work_W409"
OUT = ROOT / "results/work/W409"
NOTE = ROOT / "notes/work/WORK_W409.md"
SEALED = {"primary": "score.py", "power": "power.py", "allograph": "allograph.py", "crossfit": "crossfit.py",
          "cuts": "cuts.py", "prose": "prose.py", "twins": "twins.py", "cutbank": "cutbank.py", "frequency": "frequency.py"}
HEADINGS = ("power", "allograph", "crossfit", "cuts", "geometry", "prose", "lexical", "anchors", "global",
            "twins", "cutbank", "frequency")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(parent, name):
    return json.loads((parent / f"{name}.json").read_bytes())


def pin(path):
    return {"bytes": path.stat().st_size, "sha256": digest(path)}


def protocol_pins():
    note = NOTE.read_text(encoding="utf-8")
    primary = note.split("## Test as fixed before running\n")[1].split("\n### ")[0]
    result = {"primary": hashlib.sha256(primary.encode()).hexdigest()}
    for number, stage in enumerate(HEADINGS, 1):
        start = note.index("\n", note.index(f"### Follow-up {number} — ")) + 1
        segment = note[start:].split("\n### ")[0].split("\n## ")[0]
        result[stage] = hashlib.sha256(segment.encode()).hexdigest()
    return result


def verify_seals(receipts):
    count = 0
    for prefix, script in SEALED.items():
        seal = load(BULK, f"{prefix}_seal")
        report = receipts[prefix]
        assert seal == report["seal"], prefix
        for key in ("scores", "views"):
            assert seal[f"{key}_sha256"] == digest(BULK / f"{prefix}_{key}.json"), (prefix, key)
        pin_key = "scorer_sha256" if prefix == "primary" else "score_sha256"
        assert seal[pin_key] == digest(HERE / "score.py"), prefix
        if prefix != "primary":
            assert seal[f"{prefix}_sha256"] == digest(HERE / script), prefix
        assert report["answers_sha256"] == digest(BULK / f"{prefix}_answers.json"), prefix
        count += 1
    for edition, seal in receipts["global"]["seals"].items():
        assert seal == load(BULK, f"global_{edition}_seal")
        for key in ("scores", "views"):
            assert seal[f"{key}_sha256"] == digest(BULK / f"global_{edition}_{key}.json")
        assert seal["code_sha256"] == digest(HERE / "global_decision.py")
        count += 1
    return count


def check_primary_rebuild():
    from generate import build
    from score import evaluate

    generated, answers = build()
    saved_views = load(BULK, "primary_views")
    saved_answers = load(BULK, "primary_answers")
    saved_answers.pop("protocol_sha256")
    assert generated == saved_views
    assert json.loads(json.dumps(answers)) == saved_answers
    original = load(BULK, "primary_scores")
    recomputed = {ticket: evaluate(bodies) for ticket, bodies in saved_views.items()}
    assert json.loads(json.dumps(recomputed)) == original
    return len(generated)


def menu_checks(reports):
    primary = reports["primary"]
    observed = {(row["edition"], row["dose"], row["arm"]): row for row in primary["summary"]}
    for edition in ("EN", "FI"):
        for dose in (25, 50):
            for arm in ("edge", "interior", "shuffled"):
                rows = [r for r in primary["tickets"] if (r["edition"], r["dose"], r["arm"]) == (edition, dose, arm)]
                assert len(rows) == 16
                joint = sum(all(row["mode"]["edges"]) for row in rows)
                truth = sum(all(row["mode"]["edges"]) and all(side["true_holdout_hits"] for side in row["truth"]) for row in rows)
                assert (joint, truth) == (observed[edition, dose, arm]["edges"][2], observed[edition, dose, arm]["truth_supported_joint"])
    power = {(row["edition"], row["dose"], tuple(row["split"])): row for row in reports["power"]["summary"]}
    scope = {"primary_50": {}, "twelve_body_50": {}, "crossfit_50": {}, "prose": {}, "unanchored_global": {}}
    for edition in ("EN", "FI"):
        main = observed[edition, 50, "edge"]
        scope["primary_50"][edition] = main["truth_supported_joint"] >= 12 and all(
            observed[edition, 50, arm]["edges"][2] <= 2 for arm in ("interior", "shuffled"))
        claim = power[edition, 50, (6, 6)]
        scope["twelve_body_50"][edition] = claim["truth_supported_joint"] >= 12 and all(
            row[2] <= 2 for arm, row in claim["by_arm"].items() if arm != "edge")
        chosen = [row for row in reports["crossfit"]["summary"] if row["edition"] == edition]
        scope["crossfit_50"][edition] = any(row["arm"] == "edge" and row["truth_supported_joint"] >= 18 for row in chosen) and all(
            row["crossfit"] <= 3 for row in chosen if row["arm"] != "edge")
        scope["prose"][edition] = {row["regime"]: row["scope_pass"] for row in reports["prose"]["summary"] if row["edition"] == edition}
        grouped = [row for row in reports["global"]["rows"] if row["edition"] == edition]
        scope["unanchored_global"][edition] = sum(row["status"] == "absent" for row in grouped if row["arm"] == "compressed")
    assert scope["primary_50"] == {"EN": False, "FI": True}
    assert scope["twelve_body_50"] == {"EN": True, "FI": True}
    assert scope["crossfit_50"] == {"EN": False, "FI": True}
    assert all(value is False for value in scope["prose"]["EN"].values())
    assert scope["unanchored_global"] == {"EN": 12, "FI": 8}
    return scope


def manifest():
    protocols = protocol_pins()
    receipts = {name: load(OUT, name) for name in protocols}
    for name, value in protocols.items():
        assert receipts[name]["protocol_sha256"] == value, name
    checked = verify_seals(receipts)
    primary = check_primary_rebuild()
    scope = menu_checks(receipts)
    files = sorted(OUT / f"{name}.json" for name in protocols)
    assert all(path.stat().st_size < 1024**2 for path in files)
    tools = sorted(HERE.glob("*.py"))
    for path in tools:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    shared = [ROOT / f"scripts/work/W363/{name}.py" for name in ("corpus", "local_corpus", "run", "model")]
    books = [ROOT / "data/reference_texts" / name for name in ("kalevala_english_pg5186.txt", "kalevala_finnish_pg7000.txt",
                                                              "kalevala_manifest.json")]
    books += [BULK / "prose_pg2591.txt", ROOT / "data/raw/gutenberg_45046_finnish.txt"]
    bulk = sorted(path for path in BULK.glob("*.json") if path.is_file())
    inputs = {str(path.relative_to(ROOT)): pin(path) for path in books}
    receipts_by_path = {str(path.relative_to(ROOT)): pin(path) for path in files}
    times = {path.stem: path.read_text().strip() for path in sorted(BULK.glob("*.txt"))
             if path.name != "prose_pg2591.txt"}
    protocol_scripts = ["generate.py", "score.py", "audit.py", "power.py build", "power.py score", "power_audit.py",
                        "allograph.py build", "allograph.py score", "allograph.py audit", "crossfit.py build", "crossfit.py score",
                        "crossfit_audit.py", "cuts.py build", "cuts.py score", "cuts.py audit", "geometry.py", "prose.py build",
                        "prose.py score", "prose.py audit", "lexical.py", "anchors.py", "global_decision.py build",
                        "global_decision.py EN", "global_decision.py FI", "global_decision.py audit", "twins.py build", "twins.py score",
                        "twins.py audit", "cutbank.py build", "cutbank.py score", "cutbank.py audit", "frequency.py build",
                        "frequency.py score", "frequency.py audit", "verify.py manifest"]
    record = {"python": sys.version.split()[0], "verified_utc": subprocess.check_output(
                  ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip(),
              "seals_verified": checked, "primary_regenerated_tickets": primary, "finite_scope_checks": scope,
              "protocol_sha256": protocols, "recorded_utc": times, "sources": inputs,
              "scripts": {str(path.relative_to(ROOT)): pin(path) for path in tools + shared},
              "receipts": receipts_by_path, "bulk_json": {str(path.relative_to(ROOT)): pin(path) for path in bulk},
              "working_directory": "repository root with fresh generated/work_W409 and results/work/W409 directories",
              "setup": ["mkdir -p generated/work_W409 results/work/W409",
                        "curl --fail --location --output generated/work_W409/prose_pg2591.txt https://www.gutenberg.org/cache/epub/2591/pg2591.txt"],
              "regenerate_in_order": [f"python3 -B scripts/work/W409/{command}" for command in protocol_scripts],
              "reproduction_notes": ["Regenerate the final canonical cut-bank seal. The prior seal is a preserved diagnostic.",
                                     "Wall-clock fields and CPU-capped proof replay statuses can vary by machine.",
                                     "The timestamp files record this run and need not be recreated to reproduce any score."]}
    text = json.dumps(record, indent=2, ensure_ascii=False) + "\n"
    new_size = len(text.encode())
    total = sum(item["bytes"] for item in receipts_by_path.values()) + new_size
    assert new_size < 1024**2 and total < 5 * 1024**2
    (OUT / "manifest.json").write_text(text, encoding="utf-8")
    print(f"Verified {checked} seals, {primary} regenerated primary tickets and {len(files) + 1} compact receipts ({total:,} bytes).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("manifest",))
    parser.parse_args()
    manifest()
