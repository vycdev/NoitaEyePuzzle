#!/usr/bin/env python3
"""Cross-check W355 receipt integrity and a source-implied bigram obstruction."""

import csv
import hashlib
import json
from collections import Counter, defaultdict
from random import Random

from replay_qin import check_scan
from screen_qin import CSV, MENU, OUTPUT, decide, placements, plants, save, seal


def load(name):
    return json.loads((OUTPUT / name).read_bytes())


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bigram_obstruction():
    """Both long source forms repeat a within-syllable bigram across syllables."""
    lanes = defaultdict(list)
    with CSV.open(newline='') as source:
        for row in csv.DictReader(source):
            index, pair = int(row['index']), int(row['row_pair'])
            if index >= 2 and pair in (0, 1):
                lanes[row['message'], pair].append(int(row['value']))
    assert len(lanes) == 18
    report = []
    for (panel, pair), values in lanes.items():
        grams = Counter(zip(values, values[1:]))
        repeats = sum(count - 1 for count in grams.values())
        assert len(values) == (24, 26)[pair] and repeats == 0
        report.append(dict(panel=panel, row_pair=pair, cells=len(values),
                           distinct_cells=len(set(values)), repeated_bigrams=repeats))
    return report


def fault_controls(primary):
    starts = tuple(tuple(parts) for parts in primary['native_pair_starts'].values())
    lengths = tuple(primary['lengths'].values())
    rng = Random(2026120535513)
    cases = []
    for unit in ('syllable', 'letter'):
        for down in ('GAO', 'WEI'):
            index = MENU.index((unit, down, 'body1', (0, 1, 2)))
            declaration = MENU[index]
            packet, charts, _ = plants(lengths, starts, declaration, rng, independent=False)
            original = seal(packet[:3], starts)
            layout = placements(starts, declaration)
            for panel in (0, 4, 8):
                place, _ = layout[panel]
                # Change one token while keeping the observed no-double property.
                fixed = set(charts[0].values()) | {packet[panel][place - 1], packet[panel][place + 1]}
                replacement = next(i for i in range(83) if i not in fixed)
                modified_body = packet[panel][:place] + (replacement,) + packet[panel][place + 1:]
                modified = packet[:panel] + (modified_body,) + packet[panel + 1:]
                assert len(modified) == 9 and all(a != b for a, b in zip(modified_body, modified_body[1:]))
                sealed = seal(modified[:3], starts)
                result = decide(modified[3:], starts, sealed)
                check_scan(modified, starts, result)
                if panel == 0:
                    assert original[index] is not None and sealed[index] is None
                else:
                    assert sealed == original and result[index]['chart'] == original[index]
                    # The group contains all three formulas, so take its full token count.
                    expected = [sum(len(form) for _, form in layout[:3])] * 2
                    expected[(panel - 3) // 3] -= 1
                    assert result[index]['hits'] == expected
                assert not result[index]['call']
                cases.append(dict(unit=unit, down=down, panel=panel, hits=result[index]['hits']))
    return cases


def main():
    primary = load('screen.json')
    heldout = load('movable.json')
    gapped = load('gapped.json')
    alignment = load('alignment.json')
    schedule = load('rank_schedule.json')
    assert sha256(OUTPUT / 'training_seal.json') == primary['training_seal_sha256']
    assert sha256(OUTPUT / 'gapped_seal.json') == gapped['seal_sha256']
    for source in heldout['source']:
        artifact = source['seal']
        assert sha256(OUTPUT / artifact['path']) == artifact['sha256']
    assert len(alignment['eye']) == len(primary['eye_rows']) == 48
    assert len(gapped['coverage']) == gapped['declarations'] == 3660
    assert len(schedule['scores']) == len(heldout['source']) == 6
    assert len(primary['shuffle_maxima']) == 399
    assert all(len(law['maxima']) == 399 for law in heldout['conditional_nulls'])
    assert primary['inclusive_tail_numerator'] == 1 + sum(n >= primary['eye_max'] for n in primary['shuffle_maxima'])
    for law in heldout['conditional_nulls']:
        assert law['inclusive_numerator'] == 1 + sum(n >= heldout['source'][0]['maximum'] for n in law['maxima'])
    faults = fault_controls(primary)
    obstruction = bigram_obstruction()
    save('verification.json', dict(one_cell_faults=faults, bigram_obstruction=obstruction,
                                  early_bigrams=sum(row['cells'] - 1 for row in obstruction)))
    print(f'{len(faults)} single-cell faults detected and {len(obstruction)} physical row-pair bigram certificates')


if __name__ == '__main__':
    main()
