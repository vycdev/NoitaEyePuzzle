"""Give the native repair only supplied positions and legal proposal rows."""
from fm1577_common import encrypt, legal
from px1695_runtime import REPAIR, external, read, success
from ss1686_moves import adapter

REPAIR_SECONDS = 600
REPAIR_SEED = 1695000701


def score(problem, key):
    actual = encrypt(problem["crib"], key["q"], key["T"], problem["sites"])
    leading = hits = 0
    for got, expected in zip(actual, problem["ciphertext"], strict=True):
        matched = [x == y for x, y in zip(got, expected, strict=True)]
        leading += matched.index(False) if False in matched else len(matched)
        hits += sum(matched)
    return [leading, hits]


def key_only(key):
    return {field: key[field] for field in ("q", "T")}


def prefix_problem(packet):
    return adapter(packet) | {"sites": packet["sites"]}


def write_problem(problem, proposal, path):
    n, a = problem["n"], problem["a"]
    assert sorted(proposal["q"]) == list(range(n)) and len(proposal["T"]) == a
    sites = problem["sites"]
    assert all(legal(row, x, sites, "L1249", n) for x, row in enumerate(proposal["T"]))
    ranks = proposal.get("ranks") or [dict(top=[]) for _ in range(a)]
    assert len(ranks) == a
    lines = [[n, a, len(problem["crib"])], sites]
    for letters, glyphs in zip(problem["crib"], problem["ciphertext"], strict=True):
        assert len(letters) == len(glyphs) and all(0 <= x < a for x in letters)
        assert all(0 <= g < n for g in glyphs)
        lines.extend(([len(letters)], letters, glyphs))
    lines.extend((proposal["q"], *proposal["T"]))
    for x, rank in enumerate(ranks):
        options = [choice["row"] for choice in rank["top"]]
        assert len(options) <= 8 and all(legal(row, x, sites, "L1249", n) for row in options)
        lines.extend(([len(options)], *options))
    path.write_text("".join(" ".join(map(str, row)) + "\n" for row in lines))


def native(problem, proposal, directory, label, end, *, auditing=None):
    from px1695_runtime import awake

    payload, output = (directory / f"{label}.{suffix}" for suffix in ("prefix.txt", "native.json"))
    write_problem(problem, proposal, payload)
    cap = end - awake()
    if auditing is None:
        seconds = min(REPAIR_SECONDS, cap - 4)
        command = (REPAIR, "solve", payload, output, seconds, REPAIR_SEED)
        cap = min(cap, seconds + 4)
    else:
        command = (REPAIR, "audit", payload, output, *auditing)
    timing = external(command, label, cap, directory)
    success(timing)
    result = read(output)
    assert result["initial"] == score(problem, proposal)
    if auditing is None:
        assert result["final"] == score(problem, result) and result["final"] >= result["initial"]
        n = problem["n"]
        assert sorted(result["q"]) == list(range(n))
        assert all(legal(row, x, problem["sites"], "L1249", n) for x, row in enumerate(result["T"]))
    return result, timing, payload, output
