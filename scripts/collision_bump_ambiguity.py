"""Exact inverse multiplicity of the collision-bump family; synthetic inputs only."""
import argparse
import ast
import hashlib
import itertools
import json
from pathlib import Path
import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/collision_bump_ambiguity_v1"


def encode(plain, key, n, initial=0):
    last, previous, output = initial, None, []
    for i, p in enumerate(plain):
        raw = (p + last + key[i % len(key)]) % n
        current = (raw + 1) % n if raw == previous else raw
        output.append(current)
        last, previous = p, current
    return tuple(output)


def opportunities(cipher, n):
    return [i for i in range(1, len(cipher)) if cipher[i] == (cipher[i - 1] + 1) % n]


def preimages(cipher, key, n, initial=0):
    if any(a == b for a, b in zip(cipher, cipher[1:])):
        return
    positions = opportunities(cipher, n)
    for choice in itertools.product((0, 1), repeat=len(positions)):
        correction = dict(zip(positions, choice))
        last, plain = initial, []
        for i, c in enumerate(cipher):
            p = (c - correction.get(i, 0) - last - key[i % len(key)]) % n
            plain.append(p)
            last = p
        yield tuple(plain)


def controls(protocol):
    start = time.monotonic()
    words_checked = fibers_checked = 0
    for n, length in protocol["finite_cases"]:
        words = list(itertools.product(range(n), repeat=length))
        for key in words:  # All unrestricted length-L key schedules.
            for initial in range(n):
                fibers = {}
                for plain in words:
                    c = encode(plain, key, n, initial)
                    assert all(a != b for a, b in zip(c, c[1:]))
                    fibers.setdefault(c, set()).add(plain)
                    words_checked += 1
                for c, originals in fibers.items():
                    inverse = set(preimages(c, key, n, initial))
                    assert inverse == originals
                    assert len(inverse) == 2 ** len(opportunities(c, n))
                    fibers_checked += 1
            assert time.monotonic() - start < protocol["budget_seconds"]
    support_checks, maximums = 0, []
    for n in protocol["support_moduli"]:
        maximum = 0
        for mask in range(1 << n):
            support = [p for p in range(n) if mask >> p & 1]
            predicted = all((p + 1) % n not in support for p in support)
            observed = True
            # All translations reduce to the relative previous-cipher position.
            for previous in range(n):
                output = [(p + 1) % n if p == previous else p for p in support]
                observed &= len(set(output)) == len(support)
            assert observed == predicted
            if observed:
                maximum = max(maximum, len(support))
            support_checks += 1
        assert maximum == n // 2
        maximums.append([n, maximum])
    assert time.monotonic() - start < protocol["budget_seconds"]
    return {"plaintext_words_checked": words_checked, "exact_inverse_fibers_checked": fibers_checked,
            "restricted_supports_checked": support_checks, "maximum_universally_injective_support": maximums}


def witness(protocol):
    n, key, length = 83, protocol["witness_key"], protocol["witness_length"]
    u = (key[0] - key[1]) % n
    v = (u + 1) % n
    left = (0,) + tuple(u if i % 2 == 0 else v for i in range(length - 1))
    right = (0,) + tuple(v if i % 2 == 0 else u for i in range(length - 1))
    cipher = encode(left, key, n)
    assert left != right and cipher == encode(right, key, n)
    public_path = ROOT / protocol["public_source_path"]
    tree = ast.parse(public_path.read_text(encoding="utf-8"))
    function = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "enc_pt_p4_fix")
    # Execute only the already inspected encoder body, without its imports/battery.
    assert not any(isinstance(x, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for x in ast.walk(function))
    scope = {"N": 83, "__builtins__": {"enumerate": enumerate}}
    module = ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[]))
    exec(compile(module, str(public_path), "exec"), scope)
    public = scope["enc_pt_p4_fix"]
    assert tuple(public(left, key, None)) == cipher == tuple(public(right, key, None))
    return {"modulus": n, "key": key, "plaintext_left": left, "plaintext_right": right,
            "common_ciphertext": cipher, "public_encoder_agrees": True,
            "opportunity_count": len(opportunities(cipher, n))}


def fetch_source(protocol):
    manifest = json.loads((OUT / "SOURCE.json").read_text())
    path = ROOT / protocol["public_source_path"]
    if path.exists():
        data = path.read_bytes()
    else:
        data = urlopen(manifest["url"], timeout=30).read()
        assert len(data) == manifest["size_bytes"]
        assert hashlib.sha256(data).hexdigest() == manifest["sha256"]
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(data)
    assert hashlib.sha256(data).hexdigest() == manifest["sha256"]
    print("Verified exact public source; no experiment run.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch-source", action="store_true")
    args = parser.parse_args()
    protocol_raw = (OUT / "PROTOCOL.json").read_bytes()
    protocol = json.loads(protocol_raw)
    if args.fetch_source:
        fetch_source(protocol)
        return
    for path, expected in protocol["source_sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected
    result = {"status": "PASS_EXACT_AMBIGUITY_CHECKS", "controls": controls(protocol),
              "witness": witness(protocol), "historical_derivation": {
                  "opportunities_by_body": protocol["historical_opportunity_counts"],
                  "total_opportunities": sum(protocol["historical_opportunity_counts"]),
                  "full_alphabet_preimage_collections_per_fixed_key": 2 ** sum(protocol["historical_opportunity_counts"]),
                  "scope": "Arithmetic consequence of previously recorded counts under marker-separated bodies and unbumped first outputs. No Eye input read or decrypted."},
              "protocol_sha256": hashlib.sha256(protocol_raw).hexdigest()}
    rendered = (json.dumps(result, indent=2) + "\n").encode()
    target = OUT / "RESULT.json"
    if target.exists():
        assert target.read_bytes() == rendered, "Preserve the existing result."
    else:
        with target.open("xb") as handle:
            handle.write(rendered)
    print(rendered.decode(), end="")


if __name__ == "__main__":
    main()
