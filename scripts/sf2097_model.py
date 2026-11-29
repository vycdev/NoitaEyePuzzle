"""Keep js2005-v1's fixed-size formula and change support bounds only for ranges."""
from cm1959_model import Contradiction, ImpossibleCrib, trie_crib
from jc1962_model import crib_geometry, crib_sites
from mf1956_model import opening_tree
from sb2005_model import BoundJoin, build as fixed_build
from ws1993_model import WidenedJoin, move_domains


class RangeJoin(BoundJoin, WidenedJoin):
    def shape(self):
        return dict(super().shape(), engine="sp2097-v1-range")


def build(case, mode="first"):
    width = case["width"]
    if isinstance(width, int):
        return fixed_build(case, mode)
    low, high = width
    if not 0 <= low <= high <= case["n"]:
        raise ValueError("Invalid support bounds")
    if low == high:
        return fixed_build(dict(case, width=low), mode)
    cells, paths, internal = opening_tree(case["ciphertext"])
    try:
        labels = trie_crib(dict(case, sites=range(case["reader_count"])), paths)
        boards, edges = crib_geometry(cells, labels, case["reader_count"] - 1)
        domains, origin, delta, fixed = crib_sites(case, boards)
        moves = move_domains(case["n"], low, high, fixed, edges)
        return RangeJoin(case, (cells, paths, internal, labels, boards, edges),
                         (domains, origin, delta, fixed, moves), mode)
    except Contradiction as error:
        return ImpossibleCrib(error)
