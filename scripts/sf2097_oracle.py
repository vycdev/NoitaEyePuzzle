"""Enumerate the physical and encoded key sets across fixed sizes and their union."""
from hashlib import sha256
from time import process_time

from jc1962_cases import absent_letters, replay_class
from jc1962_toys import toy_encode
from jl1966_model import next_key
from sb2005_oracle import fingerprint, independent_decode, physical_keys, toy
from sf2097_model import build

SEED = 2097000
LAYOUTS = ((4, 3, 2, 1), (4, 3, 3, 2), (5, 3, 2, 2), (5, 4, 2, 1),
           (5, 4, 3, 3), (6, 3, 2, 2))


def encoded_keys(case, absent, check):
    model = build(case, "second")
    found = {}
    try:
        while (key := next_key(model, check)) is not None:
            reset, sites, move = (key[name] for name in ("q", "sites", "separator_row"))
            plain = independent_decode(case, reset, sites, move)
            assert plain == key["plaintext"]
            assert toy_encode(sites, reset, move, plain) == case["ciphertext"]
            identity = fingerprint(reset, sites, move)
            assert identity not in found
            found[identity] = replay_class(plain, absent)
            model.block_joint_key(reset, move, sites)
    finally:
        model.solver.delete()
    return found


def audit(check, base_seed=SEED):
    start = process_time()
    rows = []
    for i, layout in enumerate(LAYOUTS * 2):
        check()
        case, _ = toy(base_seed + i, layout)
        absent = sorted(absent_letters(case))
        low, high = 2, case["n"] - 1
        union = {}
        sizes = {}
        for k in range(low, high + 1):
            check()
            fixed = dict(case, width=k)
            raw = physical_keys(fixed)
            canonical = {key: plain for key, plain in raw.items() if key[1][-1] == 0
                         and all(key[1][a] < key[1][b] for a, b in zip(absent, absent[1:]))}
            encoded = encoded_keys(fixed, absent, check)
            assert encoded == canonical, (i, k, len(encoded), len(canonical))
            assert not (encoded.keys() & union.keys())
            union.update(encoded)
            sizes[k] = len(encoded)
        ranged = encoded_keys(dict(case, width=[low, high]), absent, check)
        assert union == ranged, (i, len(union), len(ranged))
        assert sizes[layout[2]]
        rows.append(dict(seed=base_seed+i, layout=layout, by_size=sizes, union=len(union),
                         keyset_sha256=sha256(repr(sorted(union.items())).encode()).hexdigest()))
    assert any(sum(count > 0 for count in row["by_size"].values()) > 1 for row in rows)
    return dict(status="PASS", rows=rows, fixed_comparisons=sum(len(row["by_size"]) for row in rows),
                legal_keys=sum(row["union"] for row in rows), cpu_s=round(process_time()-start, 6))
