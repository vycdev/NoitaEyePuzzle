"""Repeat the original comparison with exact modal-mask reply counts."""

import argparse
from collections import Counter
import json
from pathlib import Path
from subprocess import PIPE, Popen
import sys
from time import process_time

from model import BULK, P, RESULTS, RowCatalogue, pin, read_edits, read_json, write_json
from follow335 import ShiftHistogram
from probe335 import TradeCatalogue
from w335 import charts
import run as original
import w352_replay as replay

OUT = BULK / 'accelerated'
OUT_RESULTS = RESULTS / 'accelerated'
SEED = 2026120535202


def chart_adjustments(p, histogram, masks, differences):
    support = Counter(masks)
    mode = support.most_common(1)[0][0]
    packed = histogram.packed
    modal_profile = packed(mode)
    unchanged = len(masks)-sum(differences.values())
    base = [unchanged*modal_profile[z] + sum(count*modal_profile[(z+delta) % p]
                                            for delta, count in differences.items()) for z in range(p)]
    adjust = {}
    for mask, count in support.items():
        if mask == mode:
            continue
        by_name = tuple(after-before for after, before in zip(packed(mask), modal_profile))
        adjust[mask] = by_name
        base = [expected+count*delta for expected, delta in zip(base, by_name)]
    return base, adjust


class FastSparse(TradeCatalogue):
    def counts_all(self, masks):
        labels = self.parents
        deltas = tuple(delta for _, _, delta in self.edits)
        base, adjust = chart_adjustments(self.p, self.histogram, masks, Counter(deltas))
        result = [base[z] for z in labels]
        if adjust:
            for placed, mask in zip(self.effects, masks):
                if mask in adjust:
                    profile_delta = adjust[mask]
                    for point, delta in zip(placed, deltas):
                        z = labels[point]
                        result[point] += profile_delta[(z+delta) % self.p]-profile_delta[z]
        return result


class FastRows(RowCatalogue):
    def counts_all(self, masks):
        p = self.p
        base, adjust = chart_adjustments(p, self.histogram, masks, dict.fromkeys(range(1, p), 1))
        profiles = [[] for _ in range(p)]
        for (a, b), mask in zip(self.pairs, masks):
            if mask in adjust:
                profiles[a].append((b, adjust[mask]))
                profiles[b].append((a, adjust[mask]))
        parent_rows = [self.parents[i:i+p] for i in range(0, p*p, p)]
        result = []
        for row, patches in enumerate(profiles):
            original_row = parent_rows[row]
            counts = [base[z] for z in original_row]
            for other, profile in patches:
                counts = [value+profile[new]-profile[old] for value, new, old
                          in zip(counts, parent_rows[other], original_row)]
            result.extend(counts)
        return result


def control():
    start = process_time()
    hist = ShiftHistogram(P)
    axes = ((5, 11), (7, 0), (1, 0))
    sparse = TradeCatalogue(axes, read_edits(), hist)
    pairs = ((sparse, FastSparse(axes, read_edits(), hist), P*P),
             (RowCatalogue(sparse.parents, hist), FastRows(sparse.parents, hist), P*(P-1)//2))
    full = (1 << len(charts(P)))-1
    small = 1 | (1 << 10) | (1 << 2500)
    medium = full ^ ((1 << 2000)-1)
    checks = 0
    for slow, fast, count in pairs:
        settings = [[0]*count, [full]*count, [small]*count,
                    [small if i % 17 else [full, medium, 0][i % 3] for i in range(count)],
                    [[0, 0, small, medium, full][i % 5] for i in range(count)]]
        for masks in settings:
            assert slow.counts_all(masks) == fast.counts_all(masks)
            checks += P*P
    receipt = {'coordinate_profiles_checked': checks, 'cpu_seconds': process_time()-start,
               'source': pin(Path(__file__).resolve())}
    print('Accelerated count control', write_json(RESULTS / 'accelerated_count_control.json', receipt))


def configure():
    original.BULK = OUT
    original.SEED = SEED
    replay.BULK = OUT
    replay.RESULTS = OUT_RESULTS


def generate():
    control_pin = pin(RESULTS / 'accelerated_count_control.json')
    OUT.mkdir(parents=True, exist_ok=True)
    original.generate()
    details = {'seed': SEED, 'control': control_pin, 'source': pin(Path(__file__).resolve())}
    write_json(OUT / 'acceleration_settings.json', details)


def solve():
    commitment = read_json(OUT / 'commitment.json')
    public = read_json(OUT / 'input.json', commitment['input_sha256'])
    assert read_json(OUT / 'acceleration_settings.json')['source'] == pin(Path(__file__).resolve())
    original.TradeCatalogue = FastSparse
    original.RowCatalogue = FastRows
    histogram = ShiftHistogram(P)
    with Popen([sys.executable, '-B', __file__, 'serve'], stdin=PIPE, stdout=PIPE, text=True) as server:
        def request(name, arm, point):
            server.stdin.write(json.dumps([name, arm, point])+'\n')
            server.stdin.flush()
            return int(server.stdout.readline())

        results = {}
        for i, packet in enumerate(public, 1):
            results[packet['id']] = original.solve_ticket(packet, request, histogram)
            if i % 12 == 0:
                spent = sum(row['cpu_seconds'] for row in results.values())
                print(f'Accelerated comparison {i}/{len(public)}, {spent:.3f} CPU s', flush=True)
        server.stdin.close()
        assert server.wait() == 0
    seal = {'input_sha256': commitment['input_sha256'], 'answers_sha256': commitment['answers_sha256'],
            'oracle_cpu': pin(OUT / 'oracle_cpu.json'), 'records': results,
            'acceleration_settings': pin(OUT / 'acceleration_settings.json')}
    digest = write_json(OUT / 'sealed.json', seal)
    write_json(OUT / 'sealed_commitment.json', {'sha256': digest})
    print('Accelerated comparison sealed', digest, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('control', 'generate', 'serve', 'solve', 'audit', 'reveal'))
    stage = parser.parse_args().stage
    configure()
    {'control': control, 'generate': generate, 'serve': original.serve, 'solve': solve,
     'audit': replay.audit, 'reveal': replay.reveal}[stage]()
