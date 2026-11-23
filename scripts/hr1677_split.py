"""Partition each selected move row by type and earliest displaced destination."""

from collections import Counter
from dataclasses import asdict

from sc1409_replay_sat import FALSE, TRUE
from sp1665_search import Partition, Piece


def order_rows(types, supplied, activity):
    return sorted(types, key=lambda x: (-activity[x], -supplied[x], x))


def row_arms(pool, types, letter):
    """The first nonstationary site is unique for each non-identity row."""
    identity, triangle, swaps = types[letter]
    yield (0, None), identity
    stationary = []
    for site, arcs in enumerate(pool.moves[letter].inverse):
        same = arcs.get((site + 1) % pool.n, FALSE)
        if same != TRUE:
            moved = [] if same == FALSE else [-same]
            for width, shape in ((3, triangle), (4, swaps)):
                yield (width, site), (*shape, *stationary, *moved)
        if same == FALSE:
            break
        if same != TRUE:
            stationary.append(same)


class RowPartition(Partition):
    def reload(self, snapshot):
        """Resume the exact cubes and certified closures of the hashed stock formula."""
        assert not snapshot["prefix_models"]
        self.pieces = {tuple(row["path"]): Piece(tuple(row["path"]), tuple(row["literals"]),
                                                row["visits"], row["status"],
                                                tuple(map(tuple, row["children"])))
                       for row in snapshot["pieces"]}
        self.roots = [p for p in self.pieces if len(p) == 1]
        self.queue.extend(tuple(row["path"]) for row in snapshot["open_frontier"])
        self.proofs = Counter(snapshot["proofs"])
        self.plans = {tuple(map(int, k.split(":"))) if k else (): plan
                      for k, plan in snapshot["plans"].items()}
        assert self.snapshot()["root_closed"] == snapshot["root_closed"]

    def split_row(self, parent, ranked):
        for x in ranked:
            children = []
            for tag, literals in row_arms(self.pool, self.types, x):
                cube = tuple(dict.fromkeys((*parent.literals, *literals)))
                assert all(abs(lit) != TRUE for lit in cube)
                ok, trail = self.propagate(cube)
                children.append((tag, cube, len(trail) if ok else None))
            if sum(gain is not None for _, _, gain in children) < 2:
                continue
            children.sort(key=lambda row: (row[2] is None, -(row[2] or 0), row[0]))
            paths = []
            for j, (_, cube, gain) in enumerate(children):
                path = parent.path + (j,)
                status = "terminal" if gain is not None else "propagation"
                self.pieces[path] = Piece(path, cube, status=status)
                if gain is not None:
                    self.queue.append(path)
                else:
                    self.proofs["propagation"] += 1
                paths.append(path)
            parent.status, parent.children = "split", tuple(paths)
            self.plans[parent.path] = dict(kind="move_type_and_first_touched", letter=x,
                                           arms=[dict(width=width, first=site, implied=gain)
                                                 for (width, site), _, gain in children])
            return dict(path=parent.path, row=x, arms=len(children),
                        propagation_closed=sum(gain is None for _, _, gain in children))
        return dict(path=parent.path, row=None, arms=0, propagation_closed=0)

    def subtrees(self, targets):
        """Track remaining work independently within each original open cube."""
        rows = []
        for target in targets:
            leaves = [p for path, p in self.pieces.items()
                      if path[:len(target)] == target and p.status != "split"]
            counts = Counter(p.status for p in leaves)
            rows.append(dict(path=target, total=len(leaves), closed=sum(counts[s] for s in
                                                                       ("unsat", "core", "propagation")),
                             open=counts["open"] + counts["terminal"], solved=counts["solved"]))
        return rows

    def export(self):
        return dict(pieces=[asdict(p) for p in self.pieces.values()], open_frontier=self.frontier(),
                    plans={":".join(map(str, path)): plan for path, plan in self.plans.items()})
