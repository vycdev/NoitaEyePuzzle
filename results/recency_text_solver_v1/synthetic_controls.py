"""Synthetic-only physical projection / return-gap CNF control."""
import importlib.util
import itertools
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "recency_split_solver_v1" / "attempt_05" / "recency_split_solver_v1.py"
spec = importlib.util.spec_from_file_location("split_controls", MODULE)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def physical(bodies, assignment):
    # Literal last-class-output simulation: each class emits the labels assigned
    # to it, in original event order; its output may not repeat a cipher label.
    for body in bodies:
        for cls in (0, 1):
            output = [x for x in body if assignment[x] == cls]
            if any(x == y for x, y in zip(output, output[1:])):
                return False
    return True

def cnf_holds(labels, clauses, assignment):
    ix = {x: i for i, x in enumerate(labels)}
    return all(any((assignment[labels[abs(l)-1]] == 1) == (l > 0) for l in c)
               for c in clauses)

checked = 0
for n in range(2, 5):
    labels = list(range(n))
    words = [list(w) for k in range(1, 6) for w in itertools.product(labels, repeat=k)]
    fixtures = [[w] for w in words]
    fixtures += [[a, b] for a in words[:30] for b in words[-20:]]
    for bodies in fixtures:
        pool = sorted({x for body in bodies for x in body})
        if len(pool) < 2:
            continue
        labs, clauses = m.cnf_for(bodies, pool)
        for bits in itertools.product((0, 1), repeat=len(pool)):
            assignment = dict(zip(pool, bits))
            assert m.valid_split(bodies, pool, assignment) == physical(bodies, assignment)
            assert physical(bodies, assignment) == cnf_holds(labs, clauses, assignment)
            checked += 1
print({"synthetic_assignments_checked": checked,
       "physical_last_class_output_vs_split_evaluator": "pass",
       "physical_projection_vs_return_gap_cnf": "pass"})
