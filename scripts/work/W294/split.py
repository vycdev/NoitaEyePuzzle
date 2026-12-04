"""Recover local certificates when a broad disagreement query caps."""

from solver import BatchQueries, whole_bank


class SplitQueries(BatchQueries):
    WIDE_NODES = 16_384

    def wide_query(self, reference, hint):
        first, witness = self.route(reference, hint, self.WIDE_NODES, 0)
        if first == 1:
            return "feasible", witness
        second, witness = self.route(reference, hint, self.WIDE_NODES, 1)
        if second == 1:
            assert first == -1
            return "feasible", witness
        if first == second == 0:
            self.stats["double_exhaustions"] += 1
            return "infeasible", None
        self.stats["provisional_disjunction_caps"] += 1
        return "unknown", None

    def certificate(self, prior):
        if prior is not None and prior["state"] == "infeasible":
            return {"state": "infeasible", "stats": {"inherited_exclusions": 1}}
        rows = [[None] * length for length in self.lengths]
        hint = None
        if prior is not None:
            if "physical_witness" in prior:
                hint = prior["physical_witness"]["deck"]
            for row, old in zip(rows, prior.get("rows", ())):
                row[:len(old)] = old
            self.stats["inherited_cells"] = sum(p is not None for row in rows for p in row)
        state, key = self.query(hint=hint)
        if state == "infeasible":
            return {"state": state, "stats": self.stats}
        if state == "unknown":
            return {"state": state, "stats": self.stats, "rows": rows}
        known = key["plaintext"]
        pending = {(panel, j) for panel, row in enumerate(rows) for j, p in enumerate(row) if p is None}
        assert all(p is None or known[i][j] == p for i, row in enumerate(rows) for j, p in enumerate(row))
        groups, ambiguous, alternatives = [pending.copy()], set(), []
        while groups:
            group = groups.pop() & pending
            if not group:
                continue
            reference = bytes(p if (i, j) in group else 255 for i, row in enumerate(known) for j, p in enumerate(row))
            self.stats["disjunctions"] += 1
            self.stats["target_cells_queried"] += len(group)
            self.stats["largest_disjunction"] = max(self.stats["largest_disjunction"], len(group))
            if len(group) == 1:
                status, witness = self.query(reference, key["deck"])
            else:
                status, witness = self.wide_query(reference, key["deck"])
            if status == "infeasible":
                self.stats["cells_certified_together"] += len(group)
                for i, j in group:
                    rows[i][j] = known[i][j]
                pending.difference_update(group)
            elif status == "feasible":
                changed = {(i, j) for i, row in enumerate(witness["plaintext"]) for j, p in enumerate(row)
                           if p != known[i][j]}
                assert group & changed and all(rows[i][j] is None for i, j in changed)
                ambiguous.update(changed)
                pending.difference_update(changed)
                alternatives.append(witness["deck"])
                self.stats["largest_witness_change"] = max(self.stats["largest_witness_change"], len(group & changed))
                groups.append(group)
            elif len(group) > 1:
                ordered = sorted(group)
                middle = len(ordered) // 2
                groups.extend((set(ordered[middle:]), set(ordered[:middle])))
                self.stats["split_disjunctions"] += 1
        return {"state": state, "stats": self.stats, "physical_witness": key, "rows": rows,
                "ambiguous_cells": len(ambiguous), "unknown_cells": len(pending), "alternative_decks": alternatives}


def split_forecast(bank, wire, following, menu, fits, size, readers, prior=None, legacy=False):
    assert not legacy
    inherited = {(r["member"], r["schedule_index"]): r for r in (prior or {}).get("memberships", ())}
    memberships = []
    for member, settings in enumerate(fits):
        for index in settings:
            query = SplitQueries(bank[member], wire, following, menu[index], size, readers)
            proof = query.certificate(inherited.get((member, index)))
            memberships.append({**proof, "member": member, "schedule_index": index})
    return {"memberships": memberships, "forecast": whole_bank(memberships, list(map(len, following)))}
