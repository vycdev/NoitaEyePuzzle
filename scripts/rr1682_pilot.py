"""Run the opened 37-card practice pilot with least-used support choices."""

from collections import Counter
import ctypes
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

from fm1577_common import ROOT
import sn1674_worker as prior
from sp1665_search import Partition

WORK = ROOT / "generated/sealed37_1668"
FREEZE = ROOT / "results/split43_1665_20261123/FREEZE.json"
PACKET = WORK / "inputs/pilot-en-960.packet.json"
ROOT_PACKET = WORK / "inputs/pilot-en-960.root.json"
BRIDGE = WORK / "solver/deadline.dylib"


class RarePartition(Partition):
    def __init__(self, solver, pool, types, policy, guard):
        super().__init__(solver, pool, types, policy, guard)
        self.support_letters = sorted(Counter(x for body in pool.case.crib for x in body),
                                      key=lambda x: (sum(body.count(x) for body in pool.case.crib), x))

    def supports(self, prefix, assigned):
        old_letters = self.letters
        self.letters = self.support_letters
        try:
            scored = super().supports(prefix, assigned)
        finally:
            self.letters = old_letters
        return sorted(scored, key=lambda row: (self.support_letters.index(row.letter), row.site))


if __name__ == "__main__":
    target, clauses, start, cap, parent = sys.argv[1:]
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    args = SimpleNamespace(packet=PACKET, root=ROOT_PACKET, freeze=FREEZE, bridge=BRIDGE,
                           output=Path(target), clauses=Path(clauses), started=float(start),
                           cap=float(cap), parent=int(parent), supplied=960)
    with patch.object(prior, "Partition", RarePartition):
        prior.search(args)
