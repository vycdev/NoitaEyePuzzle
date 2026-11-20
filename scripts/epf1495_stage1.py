"""Measure the first-model effects of prefix clause and oracle ablations."""
from collections import Counter
import hashlib

from epf1495_common import DIAG, check_headroom, entries, historical, read, setup, verify

setup()

from pysat.solvers import Cadical300

from cl1466_engine import load_case
from epf1495_engine_frozen import build
from epf1495_paths import add_prefix_paths
from epf1495_paths_frozen import add_prefix_paths as archived_paths
from sc1409_sat import FixedValues, SEED


def propagation(case, root, label):
    records = [Counter() for _ in range(len(case.crib) + 1)]
    digest = hashlib.sha256()
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        encoding = build(solver, case, root, "E")
        possible, implied = solver.propagate()
        assert possible and not implied
        native = FixedValues(solver)
        fixed = {i: native(i) for i in range(1, encoding.formula.variables + 1)}
        assert set(fixed.values()) <= {-1, 0, 1}
        native_summary = encoding.fixed(native)

        def observe(clause, owners, family):
            digest.update(repr(clause).encode() + b"\n")
            values = [fixed.get(abs(lit), 0) * (1 if lit > 0 else -1) for lit in clause]
            category = "satisfied" if 1 in values else str(values.count(0))
            for i in owners or (len(case.crib),):
                records[i].update(emitted=1, **{f"residual_{category}": 1})

        add_prefix_paths(encoding, root, tuple(range(len(case.crib))), observe)
        total = encoding.formula.counts()
        path_digest = digest.hexdigest()
    # Check that instrumentation emits exactly the original P stream.
    class Capture:
        def __init__(self):
            self.capture = False
            self.digest = hashlib.sha256()

        def add_clause(self, clause):
            if self.capture:
                self.digest.update(repr(tuple(clause)).encode() + b"\n")

    sink = Capture()
    untouched = build(sink, case, root, "E")
    sink.capture = True
    archived_paths(untouched, root)
    assert sink.digest.hexdigest() == path_digest
    assert total == untouched.formula.counts() == historical(label, "E+P")["initial_cnf"]
    rows = []
    for line, counts in zip(case.crib, records[:-1], strict=True):
        rows.append(dict(hidden=sum(x is None for x in line), emitted=counts["emitted"],
                         unit=counts["residual_1"], binary=counts["residual_2"],
                         satisfied=counts["residual_satisfied"]))
    return dict(messages=rows, global_clauses=dict(records[-1]), prefix_stream_sha256=path_digest,
                E_root_fixed_summary=native_summary, E_permanently_fixed_variables=sum(x != 0 for x in fixed.values()))


def audit():
    cases = entries()
    results = {}
    for label in DIAG:
        check_headroom()
        row = cases[label]
        case, root = load_case(verify(row["clause"])), read(verify(row["root"]))
        results[label] = propagation(case, root, label)
    return results
