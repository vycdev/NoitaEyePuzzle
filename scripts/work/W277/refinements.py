"""Resolve literal-opening reset refinements by exact witness and obstruction propagation."""

from argparse import ArgumentParser
from collections import Counter
import hashlib
from itertools import combinations, product
import json
from threading import Timer
import time

from pysat.card import CardEnc, EncType
from pysat.solvers import Glucose4, Minisat22

from bags import BitStarts, BULK, DomainStarts, OffsetOracle, OUT
from bags import csv_bodies, physical_bodies, read_json, vectors
from cover import witness
from fixtures import literal_domains
from interface import load_menu, mask


def partitions(sequence):
    if not sequence:
        yield ()
        return
    first, *rest = sequence
    for part in partitions(rest):
        yield ((first,), *part)
        for i, block in enumerate(part):
            yield ((first, *block), *part[:i], *part[i + 1:])


def canonical(groups):
    return tuple(sorted(tuple(sorted(group)) for group in groups))


def policies(base):
    return {canonical(block for part in item for block in part)
            for item in product(*(tuple(partitions(group)) for group in base))}


def pair_mask(policy, pair_index):
    return mask(pair_index[pair] for group in policy for pair in combinations(group, 2))


def clauses_for(n, strict, exceptional, sizes=((4, 1), (5, 2))):
    groups = [*strict, *exceptional]
    terms = [[] for _ in range(n)]
    for j, bag in enumerate(groups, 1):
        for label in bag:
            terms[label].append(j)
    terms.append(list(range(1, len(strict) + 1)))
    terms.extend([j for j, bag in enumerate(exceptional, len(strict) + 1) if len(bag) == size]
                 for size, _ in sizes)
    cnf, top = [], len(groups)
    needs = [1] * n + [24] + [count for _, count in sizes]
    for choices, count in zip(terms, needs, strict=True):
        if len(choices) < count:
            return None
        section = CardEnc.equals(choices, bound=count, top_id=top, encoding=EncType.seqcounter)
        cnf.extend(section.clauses)
        top = max(top, section.nv)
    return cnf


def certified_sat(clauses, cutoff):
    witness_selected = None
    with Glucose4(bootstrap_with=clauses, with_proof=True) as solver:
        solver.conf_budget(18000)
        timer = Timer(min(12, max(0.1, cutoff - time.process_time())), solver.interrupt)
        timer.start()
        try:
            verdict = solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
            timer.join()
        if verdict is not None and verdict:
            witness_selected = set(solver.get_model())
        proof = solver.get_proof() if verdict is False else None
    return verdict, witness_selected, proof


def verify_rup(clauses, proof, cutoff):
    count = 0
    with Minisat22(bootstrap_with=clauses) as checker:
        for record in proof:
            if time.process_time() >= cutoff:
                return None
            if record.startswith("d "):
                continue
            terms = list(map(int, record.split()))
            assert terms[-1] == 0 and 0 not in terms[:-1]
            new = terms[:-1]
            status, _ = checker.propagate(assumptions=[-literal for literal in new])
            if status:
                return None
            count += 1
            if not new:
                return count
            checker.add_clause(new)
    return None


class Tests:
    def __init__(self, bodies, csv, strict, broad, optional, seeds, deadline):
        self.deadline = deadline
        self.bodies, self.csv = bodies, csv
        self.strict, self.broad, self.seeds = strict, broad, seeds
        self.mandatory = set(range(83)) - set(optional)
        self.strict_incidence = {a: [(bag, 1) for bag in strict if a in bag] for a in range(83)}
        self.broad_incidence = {a: [(bag, 2) for bag in broad if a in bag] for a in optional}
        self.mandatory_order = sorted(self.mandatory, key=lambda a: (len(self.strict_incidence[a]), a))
        self.csv_pairs = OffsetOracle(csv, 83, deadline)
        original = BitStarts(bodies, 83, tuple((i,) for i in range(len(bodies))), deadline)
        self.matrices = original.matrices
        self.physical_test, self.csv_test, self.masks = {}, {}, {}

    def live(self, bag, lead, group, source):
        key = (source, bag, lead, group)
        if key not in self.masks:
            if source == "physical":
                oracles = self.physical_test
                if group not in oracles:
                    oracles[group] = BitStarts(self.bodies, 83, (group,), self.deadline, self.matrices)
            else:
                oracles = self.csv_test
                if group not in oracles:
                    oracles[group] = DomainStarts(self.csv_pairs, (group,))
            self.masks[key] = oracles[group].fits(lead, bag)
        return self.masks[key]

    def strong(self, bag, lead, policy, source="physical"):
        return all(len(group) == 1 or self.live(bag, lead, group, source) for group in policy)

    def verify_unsupported(self, a, options, policy):
        if a in self.mandatory:
            candidates = self.strict_incidence[a]
        else:
            candidates = [*self.strict_incidence[a], *self.broad_incidence[a]]
        assert options == candidates
        evidence = []
        for bag, lead in candidates:
            group = next(group for group in policy if len(group) > 1 and
                         not self.live(bag, lead, group, "physical"))
            for source in (self.bodies, self.csv):
                domains = literal_domains(tuple(source[p] for p in group), bag, lead)
                assert not any(all(domain & (1 << k) for domain in domains)
                               for k in range(len(vectors(len(bag), lead))))
            evidence.append((bag, lead, group))
        return {"grade": "REFUTED", "reason": "unsupported label", "label": a,
                "catalog_options": evidence}

    def fit(self, strict, broad, policy, method):
        audited = witness(strict, broad, self.bodies, self.csv, policy)
        return {"grade": "FEASIBLE", "reason": method,
                "strict_bags": strict, "exceptional_bags": broad,
                "physical": audited["physical"], "csv": audited["csv"]}

    def test(self, policy, run_id):
        start = time.process_time()
        for a in self.mandatory_order:
            options = self.strict_incidence[a]
            if not any(self.strong(bag, 1, policy) for bag, _ in options):
                return self.verify_unsupported(a, options, policy)
        for strict, broad in self.seeds:
            if (all(self.strong(bag, 1, policy) for bag in strict) and
                    all(self.strong(bag, 2, policy) for bag in broad)):
                return self.fit(strict, broad, policy, "replayed prior cover")
        strict = [bag for bag in self.strict if self.strong(bag, 1, policy)]
        broad = [bag for bag in self.broad if self.strong(bag, 2, policy)]
        assert strict == [bag for bag in self.strict if self.strong(bag, 1, policy, "csv")]
        assert broad == [bag for bag in self.broad if self.strong(bag, 2, policy, "csv")]
        for a in range(83):
            if not any(a in bag for bag in (*strict, *broad)):
                options = [*self.strict_incidence[a], *self.broad_incidence.get(a, [])]
                return self.verify_unsupported(a, options, policy)
        choices = Counter(map(len, broad))
        counts = {"strict_menu": len(strict), "exceptional_menu": choices}
        clauses = clauses_for(83, strict, broad)
        if clauses is None:
            assert len(strict) < 24 or choices[4] < 1 or choices[5] < 2
            return {"grade": "REFUTED", "reason": "too few legal columns", **counts}
        cutoff = min(start + 20, self.deadline)
        if time.process_time() >= cutoff:
            return {"grade": "UNKNOWN", "reason": "menu CPU cap", **counts}
        verdict, selected, proof = certified_sat(clauses, cutoff)
        if verdict is True:
            result = self.fit([bag for i, bag in enumerate(strict, 1) if i in selected],
                              [bag for i, bag in enumerate(broad, len(strict) + 1)
                               if i in selected], policy, "exact cover and literal replay")
            return {**result, **counts}
        if verdict is False:
            count = verify_rup(clauses, proof, cutoff)
            if count is not None:
                saved = ("\n".join(proof) + "\n").encode()
                path = BULK / f"refinement_{run_id:03d}.drup"
                path.write_bytes(saved)
                return {"grade": "REFUTED", "reason": "replayed RUP proof", "rup_steps": count,
                        "proof_sha256": hashlib.sha256(saved).hexdigest(),
                        "proof_file": path.name, **counts}
        return {"grade": "UNKNOWN", "reason": "exact-cover or proof replay cap", **counts}


def lattice(utc, cpu):
    start = time.process_time()
    deadline = start + cpu
    inputs = read_json(OUT / "opening_groups.json")
    first9 = canonical(inputs["arms"]["first9"]["groups"])
    first5 = canonical(inputs["arms"]["first5"]["groups"])
    independent = canonical(inputs["arms"]["independent"]["groups"])
    narrower = policies(first9)
    space = policies(first5)
    assert len(narrower) == 75 and len(space) == 1015 and narrower <= space
    pairs = sorted(pair for group in first5 for pair in combinations(group, 2))
    index = {pair: j for j, pair in enumerate(pairs)}
    masks = {policy: pair_mask(policy, index) for policy in space}
    assert len(set(masks.values())) == len(space) and len(pairs) == 18

    n, slots, sizes, optional, _, strict, broad = load_menu(BULK / "independent_csv.txt")
    assert n == 83 and slots == 24 and sizes == [4, 5, 5]
    assert (BULK / "independent_csv.txt").read_bytes() == (BULK / "independent_physical.txt").read_bytes()
    base = read_json(OUT / "cover_independent.json")
    assert base["verified_strict_floor"]["floor"] >= 38
    seeds = []
    for row in [base["prior_witness_replay"], *(r["witness"] for r in base["patterns"]
                                               if r["grade"] == "FEASIBLE")]:
        one = ([tuple(g) for g, lead, _ in row["bags"] if lead == 1],
               [tuple(g) for g, lead, _ in row["bags"] if lead == 2])
        if one not in seeds:
            seeds.append(one)
    for arm in ("first5", "first9"):
        assert read_json(OUT / f"cover_{arm}.json")["rosters"].get("FEASIBLE", 0) == 0
    bodies, csv = physical_bodies(), csv_bodies()
    assert bodies == csv
    checks = Tests(bodies, csv, strict, broad, optional, seeds, deadline)
    direct = {independent: {"grade": "FEASIBLE", "reason": "main baseline"},
              first9: {"grade": "REFUTED", "reason": "main first-nine frontier"},
              first5: {"grade": "REFUTED", "reason": "main first-five frontier"}}

    def grade(policy):
        assert policy in masks
        tied = masks[policy]
        yes = next((p for p, r in direct.items()
                    if r["grade"] == "FEASIBLE" and masks[p] & tied == tied), None)
        no = next((p for p, r in direct.items()
                   if r["grade"] == "REFUTED" and masks[p] & tied == masks[p]), None)
        assert yes is None or no is None
        if yes is not None:
            return "FEASIBLE", yes
        if no is not None:
            return "REFUTED", no
        return "UNKNOWN", None

    one_pair = sorted(policy for policy in space if len(policy) == 8)
    assert len(one_pair) == 18
    order = [*one_pair, *sorted(space - set(one_pair), key=lambda p: (len(p), p))]
    budget_reached = False
    for policy in order:
        if time.process_time() >= deadline - 5:
            budget_reached = True
            break
        if policy in direct or grade(policy)[0] != "UNKNOWN":
            continue
        direct[policy] = checks.test(policy, len(direct))
        direct[policy]["cpu_seconds_at_end"] = time.process_time() - start
        print("refinement", policy, direct[policy]["grade"], direct[policy]["reason"], flush=True)

    menus = {}
    for name, menu in (("first9", narrower), ("first5", space), ("one_pair", set(one_pair))):
        rows = []
        by_savings = {}
        for policy in sorted(menu, key=lambda p: (len(p), p)):
            status, from_policy = grade(policy)
            by_savings.setdefault(9 - len(policy), Counter())[status] += 1
            rows.append({"groups": policy, "grade": status, "deduced_from": from_policy})
        yes = [s for s, statuses in by_savings.items() if statuses["FEASIBLE"]]
        possible = [s for s, statuses in by_savings.items()
                    if statuses["FEASIBLE"] or statuses["UNKNOWN"]]
        menus[name] = {"status_counts": Counter(row["grade"] for row in rows),
                       "by_savings": by_savings, "max_proved": max(yes, default=None),
                       "max_possible": max(possible, default=None)}
        if name != "first9":
            menus[name]["rows"] = rows
    result = {"utc": utc, "menus": menus, "budget_reached": budget_reached,
              "direct_checks": [{"groups": p, **r} for p, r in direct.items()],
              "cpu_seconds": time.process_time() - start}
    receipt = OUT / "refinements.json"
    receipt.write_text(json.dumps(result, separators=(",", ":"), sort_keys=True) + "\n",
                       encoding="utf-8")
    print({name: row["status_counts"] for name, row in menus.items()}, result["cpu_seconds"], flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", default=720, type=float)
    args = parser.parse_args()
    lattice(args.utc, args.cpu)


if __name__ == "__main__":
    main()
