"""Exact chart-world filtering and minimax probes, with sparse translated edits."""

from collections import Counter
from functools import cached_property, lru_cache
import json
from subprocess import PIPE, Popen
import sys
from time import process_time

from w335 import (ARMS, BULK, CPU_CAP, DEPTH, P, RESERVE, affine, charts, coordinates,
                  eligibility, flat, iter_bits, popcount, proof, read_edits, read_json, repair_cells,
                  repair_digest, set_bits, write_json)
from algebra import evaluate_table
from common import CpuCap, cpu_cap
from fit import solve_packet


class ChartHistogram:
    def __init__(self, p):
        self.p = p
        self.menu = charts(p)
        self.indices = {swap: i for i, swap in enumerate(self.menu)}
        self.full = (1 << len(self.menu)) - 1
        self.width = (p*p*len(self.menu)).bit_length()
        self.digit = (1 << self.width) - 1
        self.units = tuple(1 << (z*self.width) for z in range(p))
        replies = [[0]*p for _ in range(p)]
        for i, swap in enumerate(self.menu[1:], 1):
            a, b = swap
            replies[a][b] = replies[b][a] = 1 << i
        for z, row in enumerate(replies):
            row[z] = self.full ^ sum(row)
        self.replies = tuple(tuple(row) for row in replies)
        self._packed = lru_cache(maxsize=1024)(self._pack)

    def _pack(self, mask):
        count = popcount(mask)
        histogram = [count * unit for unit in self.units]
        for index in iter_bits(mask & ~1):
            a, b = self.menu[index]
            difference = self.units[b] - self.units[a]
            histogram[a] += difference
            histogram[b] -= difference
        return tuple(histogram)

    def packed(self, mask):
        return self._packed(mask)

    def count(self, packed, reply):
        return packed >> (reply*self.width) & self.digit

    def word_filter(self, raw):
        fixed_bits = self.full
        for z in set(raw):
            fixed_bits &= self.replies[z][z]

        @lru_cache(maxsize=None)
        def compatible(word):
            swap = next(((a, b) for a, b in zip(word, raw) if a != b), None)
            if swap is None:
                return fixed_bits
            a, b = swap
            if all((b if z == a else a if z == b else z) == target for z, target in zip(word, raw)):
                return 1 << self.indices[tuple(sorted(swap))]
            return 0

        return compatible


class TradeCatalogue:
    def __init__(self, axes, edits, histogram):
        self.histogram = histogram
        self.p = p = histogram.p
        self.axes = axes
        (a, b), (c, d), (e, _) = axes
        self.edits = tuple((u, v, e*(z-u-v) % p) for (u, v), z in sorted(edits.items()))
        self.deltas = {(u, v): delta for u, v, delta in self.edits}
        self.parents = bytes(affine(axes, x, y, p) for x, y in coordinates(p))
        self.u_at_x = tuple((a*x+b) % p for x in range(p))
        self.v_at_y = tuple((c*y+d) % p for y in range(p))
        self.row_at_u = tuple(p*(pow(a, -1, p)*(u-b) % p) for u in range(p))
        self.col_at_v = tuple(pow(c, -1, p)*(v-d) % p for v in range(p))

    def fit(self, cells, raw):
        p = self.p
        variants = tuple(repair_cells(cells, repair, p) for repair in range(1+4*len(cells)))
        points = tuple(sorted(set().union(*variants)))
        point_ids = {cell: i for i, cell in enumerate(points)}
        repairs = tuple(tuple(point_ids[cell] for cell in variant) for variant in variants)
        local = tuple((self.u_at_x[x], self.v_at_y[y], self.parents[x*p+y]) for x, y in points)
        compatible = self.histogram.word_filter(raw)
        by_translation = []
        for dx, dy in coordinates(p):
            word = tuple((z+self.deltas.get(((u-dx) % p, (v-dy) % p), 0)) % p for u, v, z in local)
            by_translation.append(tuple(compatible(tuple(word[i] for i in repair)) for repair in repairs))
        masks = []
        for repair_masks in by_translation:
            combined = 0
            for mask in repair_masks:
                combined |= mask
            masks.append(combined)
        return masks, repair_digest(by_translation, p)

    @cached_property
    def effects(self):
        p = self.p
        rows, columns = self.row_at_u, self.col_at_v
        return tuple(tuple(rows[(u+dx) % p] + columns[(v+dy) % p] for u, v, _ in self.edits)
                     for dx, dy in coordinates(p))

    def counts_all(self, masks):
        p = self.p
        groups = Counter(mask for mask in masks if mask)
        hists = {mask: self.histogram.packed(mask) for mask in groups}
        base = tuple(sum(count*hists[mask][z] for mask, count in groups.items()) for z in range(p))
        parents = self.parents
        output = [base[z] for z in parents]
        if groups:
            deltas = tuple(delta for _, _, delta in self.edits)
            for i, mask in enumerate(masks):
                if mask:
                    hist = hists[mask]
                    for cell, delta in zip(self.effects[i], deltas):
                        z = parents[cell]
                        output[cell] += hist[(z+delta) % p] - hist[z]
        return output

    def values_at(self, cell):
        p = self.p
        x, y = divmod(cell, p)
        u, v = self.u_at_x[x], self.v_at_y[y]
        default = self.parents[cell]
        changes = {((u-r) % p)*p + (v-s) % p: (default+dz) % p for r, s, dz in self.edits}
        return default, changes

    def counts_at(self, masks, cell):
        default, changes = self.values_at(cell)
        return sum(self.histogram.packed(mask)[changes.get(i, default)] for i, mask in enumerate(masks) if mask)

    def update(self, masks, cell, reply):
        default, changes = self.values_at(cell)
        possible = tuple(row[reply] for row in self.histogram.replies)
        fixed = possible[default]
        result = [mask & fixed for mask in masks]
        for shift, z in changes.items():
            result[shift] = masks[shift] & possible[z]
        return result


class CubicCatalogue:
    def __init__(self, grids, reserve, histogram):
        self.grids = grids
        self.histogram = histogram
        self.reserve_values = tuple(tuple(grid[flat(cell, histogram.p)] for cell in reserve) for grid in grids)
        self.reserve_count = len(reserve)
        self._domain = lru_cache(maxsize=4096)(self._domain_mask)

    def _domain_mask(self, mask, z):
        return set_bits(reply for reply, compatible in enumerate(self.histogram.replies[z]) if mask & compatible)

    def domains(self, masks):
        result = [0]*self.reserve_count
        for mask, values in zip(masks, self.reserve_values):
            if mask:
                for i, z in enumerate(values):
                    result[i] |= self._domain(mask, z)
        return [list(iter_bits(domain)) for domain in result]

    def split(self, masks, labels, reply):
        return tuple(mask & self.histogram.replies[z][reply] for mask, z in zip(masks, labels))

    def options(self, masks, labels):
        if not any(masks):
            return (), 0
        counts = []
        worst_ambiguity = 0
        for reply in range(self.histogram.p):
            branch = self.split(masks, labels, reply)
            count = sum(map(popcount, branch))
            if count:
                counts.append((reply, count))
            if count > 1:
                worst_ambiguity = max(worst_ambiguity, sum(max(0, len(domain)-1) for domain in self.domains(branch)))
        return tuple(counts), worst_ambiguity

    def labels(self, cell):
        return tuple(grid[cell] for grid in self.grids)

    def update(self, masks, cell, reply):
        return self.split(masks, self.labels(cell), reply)


def fit_cubic(cells, raw, reserve, histogram):
    fit = solve_packet(cells, raw, reserve)
    grids = [bytes(evaluate_table(form, x, y, P) for x, y in coordinates()) for form, _ in fit['tables']]
    masks = tuple(set_bits(i for _, charts_here in groups for i in charts_here) for _, groups in fit['tables'])
    catalogue = CubicCatalogue(grids, reserve, histogram)
    assert catalogue.domains(masks) == fit['forecasts']
    return catalogue, masks, fit['tables']


def score(histogram, cubic_counts, trade_counts, ambiguity):
    overlap = max((min(n, histogram.count(trade_counts, reply)) for reply, n in cubic_counts), default=0)
    return overlap, ambiguity


def choose(cubic, cubic_masks, trade, trade_masks, eligible):
    if not any(cubic_masks):
        return eligible[0], (0, 0)
    hist = cubic.histogram
    trade_counts = trade.counts_all(trade_masks) if any(trade_masks) else None
    options = {}
    best = None
    for cell in eligible:
        names = cubic.labels(cell)
        if names not in options:
            options[names] = cubic.options(cubic_masks, names)
        counts, ambiguity = options[names]
        overlap, ambiguity = score(hist, counts, trade_counts[cell] if trade_counts else 0, ambiguity)
        candidate = overlap, ambiguity, cell
        if best is None or candidate < best:
            best = candidate
    return best[2], best[:2]


def state(cubic, cubic_masks, trades, p=P):
    return {'cubics': proof(cubic_masks, p), 'trades': proof(trades, p),
            'domains': cubic.domains(cubic_masks)}


def arm_run(arm, where, cubic, cubic_masks, trades, trade_masks, oracle, name):
    dialogue = []
    for _ in range(DEPTH):
        if arm == 'adaptive':
            selected, cost = choose(cubic, cubic_masks, trades, trade_masks, where)
        else:
            selected = where[0]
        counts, ambiguity = cubic.options(cubic_masks, cubic.labels(selected))
        packed = trades.counts_at(trade_masks, selected)
        if arm == 'static':
            cost = score(cubic.histogram, counts, packed, ambiguity)
        cube_replies = dict(counts)
        partitions = ([cube_replies.get(reply, 0) for reply in range(P)],
                      [cubic.histogram.count(packed, reply) for reply in range(P)])
        where.remove(selected)
        reply = oracle(name, arm, selected)
        cubic_masks = cubic.update(cubic_masks, selected, reply)
        trade_masks = trades.update(trade_masks, selected, reply)
        dialogue.append({'probe': selected, 'answer': reply, 'score': cost, 'partitions': partitions,
                         'state': state(cubic, cubic_masks, trade_masks)})
    return {'dialogue': dialogue, 'rejected': not any(cubic_masks),
            'charts': [list(iter_bits(mask)) for mask in cubic_masks]}


def run(public, oracle):
    histogram = ChartHistogram(P)
    edits = read_edits()
    results = {}
    for packet in public['packets']:
        name = packet['id']
        cells, labels = tuple(map(tuple, packet['cells'])), tuple(packet['labels'])
        start = process_time()
        try:
            with cpu_cap(CPU_CAP):
                cubic, cubic_masks, fitted = fit_cubic(cells, labels, RESERVE, histogram)
                trades = TradeCatalogue(packet['axes'], edits, histogram)
                trade_masks, repair_hash = trades.fit(cells, labels)
        except CpuCap:
            results[name] = {'capped': 'fit', 'fit_cpu_seconds': round(process_time()-start, 6)}
            continue
        initial = process_time()-start
        record = {'fit_cpu_seconds': round(initial, 6), 'fit_cubics': fitted,
                  'fit_trade_repairs': repair_hash, 'initial': state(cubic, cubic_masks, trade_masks)}
        for arm in ARMS:
            start = process_time()
            try:
                with cpu_cap(max(0.000001, CPU_CAP-initial)):
                    record[arm] = arm_run(arm, eligibility(cells), cubic, cubic_masks, trades, trade_masks, oracle, name)
            except CpuCap:
                record[arm] = {'capped': True}
            record[arm]['cpu_seconds'] = round(process_time()-start, 6)
        results[name] = record
        print(f'{name} sealed-ready, fit {initial:.3f}s, arms '
              f'{record["adaptive"]["cpu_seconds"]:.3f}/{record["static"]["cpu_seconds"]:.3f}s', flush=True)
    return results


def main():
    commitment = read_json(BULK / 'commitment.json')
    public = read_json(BULK / 'input.json', commitment['input_sha256'])
    assert public['field'] == P and tuple(map(tuple, public['reserve'])) == RESERVE
    with Popen([sys.executable, '-B', __file__.replace('probe335.py', 'plant335.py'), 'serve'],
               stdin=PIPE, stdout=PIPE, text=True) as server:
        def request(name, arm, cell):
            server.stdin.write(json.dumps([name, arm, cell])+'\n')
            server.stdin.flush()
            return int(server.stdout.readline())

        packets = run(public, request)
        server.stdin.close()
        assert server.wait() == 0
    seal = {'input_sha256': commitment['input_sha256'], 'answers_sha256': commitment['answers_sha256'], 'packets': packets}
    seal_hash = write_json(BULK / 'sealed.json', seal)
    write_json(BULK / 'sealed_commitment.json', {'sha256': seal_hash})
    print(f'Sealed {len(packets)} tickets at {seal_hash}')


if __name__ == '__main__':
    main()
