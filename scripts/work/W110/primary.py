"""Run the frozen W110 calibration, then the 274-mask Eye audit."""

from collections import Counter
from hashlib import sha256
import json
import time

from audit import ROOT, audit_mask, find_embedding, mask_menu, offset_rows
from calibrate import full_size_calibration, tiny_sheets, tiny_timing
from replay import csv_windows, explicit_offset_profile, replay_proof, respects_offsets
from wheel_piecewise_probe import load_inputs

RESULTS = ROOT / 'results/work/W110'
PIECEWISE = 'results/wheel_piecewise_probe.json'
ORIGINAL = 'results/wheel_constraints.json'
JSON_CORPUS = 'data/derived/messages.json'
CSV_CORPUS = 'data/derived/trigrams.csv'
MODULUS = 83
# The recorded body lengths in notes/EYE_FACTS.md, plus the stored cell 0.
LENGTHS = dict(zip(('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5'),
                   (99, 103, 118, 102, 137, 124, 119, 120, 114)))


def write_json(path, value):
    path.write_text(json.dumps(value, separators=(',', ':'), sort_keys=True) + '\n', encoding='utf-8')


def layout_from_receipt():
    receipt = json.loads((ROOT / PIECEWISE).read_text(encoding='utf-8'))
    layout = [{'family': name, 'pattern': family['pattern'],
               'locations': [(window['message'], window['start']) for window in family['windows']]}
              for name, family in receipt['families'].items()]
    assert [len(family['pattern']) for family in layout] == [9, 12, 14]
    assert [len(family['locations']) for family in layout] == [6, 3, 4]
    return receipt, layout


def eye_families(receipt, layout):
    for path, digest in receipt['input_sha256'].items():
        assert path in {ORIGINAL, JSON_CORPUS}
        assert sha256((ROOT / path).read_bytes()).hexdigest() == digest
    seqs, rebuilt = load_inputs()
    assert list(rebuilt) == [family['family'] for family in layout]
    assert rebuilt == receipt['families']
    assert dict((name, len(values)) for name, values in seqs.items()) == LENGTHS
    families = tuple(tuple(tuple(window['values']) for window in family['windows'])
                     for family in rebuilt.values())
    independent, csv_messages = csv_windows(ROOT / CSV_CORPUS, layout)
    assert csv_messages == seqs
    assert independent == families
    assert set().union(*(set(values) for values in seqs.values())) == set(range(MODULUS))
    return families, independent


def pair_id(masks):
    return tuple(index for index, clocks in enumerate(masks) if clocks)


def analyze_eye(families, independent):
    cpu_start = time.process_time()
    wall_start = time.monotonic()
    cpu_deadline = cpu_start + 1200
    widths = [len(family[0]) for family in families]
    menu = tuple(mask_menu(widths))
    assert len(menu) == len(set(menu)) == 274
    records = []
    pair_deadlines = {}
    for masks in menu:
        if time.process_time() >= cpu_deadline:
            break
        record = audit_mask(families, masks, MODULUS)
        independent_rank, forced_pairs = explicit_offset_profile(independent, masks, MODULUS)
        assert independent_rank == record['rank']
        assert bool(forced_pairs) == (record['proof'] is not None)
        record['forced_pairs'] = forced_pairs
        if record['proof'] is not None:
            replay_proof(independent, record, MODULUS)
        else:
            pair = pair_id(masks)
            if pair not in pair_deadlines:
                pair_deadlines[pair] = time.monotonic() + 90
            status, wheel, nodes = find_embedding(offset_rows(families, masks, MODULUS), MODULUS,
                                                  pair_deadlines[pair], cpu_deadline)
            record['embedding'] = {'status': status, 'nodes': nodes}
            if wheel is not None:
                assert respects_offsets(independent, masks, wheel, MODULUS)
                record['embedding']['assignment_sha256'] = sha256(bytes(wheel)).hexdigest()
        records.append(record)
    return {'menu_size': len(menu), 'records': records, 'unrun': len(menu) - len(records),
            'cpu_seconds': time.process_time() - cpu_start, 'wall_seconds': time.monotonic() - wall_start}


def main():
    receipt, layout = layout_from_receipt()
    cpu_start = time.process_time()
    wall_start = time.monotonic()
    timings = tiny_timing()
    print('Independent exhaustive rotation timing complete', flush=True)
    tiny = tiny_sheets()
    full_size = full_size_calibration(layout, LENGTHS)
    calibration = {'tiny_timing': timings, 'tiny_sheets': tiny, **full_size,
                   'cpu_seconds': time.process_time() - cpu_start,
                   'wall_seconds': time.monotonic() - wall_start}
    write_json(RESULTS / 'calibration.json', calibration)
    print('Control receipt sealed before the Eye comparison', flush=True)
    families, independent = eye_families(receipt, layout)
    result = analyze_eye(families, independent)
    result['layout'] = layout
    result['input_sha256'] = {path: sha256((ROOT / path).read_bytes()).hexdigest()
                              for path in (PIECEWISE, ORIGINAL, JSON_CORPUS, CSV_CORPUS)}
    result['registered_checks_only'] = True
    write_json(RESULTS / 'primary.json', result)
    print(json.dumps({'masks_processed': len(result['records']),
                      'ranks': dict(Counter(record['rank'] for record in result['records'])),
                      'certified': sum(record['proof'] is not None for record in result['records']),
                      'unrun': result['unrun'], 'eye_cpu_seconds': result['cpu_seconds'],
                      'calibration_cpu_seconds': calibration['cpu_seconds']}, sort_keys=True))


if __name__ == '__main__':
    main()
