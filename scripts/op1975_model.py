"""Exact integer counts and a public-corpus prior for Noita opening patterns."""

from fractions import Fraction
from functools import lru_cache
from math import prod
from pathlib import Path
from shutil import disk_usage
from subprocess import DEVNULL, PIPE, Popen, run
from time import CLOCK_UPTIME_RAW, clock_gettime

from os1967_filter import BASE, Census, members

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/openpattern_1975_20261128'
GEN = OUT / 'generated'
NATIVE = GEN / 'op1975_count'
ARMS = ('EN12', 'FI12')
ALPHABET = 26
DECK = 83
FREE_BYTES = 2**31
PERCENTS = (50, 90)


def awake():
    return clock_gettime(CLOCK_UPTIME_RAW)


def disk():
    free = disk_usage(ROOT).free
    if free < FREE_BYTES:
        raise OSError(f'Opening-pattern worker needs 2 GiB free, found {free} bytes')
    return free


def build(output=NATIVE, source='scripts/op1975_count.cpp'):
    disk()
    GEN.mkdir(parents=True, exist_ok=True)
    run(['clang++', '-std=c++20', '-O3', '-Wall', '-Wextra', '-Werror',
         source, '-o', str(output)], check=True, cwd=ROOT)


def labels(rows, depth):
    seen = {}
    return [[seen.setdefault(glyph, len(seen)) for glyph in row[:depth]] for row in rows]


@lru_cache(None)
def repeat_weight(mixture, letters, classes):
    return sum(Fraction(weight) * Fraction(prod(range(width - classes + 1, width + 1)),
                                           width ** letters)
               for width, weight in mixture if width >= classes)


def bin_weight(arm, key, priors):
    score, letters, classes = key
    return BASE ** score * repeat_weight(tuple(map(tuple, priors[arm]['mixture'])),
                                         letters, classes)


def ranked_bins(hist, arm, priors):
    return sorted(((bin_weight(arm, key, priors), key, count) for key, count in hist.items()
                   if count), key=lambda item: (-item[0], item[1]))


def ceil(value):
    return -(-value.numerator // value.denominator)


def summarize(bins):
    mass = sum((weight * count for weight, _, count in bins), Fraction(0))
    guesses = {}
    for percent in PERCENTS:
        target = mass * percent / 100
        running = Fraction(0)
        prior_count = 0
        guesses[str(percent)] = None
        if not mass:
            continue
        for weight, _, count in bins:
            block_weight = weight * count
            if running + block_weight >= target:
                guesses[str(percent)] = prior_count + ceil((target - running) / weight)
                break
            running += block_weight
            prior_count += count
        assert guesses[str(percent)] is not None
    return mass, guesses


class Sheet:
    def __init__(self, glyphs, priors, tick, *, deck=DECK, alphabet=ALPHABET):
        assert 1 <= len(glyphs[0]) <= 12 and len(glyphs[0]) < deck
        self.glyphs, self.priors, self.tick = glyphs, priors, tick
        self.deck, self.alphabet = deck, alphabet
        self.depth, self.bodies = len(glyphs[0]), len(glyphs)
        assert all(len(body) == self.depth for body in glyphs)
        assert all(0 <= g < deck for row in glyphs for g in row)
        costs = [priors[arm]['costs'] for arm in ARMS]
        assert len(costs[0]) == len(costs[1])
        assert [[c is None for c in row] for row in costs[0]] == [
            [c is None for c in row] for row in costs[1]]
        self.schedule = Census(glyphs, costs[0], tick)
        self.nodes, self.cells = [], [[] for _ in glyphs]
        self.representatives = []
        for t in range(self.depth):
            prefixes = {}
            for i, row in enumerate(glyphs):
                prefix = tuple(row[:t + 1])
                if prefix not in prefixes:
                    prefixes[prefix] = len(self.nodes)
                    self.nodes.append((self.cells[i][-1] if t else -1, t, row[t]))
                    self.representatives.append((i, t))
                self.cells[i].append(prefixes[prefix])
        # A binary schedule plus a partition of its letters is one partition of
        # these nodes and a distinguished dummy space. Bell(41) is below 2**128.
        assert len(self.nodes) <= 40

        states = {}
        self.edges = []
        self.state_sizes = []

        def encode(state):
            if state in states:
                return states[state]
            index = states[state] = len(self.edges)
            self.edges.append(None)
            entries = []
            start, t, mask, _ = state
            self.state_sizes.append(len({self.cells[i][t] for i in members(mask)}))
            for spaces, en_cost, children in self.schedule.edges(state):
                space_nodes = {self.cells[i][t] for i in members(spaces)}
                letter_nodes = {self.cells[i][t] for i in members(mask ^ spaces)}
                assert not space_nodes & letter_nodes
                fi_stay, fi_space = costs[1][t - start]
                fi_cost = ((fi_stay * len(letter_nodes) if letter_nodes else 0)
                           + (fi_space * len(space_nodes) if space_nodes else 0))
                entries.append((sum(1 << i for i in space_nodes), en_cost, fi_cost,
                                tuple(encode(child) for child in children)))
            self.edges[index] = entries
            return index

        self.root = encode(self.schedule.roots[0])

    def truth(self, rows, space):
        values = [(-1 if rows[i][t] == space else rows[i][t]) for i, t in self.representatives]
        prefixes_valid = all(values[self.cells[i][t]] == (-1 if row[t] == space else row[t])
                             for i, row in enumerate(rows) for t in range(self.depth))
        return values, prefixes_valid

    def wire(self, path, truth=None):
        header = f'{self.deck} {self.alphabet} {len(self.nodes)} {len(self.edges)} {self.root}'
        lines = [header, *(' '.join(map(str, node)) for node in self.nodes)]
        for edges in self.edges:
            lines.append(str(len(edges)))
            for spaces, en, fi, children in edges:
                lines.append(' '.join(map(str, (spaces, en, fi, len(children), *children))))
        if truth is not None:
            lines.append(' '.join(map(str, truth)))
        path.write_text('\n'.join(lines) + '\n')
        return path

    def stream_rows(self, wire, index, first, schedules, classes, skip, limit, deadline):
        disk()
        args = [NATIVE, 'stream', wire, str(deadline), index, str(first), str(schedules),
                str(classes), str(skip), str(limit)]
        with Popen(args, stdout=PIPE, stdin=DEVNULL, text=True) as child:
            try:
                for line in child.stdout:
                    yield list(map(int, line.split()))
                if child.wait():
                    raise RuntimeError(f'Pattern stream exited {child.returncode}')
            finally:
                if child.poll() is None:
                    child.terminate()
                    child.wait()


def native(sheet, wire, deadline, truth=None, index=None, *, check=False, binary=NATIVE):
    disk()
    args = [binary, 'check' if check else 'census', wire, str(deadline),
            'truth' if truth is not None else '-', index if index is not None else '-']
    report = run(args, check=True, stdout=PIPE, stdin=DEVNULL, text=True,
                 timeout=max(1, deadline - awake() + 25)).stdout.splitlines()
    if check:
        assert report in (['0'], ['1'])
        return report == ['1']
    status, *records = report
    assert status in ('EXACT', 'CAPPED')
    result = dict(status=status, hist={arm: {} for arm in ARMS},
                  index={arm: {} for arm in ARMS})
    for row in records:
        tag, *data = row.split()
        values = list(map(int, data))
        if tag == 'S':
            result['schedules'], result['nonzero_schedules'] = values
        elif tag == 'T':
            found, valid, letters, classes, en, fi, en_rank, fi_rank = values
            result['truth'] = dict(found=bool(found), retained=bool(valid), letters=letters,
                                   classes=classes, costs=(en, fi), within=(en_rank, fi_rank))
        elif tag == 'H':
            arm, score, letters, classes, count = values
            result['hist'][ARMS[arm]][score, letters, classes] = count
        elif tag == 'I':
            arm, score, letters, first, count = values
            result['index'][ARMS[arm]][score, letters] = (first, count)
        else:
            raise ValueError(row)
    return result


def total_before(bins, key):
    idx = next(i for i, (_, other, _) in enumerate(bins) if other == key)
    return sum(count for _, _, count in bins[:idx])
