"""Frozen two-stage W368 literal compatibility screen."""

import argparse
import csv
from dataclasses import dataclass
from functools import lru_cache
import hashlib
from itertools import chain, product
import json
from pathlib import Path
import random
import re
import subprocess
import sys
import time
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BOOK = ROOT / 'data/reference_texts/kalevala_finnish_pg7000.txt'
ATLAS = ROOT / 'notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md'
ATLAS_JSON = ROOT / 'results/eye_passage_context_atlas_20261029/ATLAS.json'
CSV = ROOT / 'data/derived/trigrams.csv'
MESSAGES = ROOT / 'data/derived/messages.json'
GENERATED = ROOT / 'generated/work_W368'
RESULTS = ROOT / 'results/work/W368'
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
LENGTHS = dict(zip(NAMES, (98, 102, 117, 101, 136, 123, 118, 119, 113)))
LINE_NUMBERS = (17990, 17991, 17992, 17993, 19356, 19357, 19358, 19359)
WORD = re.compile("[a-zåäö]+(?:['-][a-zåäö]+)*")
ROW = re.compile(r'^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)')
SOURCE_SEED = 368225399
PLANT_SEED = 368225317

sys.path.insert(0, str(HERE.parent / 'W328'))
from metre import PARSERS, syllabify


@dataclass(frozen=True)
class Setting:
    row: str
    panels: tuple
    core: tuple
    assignment: int
    mode: str
    unit: str
    starts: tuple
    eligible: bool

    @property
    def key(self):
        return f'{self.row}/{self.unit}/{self.mode}/{self.assignment}'


def utc():
    return subprocess.check_output(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ'], text=True).strip()


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n').encode()


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def write(path, value):
    path.write_bytes(json_bytes(value))


def letters(text):
    return tuple(c for c in unicodedata.normalize('NFC', text.upper()) if c.isalpha())


def load_source():
    physical = BOOK.read_text(encoding='utf-8-sig').splitlines()
    printed = tuple(physical[i - 1].strip() for i in LINE_NUMBERS)
    normalized = [unicodedata.normalize('NFC', line.lower()).replace('’', "'") for line in printed]
    words = tuple(tuple(WORD.findall(line)) for line in normalized)
    letter_words = tuple(tuple(letters(word) for word in line) for line in words)
    assert tuple(tuple(chain.from_iterable(line)) for line in letter_words) == tuple(map(letters, printed))
    assert ''.join(letters(printed[0])) == 'SIELLONSAMPOSAATETTUNA'
    assert ''.join(letters(printed[4])) == 'JOOLISIELTÄSAMPOSAATU'
    units = {'letters': letter_words}
    policies = {}
    for policy in PARSERS:
        parsed = tuple(tuple(tuple(s.text.upper() for s in syllabify(word, policy))
                             for word in line) for line in words)
        for original, tokens in zip(letter_words, parsed):
            assert all(tuple(chain.from_iterable(syllables)) == spell
                       for syllables, spell in zip(tokens, original))
        existing = next((name for name, value in units.items() if value == parsed), None)
        name = existing or f'syllables-{policy}'
        units[name] = parsed
        policies[policy] = name
    return printed, words, units, policies


def sections(units, word_orders=None):
    if word_orders is None:
        word_orders = tuple(tuple(range(len(line))) for line in units['letters'])
    result = {}
    for name, source in units.items():
        ordered = tuple(tuple(source[i][w] for w in order) for i, order in enumerate(word_orders))
        flattened = tuple(tuple(chain.from_iterable(line)) for line in ordered)
        result[name] = tuple((flattened[i:i + 4], tuple(len(line[-1]) for line in ordered[i:i + 4]))
                             for i in (0, 4))
    return result


def load_atlas():
    rows = []
    for line in ATLAS.read_text().splitlines():
        if match := ROW.match(line):
            row, a, lo1, hi1, b, lo2, hi2 = match.groups()
            rows.append((row, (a, b), ((int(lo1), int(hi1)), (int(lo2), int(hi2)))))
    assert [row[0] for row in rows] == [f'P{i:02}' for i in range(1, 19)]
    assert all(hi1 - lo1 == hi2 - lo2 for _, _, ((lo1, hi1), (lo2, hi2)) in rows)
    return tuple(rows)


def load_eyes():
    pillars = {name: [] for name in NAMES}
    with CSV.open(newline='') as handle:
        for row in csv.DictReader(handle):
            name = row['message'][0].upper() + row['message'][-1]
            assert int(row['index']) == len(pillars[name])
            value = int(row['value'])
            assert value == int(row['digits_base5'], 5)
            pillars[name].append(value)
    assert all(len(pillars[name]) == LENGTHS[name] + 1 and pillars[name][1] == 66 for name in NAMES)
    return {name: tuple(pillars[name][1:]) for name in NAMES}


def menu(atlas, source, lengths=LENGTHS):
    result = []
    for (row, panels, core), unit, mode, assignment in product(atlas, source, ('start', 'flank'), (0, 1)):
        lines = [source[unit][leg ^ assignment][0] for leg in range(2)]
        starts = tuple(a - (len(passage[0]) if mode == 'flank' else 0)
                       for (a, _), passage in zip(core, lines))
        eligible = all(start >= 0 and start + sum(map(len, passage)) <= lengths[panel]
                       for panel, start, passage in zip(panels, starts, lines))
        result.append(Setting(row, panels, core, assignment, mode, unit, starts, eligible))
    return result


def glyph_chart(rng, tokens, marker_position=None):
    domain = sorted(set(tokens))
    if marker_position is None:
        return dict(zip(domain, rng.sample(range(83), len(domain))))
    marker_token = tokens[marker_position]
    domain.remove(marker_token)
    out = dict(zip(domain, rng.sample([rank for rank in range(83) if rank != 66], len(domain))))
    out[marker_token] = 66
    return out


def make_plant(setting, source, rng, adverse_kind):
    fixed = {name: {0: 66} for name in NAMES}
    charts = []
    for leg, (name, start) in enumerate(zip(setting.panels, setting.starts)):
        lines, _ = source[setting.unit][leg ^ setting.assignment]
        text = tuple(chain.from_iterable(lines))
        chart = glyph_chart(rng, text, 0 if start == 0 else None)
        charts.append(chart)
        fixed[name].update((start + j, chart[token]) for j, token in enumerate(text))
    bodies = {}
    for name, length in LENGTHS.items():
        body = []
        for cell in range(length):
            if cell in fixed[name]:
                value = fixed[name][cell]
            else:
                banned = {fixed[name].get(cell + 1), body[-1] if body else None}
                value = rng.choice([rank for rank in range(83) if rank not in banned])
            body.append(value)
        bodies[name] = tuple(body)
    theft_leg = 1 ^ setting.assignment
    theft_panel = setting.panels[theft_leg]
    theft_lines, _ = source[setting.unit][1]
    stop = setting.starts[theft_leg] + sum(map(len, theft_lines))
    tail = tuple(chain.from_iterable(theft_lines[2:]))
    adverse_tape = list(bodies[theft_panel])
    if adverse_kind == 'ending':
        ranks = set(charts[theft_leg].values())
        adverse_tape[stop - 1] = rng.choice([rank for rank in range(83) if rank not in ranks])
        adverse_chart = None
    else:
        adverse_chart = glyph_chart(rng, tail)
        adverse_tape[stop - len(tail):stop] = [adverse_chart[token] for token in tail]
    adverse = dict(bodies)
    adverse[theft_panel] = tuple(adverse_tape)
    return bodies, adverse, {'charts': charts, 'adverse_chart': adverse_chart, 'adverse_kind': adverse_kind}


def named_plants(settings, source):
    groups = {}
    for setting in settings:
        if setting.eligible:
            groups.setdefault((setting.unit, setting.mode, setting.assignment), []).append(setting)
    strata = sorted(groups)
    for index in range(24):
        cycle, offset = divmod(index, len(strata))
        group = groups[strata[offset]]
        yield group[cycle % len(group)], ('ending' if index % 2 == 0 else 'transport')


def cases(eyes, atlas, words, units):
    original = sections(units)
    settings = menu(atlas, original)
    yield 'eye', eyes, original, None, None
    rng = random.Random(PLANT_SEED)
    for i, (setting, adverse_kind) in enumerate(named_plants(settings, original), 1):
        good, bad, truth = make_plant(setting, original, rng, adverse_kind)
        yield f'positive-{i:02}', good, original, setting.key, truth
        yield f'adverse-{i:02}', bad, original, setting.key, truth
    rng = random.Random(SOURCE_SEED)
    for i in range(1, 400):
        word_orders = [list(range(len(line))) for line in words]
        for line in word_orders:
            rng.shuffle(line)
        yield f'shuffle-{i:03}', eyes, sections(units, word_orders), None, word_orders


def conflict(token, glyph, position, chart, inverse, first_token, first_glyph):
    if token in chart and chart[token] != glyph:
        return ['forward', first_token[token], position, token, chart[token], glyph]
    if glyph in inverse and inverse[glyph] != token:
        return ['inverse', first_glyph[glyph], position, glyph, inverse[glyph], token]
    return None


def add(token, glyph, position, chart, inverse, first_token, first_glyph):
    chart[token] = glyph
    inverse[glyph] = token
    first_token.setdefault(token, position)
    first_glyph.setdefault(glyph, position)


def learn(tape, start, lines):
    chart, inverse, first_token, first_glyph = {}, {}, {}, {}
    for position, token in enumerate(chain.from_iterable(lines[:2]), start):
        glyph = tape[position]
        failure = conflict(token, glyph, position, chart, inverse, first_token, first_glyph)
        if failure is not None:
            return {'failure': failure}
        add(token, glyph, position, chart, inverse, first_token, first_glyph)
    return {'chart': chart, 'positions': first_token}


def heldout(lines, ending_widths, start):
    cursor = start + len(lines[0]) + len(lines[1])
    for line_index in (2, 3):
        line = lines[line_index]
        ending = len(line) - ending_widths[line_index]
        for rank, token in enumerate(line):
            yield line_index + 1, cursor + rank, token, rank >= ending
        cursor += len(line)


def train_setting(setting, bodies, source):
    if not setting.eligible:
        return None
    parts = [source[setting.unit][leg ^ setting.assignment] for leg in range(2)]
    runs = [learn(bodies[name], start, lines)
            for name, start, (lines, _) in zip(setting.panels, setting.starts, parts)]
    for leg, (run, start, (lines, widths)) in enumerate(zip(runs, setting.starts, parts)):
        if 'chart' not in run:
            continue
        other = runs[leg ^ 1].get('chart', {})
        run['forecasts'] = [[line, pos, token, run['chart'][token], other.get(token), ending]
                            for line, pos, token, ending in heldout(lines, widths, start)
                            if token in run['chart']]
    return runs


def extend(run, other, tape, start, lines, widths, unit):
    if 'failure' in run:
        return {'status': 'train'}
    chart = dict(run['chart'])
    inverse = {glyph: token for token, glyph in chart.items()}
    first_token = dict(run['positions'])
    first_glyph = {glyph: first_token[token] for token, glyph in chart.items()}
    names = {forecast[2] for forecast in run['forecasts']}
    bad = [row for row in run['forecasts'] if row[3] != tape[row[1]]]
    for _, pos, token, _, cross, _ in run['forecasts']:
        if cross is not None and tape[pos] in inverse and inverse[tape[pos]] == token:
            assert other['chart'][inverse[tape[pos]]] == cross
    first_failure = None
    first_ending_failure = None
    ending_errors = [[row[0], row[1], row[2], row[3], tape[row[1]]] for row in bad if row[5]]
    for _, pos, token, ending in heldout(lines, widths, start):
        glyph = tape[pos]
        failure = conflict(token, glyph, pos, chart, inverse, first_token, first_glyph)
        if failure is not None:
            if first_failure is None:
                first_failure = failure
            if ending and first_ending_failure is None:
                first_ending_failure = failure
        else:
            add(token, glyph, pos, chart, inverse, first_token, first_glyph)
    status = ('forecast' if bad else 'extension' if first_failure else
              'support' if len(names) < (4 if unit == 'letters' else 2) else 'pass')
    result = {'status': status, 'named_types': len(names), 'named_cells': len(run['forecasts']),
              'bad_forecasts': len(bad), 'first_failure': first_failure,
              'first_ending_failure': first_ending_failure, 'ending_errors': ending_errors}
    if status == 'pass':
        scope = tuple(chain.from_iterable(lines))
        observed = tape[start:start + len(scope)]
        assert tuple(chart[t] for t in scope) == observed
        assert tuple(inverse[g] for g in observed) == scope
        result['chart'] = chart
    return result


def grade_setting(setting, runs, bodies, source):
    if runs is None:
        return {'status': 'bounds'}
    legs = [extend(run, runs[leg ^ 1], bodies[name], start,
                   *source[setting.unit][leg ^ setting.assignment], setting.unit)
            for leg, (run, name, start) in enumerate(zip(runs, setting.panels, setting.starts))]
    for label in ('train', 'forecast', 'extension', 'support'):
        if any(leg['status'] == label for leg in legs):
            return {'status': label, 'legs': legs}
    return {'status': 'pass', 'legs': legs}


def pair_score(edges):
    adjacency = {name: set() for name in NAMES}
    for a, b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)

    @lru_cache(maxsize=None)
    def match(remaining):
        if not remaining:
            return 0
        first, rest = remaining[0], remaining[1:]
        options = [match(rest)]
        options.extend(1 + match(tuple(n for n in rest if n != partner))
                       for partner in rest if partner in adjacency[first])
        return max(options)

    return match(NAMES)


def equal_partition(a, b):
    return all((a[i] == a[j]) == (b[i] == b[j]) for i in range(len(a)) for j in range(i))


def compact_case(settings, grades):
    passing = [setting for setting, grade in zip(settings, grades) if grade['status'] == 'pass']
    return {'passes': [s.key for s in passing], 'score': pair_score([s.panels for s in passing])}


def main(stage):
    begin = time.perf_counter()
    stamped = utc()
    printed, words, units, policies = load_source()
    atlas = load_atlas()
    eyes = load_eyes()
    original = sections(units)
    settings = menu(atlas, original)
    GENERATED.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    bulk = GENERATED / 'training.jsonl'
    seal = GENERATED / 'training_seal.json'
    inputs = {str(p.relative_to(ROOT)): sha(p.read_bytes())
              for p in (BOOK, CSV, ATLAS, HERE / 'screen.py', HERE.parent / 'W328/metre.py')}
    eye_runs = None
    if stage == 'train':
        with bulk.open('wb') as handle:
            for label, bodies, source, _, _ in cases(eyes, atlas, words, units):
                trained = [train_setting(s, bodies, source) for s in settings]
                handle.write(json_bytes([label, sha(json_bytes(bodies)), trained]))
                if label == 'eye':
                    eye_runs = trained
        record = {'started_utc': stamped, 'sealed_utc': utc(), 'inputs': inputs,
                  'sha256': sha(bulk.read_bytes()), 'bytes': bulk.stat().st_size,
                  'seconds': round(time.perf_counter() - begin, 6),
                  'settings': len(settings), 'eligible': sum(s.eligible for s in settings),
                  'settings_both_trained_eye': sum(r is not None and all('chart' in leg for leg in r)
                                                   for r in eye_runs)}
        write(seal, record)
        print(json.dumps(record))
        return
    record = json.loads(seal.read_bytes())
    assert record['sha256'] == sha(bulk.read_bytes()) and record['inputs'] == inputs
    report = {'started_utc': stamped, 'seal': record, 'source': printed, 'line_numbers': LINE_NUMBERS,
              'units': units, 'policies': policies,
              'settings': {s.key: {'panels': s.panels, 'starts': s.starts, 'eligible': s.eligible,
                                   'core': s.core} for s in settings},
              'plants': {}, 'shuffles': {}}
    with bulk.open('rb') as handle:
        for label, bodies, source, planted, truth in cases(eyes, atlas, words, units):
            sealed_label, digest, training = json.loads(handle.readline())
            assert (sealed_label, digest) == (label, sha(json_bytes(bodies)))
            grades = [grade_setting(s, tr, bodies, source) for s, tr in zip(settings, training)]
            summary = compact_case(settings, grades)
            status_codes = ''.join({'bounds': 'B', 'train': 'T', 'forecast': 'F',
                                    'extension': 'X', 'support': 'S', 'pass': 'P'}[g['status']] for g in grades)
            summary['profile'] = status_codes
            if label == 'eye':
                report['eye'] = summary
                report['eye_settings'] = {s.key: {'training': tr, 'grade': g}
                                          for s, tr, g in zip(settings, training, grades)}
            elif planted:
                s = next(s for s in settings if s.key == planted)
                idx = settings.index(s)
                a, b = [bodies[name][lo:hi] for name, (lo, hi) in zip(s.panels, s.core)]
                report['plants'][label] = {**summary, 'setting': planted, 'truth': truth,
                                           'body_hash': digest, 'training': training[idx], 'grade': grades[idx],
                                           'raw_doubles': sum(a == b for t in bodies.values() for a, b in zip(t, t[1:])),
                                           'nominated_core_isomorphic': equal_partition(a, b)}
            else:
                report['shuffles'][label] = {**summary, 'order': truth}
        assert not handle.read(1)
    report['end_utc'] = utc()
    report['seconds'] = round(time.perf_counter() - begin, 6)
    report['inclusive_tail_numerator'] = 1 + sum(r['score'] >= report['eye']['score']
                                                for r in report['shuffles'].values())
    write(RESULTS / 'primary.json', report)
    summary = {k: v for k, v in report['eye'].items() if k != 'profile'}
    summary.update(positive=sum(r['grade']['status'] == 'pass' for n, r in report['plants'].items()
                                if n.startswith('positive')),
                   adverse=sum(r['grade']['status'] == 'pass' for n, r in report['plants'].items()
                               if n.startswith('adverse')),
                   tail=report['inclusive_tail_numerator'], seconds=report['seconds'])
    print(json.dumps(summary))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('train', 'grade'))
    main(parser.parse_args().stage)
