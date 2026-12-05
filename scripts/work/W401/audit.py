"""Check model nesting, saved geometry agreement, and the W401 artifact budget."""

import hashlib
import json
from collections import defaultdict
from geometry import ATLAS, JSON_CARRIER, OUTPUT, ROOT, load_geometry, write_json
from relax import design_matrix
from screen import equation_rows


def substitute(columns, spec):
    out = []
    for row in columns:
        vector = defaultdict(int)
        for index, coefficient in row.items():
            target = spec[index]
            if target is not None:
                vector[target] = (vector[target] + coefficient) % 83
        out.append({i: value for i, value in vector.items() if value})
    return out


def embedding_checks(geometry):
    keys, _, broad = design_matrix(geometry, "E")
    checks = 0
    for clock in ("body", "row"):
        for p in range(1, 37):
            def periodic(key):
                if key[0] == "offset":
                    return p + key[1]
                if clock == "body" and key[0] == "body":
                    return key[1] % p
                if clock == "row" and key[0] == "panel_row":
                    return key[2] % p
                return None

            assert substitute(broad, [periodic(key) for key in keys]) == equation_rows(geometry, clock, p)
            checks += len(broad)
    for design in "ABCD":
        other_keys, _, other = design_matrix(geometry, design)
        index = {k: i for i, k in enumerate(other_keys)}
        mapped = []
        for key in keys:
            if key[0] == "panel_row" and design in "BC":
                mapped.append(index.get(("row", key[-1])))
            else:
                mapped.append(index.get(key))
        assert substitute(broad, mapped) == other
        checks += len(broad)
    return checks


def read(name):
    return json.loads((OUTPUT / name).read_text())


def compare_split():
    main = read("split_design.json")["settings"]
    original = read("split_design_initial_prefix.json")["settings"]
    second = read("replay_split.json")["settings"]
    assert len(main) == len(second) == 72
    assert len(original) == 11
    for x, y in zip(main, second):
        assert all(x[k] == y[k] for k in ("clock", "period", "greedy_max", "upper_bound"))
    for x, y in zip(main, original):
        assert all(x[k] == y[k] for k in ("clock", "period", "greedy_max", "upper_bound", "best_split"))
    return len(main), len(original)


def file_record(path):
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    geometry = load_geometry()
    nesting = embedding_checks(geometry)
    split, prefix = compare_split()
    sources = [JSON_CARRIER, ROOT / "data/derived/trigrams.csv", ATLAS,
               ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"]
    artifacts = sorted(p for p in OUTPUT.iterdir() if p.is_file() and p.name != "audit.json")
    manifest = [file_record(path) for path in artifacts]
    result = {"input_manifest": [file_record(path) for path in sources],
              "script_manifest": [file_record(path) for path in sorted((ROOT / "scripts/work/W401").glob("*.py"))],
              "result_manifest_excludes_self": manifest, "embedding_equations": nesting,
              "split_settings": split, "split_prefix_agreement": prefix}
    audit = write_json("audit.json", result)
    paths = artifacts + [audit]
    assert all(f.stat().st_size < 1024 * 1024 for f in paths)
    assert sum(f.stat().st_size for f in paths) < 5 * 1024 * 1024
    print("embeddings", nesting, "files", len(paths), "bytes", sum(p.stat().st_size for p in paths),
          "max result bytes", max(p.stat().st_size for p in paths))


if __name__ == "__main__":
    main()
