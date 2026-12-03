"""Reproduce the fixture bytes and check that selected solvers read only their disclosures."""

import argparse
from hashlib import sha256
from pathlib import Path
import runpy
import subprocess
import sys
from time import process_time

import settings
from common import canonical

from verify_bundle import COHORTS, CORPORA


def guard_inputs(allowed):
    seen = set()

    def audit(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes)):
            return
        path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0])
        if path.suffix not in (".json", ".csv", ".txt", ".tsv", ".md"):
            return
        resolved = path.resolve()
        if not resolved.is_relative_to(settings.ROOT):
            return
        assert resolved in allowed, f"undeclared input: {resolved}"
        seen.add(str(resolved.relative_to(settings.ROOT)))

    sys.addaudithook(audit)
    return seen


def fixture(cohort):
    fixtures = list(COHORTS)
    previous = fixtures[:fixtures.index(cohort)]
    recorded_paths = {
        settings.GENERATED / f"{cohort}_{kind}.json" for kind in ("public", "omitted")
    }
    allowed = set(CORPORA.values()) | {
        settings.GENERATED / f"{name}_omitted.json" for name in previous
    }
    seen = guard_inputs(allowed)
    captured = {}

    def compare_output(path, data):
        assert path in recorded_paths and path not in captured
        raw = canonical(data) + b"\n"
        allowed.add(path)
        assert raw == path.read_bytes()
        allowed.remove(path)
        captured[path] = sha256(raw).hexdigest()

    settings.write_json = compare_output
    script = settings.ROOT / "scripts/work/W145" / COHORTS[cohort][0]
    start = process_time()
    sys.argv = [str(script)]
    runpy.run_path(str(script), run_name="__main__")
    assert captured.keys() == recorded_paths
    return {"cohort": cohort, "reproduced": {path.name: sha for path, sha in captured.items()},
            "checked_paths": sorted(seen), "cpu_seconds": process_time() - start}


def checker(cohort):
    public_path = settings.GENERATED / f"{cohort}_public.json"
    allowed = {public_path}
    seen = guard_inputs(allowed)
    first = process_time()
    public = settings.read_json(public_path)
    if cohort == "main":
        from screen import solve_packets
        run = solve_packets(public["packets"], separate_cpu=0)
        selected = ("menu", "joined", "predictions")
    elif cohort == "alias":
        from edit_screen import run as edit_run
        run = edit_run(public)
        selected = ("menu", "charts", "winner", "predictions")
    else:
        raise ValueError(f"No checker replay declared for {cohort}")
    assert seen == {str(public_path.relative_to(settings.ROOT))}
    checker_paths = sorted(seen)
    seal_path = settings.GENERATED / f"{cohort}_seal.json"
    allowed.add(seal_path)
    previous = settings.read_json(seal_path)
    assert previous["packets"].keys() == run["packets"].keys()
    for label, recorded in previous["packets"].items():
        assert all(canonical(recorded[field]) == canonical(run["packets"][label][field]) for field in selected)
    return {"cohort": cohort, "selected_fields": selected, "checked_paths_during_solver": checker_paths,
            "packets": len(run["packets"]), "cpu_seconds": process_time() - first}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", choices=tuple(COHORTS))
    parser.add_argument("--checker", choices=("main", "alias"))
    args = parser.parse_args()
    if args.fixture or args.checker:
        record = fixture(args.fixture) if args.fixture else checker(args.checker)
        print(canonical(record).decode())
        return
    results = {"fixtures": [], "checkers": []}
    for options, key in (([("--fixture", name) for name in COHORTS], "fixtures"),
                         ([("--checker", name) for name in ("main", "alias")], "checkers")):
        for mode, name in options:
            run = subprocess.run([sys.executable, "-B", __file__, mode, name], check=True,
                                 text=True, capture_output=True)
            import json
            results[key].append(json.loads(run.stdout.splitlines()[-1]))
    path = settings.RESULTS / "reproduction_receipt.json"
    settings.write_json(path, results)
    print(f"{len(results['fixtures'])} byte-identical fixture pairs; "
          f"{sum(x['packets'] for x in results['checkers'])} repeated public-only decisions")


if __name__ == "__main__":
    main()
