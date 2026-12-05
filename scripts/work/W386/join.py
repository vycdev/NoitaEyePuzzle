"""Count shared-chart extensions by grouping their cross-window bindings."""

from collections import defaultdict


class SharedChartJoin:
    def __init__(self, title_glyphs, title_cuts, shared_units):
        self.title_glyphs = set(title_glyphs)
        self.assignments = []
        self.unit_bits = {unit: 1 << i for i, unit in enumerate(sorted(shared_units))}
        self.indexes = {}
        for cut in title_cuts:
            chart = dict(zip(title_glyphs, cut))
            private = sum(self.unit_bits.get(unit, 0) for unit in chart.values())
            self.assignments.append((cut, chart, private))

    def match(self, hint_chart):
        common = tuple(sorted(self.title_glyphs & hint_chart.keys()))
        if common not in self.indexes:
            groups = defaultdict(dict)
            for cut, chart, bits in self.assignments:
                used = tuple(chart[g] for g in common)
                private = bits ^ sum(self.unit_bits.get(unit, 0) for unit in used)
                population, first = groups[used].get(private, (0, cut))
                groups[used][private] = (population + 1, min(cut, first))
            self.indexes[common] = groups
        shared = tuple(hint_chart[g] for g in common)
        hint_private = sum(self.unit_bits.get(unit, 0) for g, unit in hint_chart.items()
                           if g not in self.title_glyphs)
        total, chosen = 0, None
        for private, (population, witness) in self.indexes[common].get(shared, {}).items():
            if not private & hint_private:
                total += population
                chosen = witness if chosen is None else min(chosen, witness)
        return total, chosen
