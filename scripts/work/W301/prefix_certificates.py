"""Direct prefix and saturation proofs for the two closest lower endpoints."""
from argparse import ArgumentParser
from itertools import combinations
import time

from decision_runner import (BULK, OUT, decision, eye, groups_at, literal_legal, model,
                             read_json, save, utc)


def raw_bare():
    start = time.process_time()
    routes = eye()
    pivot, = (BULK / "first5_bare17.proof").read_bytes()
    remaining = set(range(83)) - {pivot}
    evidence = {}
    for route, bodies in routes.items():
        groups = groups_at(bodies, 5)
        pairs, legal = [], []
        for b in sorted(remaining):
            assert time.process_time() - start < 40
            pair = tuple(sorted((pivot, b)))
            if literal_legal(bodies, groups, pair, 2):
                pairs.append(b)
        for b, c in combinations(sorted(remaining), 2):
            assert time.process_time() - start < 40
            if literal_legal(bodies, groups, tuple(sorted((pivot, b, c))), 2):
                legal.append((b, c))
        evidence[route] = {"legal_partners": pairs, "legal_triples": legal,
                           "pairs_tested": 82, "triples_tested": 3321}
    assert evidence["physical"] == evidence["csv"] and not evidence["csv"]["legal_triples"]
    payload = {"utc": utc(), "pivot": pivot, "evidence": evidence,
               "python_cpu": time.process_time() - start}
    save("first5_bare_prefix", payload)
    print(payload, flush=True)


def saturation(arm):
    start = time.process_time()
    width, e, size = {"first5": (5, 9, 63), "first9": (9, 7, 57)}[arm]
    routes = eye()
    groups = groups_at(routes["csv"], width)
    past = read_json(OUT / f"{arm}_inputs.json")
    clique = set(past["strict_clique"])
    assert len(clique) == size
    checked = {}
    for route, bodies in routes.items():
        count = 0
        for pair in combinations(sorted(clique), 2):
            assert not literal_legal(bodies, groups, pair, 1)
            count += 1
        checked[route] = count
    name = f"{arm}_clique_e{e}"
    setup = model(name, 83, 27, [(-1, 4, [int(a in clique) for a in range(83)])])
    result = decision(name, arm, 83, 27, e, 90, 90, routes, groups, setup)
    assert result["decision"] != "YES"
    result["literal_strict_pair_checks"] = checked
    result["python_cpu_total"] = time.process_time() - start
    if result["decision"] == "NO":
        proof = (BULK / f"{name}.proof").read_bytes()
        result["root_opcode"] = proof[0]
    save(name, result)
    print(name, result["decision"], result["search_cpu"], result.get("replay_cpu"),
          result.get("proof_nodes"), result.get("root_opcode"), flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("bare", "first5", "first9"))
    args = parser.parse_args()
    if args.stage == "bare":
        raw_bare()
    else:
        saturation(args.stage)


if __name__ == "__main__":
    main()
