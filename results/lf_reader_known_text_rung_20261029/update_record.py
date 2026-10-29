"""Update the lane-1 ledger and existing action-recovery research-map node."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NOTE = 'notes/LF_READER_KNOWN_TEXT_RUNG_20261029.md'


def main():
    pilot = json.loads((HERE / 'PILOT.json').read_text())
    assert pilot['decision'] == 'TOO_WEAK_TO_TELL'
    ledger = ROOT / 'notes/IDEAS.md'
    content = ledger.read_text()
    assert '## Step318 LF reader known-text rung' not in content
    intro, remaining = content.split('\n\n', 1)
    assert len(intro.splitlines()) == 5
    summary = (
        'On October 29, 2026, we added four delivered studies to the shared record and compared two readers on paired synthetic messages.\n'
        'The finite checks and complete rehearsals passed without a cipher correspondence or key replay error.\n'
        'Both readers left exactly one key class in all sixteen pilot outputs, even with only half the known text.\n'
        'The reader using recent input was faster in three of four full-length pairs and one of four shorter pairs, but the pilot was too weak and its mandatory rule stopped the main test.\n'
        'No readable Eye text appeared, and the next task is to find shorter synthetic prefixes that retain several key classes before comparing the readers again.\n'
    )
    addition = '''
## Step318 LF reader known-text rung — October29,2026

|Date / Tier / ID|Hypothesis and expected observation|Test|Result and limits|
|---|---|---|---|
|2026-10-29 / Tier1 / 318-counter|The LF reader's deterministic known history changes no key dimension; projected class blocking counts only distinct observed-card/action keys.|Repeat N4/A2 raw fibre correspondence, then brute-force six N4–N6 fibres per reader and two complete throwaway pair rehearsals.|**CONTROL PASS / UNCLEAR as cipher.** Zero mismatches in 14 selected raw fibres plus eight empty fibres; exact class counts 25/25/2/1/1/1 per reader; all eight rehearsal outputs match planted keys and reject scientific corruption. [Receipt](../results/lf_reader_known_text_rung_20261029/CORRESPONDENCE.json).|
|2026-10-29 / Tier1 / 318-pilot|LF4 makes the same planted deck/action key easier or harder to identify than guarded K0 at fixed known lengths.|Four fresh N12/A4 pairs, body lengths20/24/28 and40/48/56, first SAT cap300s, count-query cap30s, count cap16; close all16 outputs before grading.|**UNCLEAR / TOO WEAK TO TELL; mandated STOP.** All16 outputs have one class/0bits and exactly match planted keys; LF faster full3/4 and half1/4; K0/LF medians full.213051/.185429s, half.155356/.373541s; zero caps, 1,728 pilot physical ticks pass. Estimated 2x-cost sign power.528; no main seeds drawn, no N16/N20, Eye fit, readable text, signal or recovery-gate credit. Delivery-only label-count metadata corrected on the same seals. [Report](LF_READER_KNOWN_TEXT_RUNG_20261029.md).|

The shorter tested rung already identifies the key in both pilot arms, so these counts cannot separate the readers' ambiguity. All preparation and physical checks pass, and the required all-unique pilot stop takes precedence over running the twelve-pair main.

'''
    ledger.write_text(summary + '\n' + addition + remaining)
    map_path = ROOT / 'data/research-map.json'
    data = json.loads(map_path.read_text())
    node = next(n for n in data['nodes'] if n['id'] == 'fingerprint-catalogue')
    assert NOTE not in {x['path'] for x in node['evidence']}
    node['description'] += ' Step318 adds a synthetic paired guarded-LF4/K0 known-text key-class counter, with a mandatory all-unique or underpowered pilot stop before a main.'
    node['observed'] += (' Step318: N4/A2 raw projections match14 selected fibres and8empty fibres; '
        'six N4–N6 class fibres per reader have25/25/2/1/1/1classes. Two full rehearsals pass. '
        'Fresh4paired N12/A4 pilot at half/full lengths has16/16unique exact planted keys,0caps, '
        '1728physical ticks; LF first-SAT faster1/4half and3/4full, K0/LF medians '
        '.155356/.373541s and.213051/.185429s. Power estimate.528 and all-unique rule forceSTOP; '
        'main seeds undrawn, N16/N20 not run, verdictTOO_WEAK_TO_TELL.')
    node['limits'] += (' Step318 is the restricted identity/three-cycle, fixed-shuffle/fixed-reader toy prior, '
        'not fullTC8. Its counts are solver-exhausted without independently checked UNSAT proofs; '
        'the absent-label quotient is trivial on these pilot outputs. A delivery-only all-labels-present '
        'assertion was corrected for two11/12-label half packets; no key/count/physical result changed. '
        'The four-pair pilot supplies no12-pair verdict or Eye/recovery-gate credit.')
    node['next'] = ('After new owner direction, locate shorter known-prefix lengths that preserve multiple '
        'classes on fresh paired N12/A4 toys, then power-check LF/K0 class-count separation before a main.')
    node['evidence'].append({'path': NOTE, 'label':
        'Step318 known-text rung: counter/rehearsal pass; all16 pilot outputs unique, mandated too-weak stop.'})
    map_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
