"""Regenerate synthetic input bytes and check them against the frozen receipts."""

import argparse
import hashlib
import json
import random
from time import perf_counter

import common as c
import factorial as f
import generate as g
import opaque as o


COHORTS = {
    "main": (104001000, 16, g.build_packet),
    "weighted": (104002000, 16, g.build_packet),
    "opaque": (104003000, 32, o.make_packet),
    "exact_rank": (104004000, 32, o.make_packet),
}


def standard(cohort):
    base, packets, build = COHORTS[cohort]
    result = {stage: {} for stage in ("training", "holdout", "answers")}
    for i in range(packets):
        seeds = [base + 16 * i + role for role in range(5)]
        for stage, contents in zip(result.values(), build(seeds)):
            stage[f"p{i:02d}"] = contents
    return result


def factorial():
    train, test = {}, {}
    for i in range(f.PACKETS):
        key = f"p{i:02d}"
        seeds = [104005000 + 16 * i + role for role in range(4)]
        source = o.OpaqueSource(seeds, 0.6)
        variants, _ = source.generate_tree()
        class_paths = [body.classes for body in variants]
        rng = random.Random(seeds[3])
        uniforms = [[rng.random() for _ in range(k)] for k in c.LENGTHS]
        train_cells, test_cells = {}, {}
        for name in f.MENUS:
            shared, exponent = name.split("_")
            symbols = f.emit(class_paths, source.groups, uniforms, {"uniform": 0, "zipf": 0.6}[exponent], shared == "shared")
            train_cells[name], test_cells[name] = symbols[:6], symbols[6:]
        train[key] = {"phase": source.phase, "chart": source.chart, "cells": train_cells}
        test[key] = {"traces": class_paths, "seeds": seeds, "cells": test_cells}
    return {"training": train, "holdout": test}


def replay(cohort, materialize):
    started, wall = c.utc(), perf_counter()
    metadata = c.load(c.receipt(cohort, "inputs"))["files"]
    inputs = factorial() if cohort == "factorial" else standard(cohort)
    files = {}
    for stage, payload in inputs.items():
        encoded = (json.dumps(payload, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")
        fingerprints = {"sha256": hashlib.sha256(encoded).hexdigest(), "bytes": len(encoded)}
        assert fingerprints == metadata[stage], (cohort, stage)
        files[stage] = fingerprints
        if materialize:
            path = c.datafile(cohort, stage)
            if path.exists():
                c.verify(path, fingerprints)
            else:
                c.save(path, payload)
    return {"started_utc": started, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall, "files": files}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", choices=(*COHORTS, "factorial", "all"))
    parser.add_argument("--materialize", action="store_true", help="recreate missing generated inputs")
    parser.add_argument("--record", action="store_true", help="write a new compact regeneration receipt")
    opts = parser.parse_args()
    if opts.materialize:
        c.GENERATED.mkdir(parents=True, exist_ok=True)
    cohorts = (*COHORTS, "factorial") if opts.cohort == "all" else (opts.cohort,)
    results = {name: replay(name, opts.materialize) for name in cohorts}
    if opts.record:
        c.save(c.receipt("replay", "input_hashes"), results)
    print(f"Verified generated fingerprints for {len(results)} cohorts and {sum(len(x['files']) for x in results.values())} files")
