"""Regenerate a ranked Noita opening handoff from the frozen source and rules."""

import argparse
from pathlib import Path

from nc1957_run import read, write
from op1975_model import ARMS, GEN, OUT, ROOT, Sheet, awake, build, disk, labels, native, ranked_bins
from os1967_cases import CORPORA, plant, words
from os1967_run import setup

HANDOFF_1967 = ROOT / 'results/opensched_1967_20261128/HANDOFF.json'


def rebuild(name, depth, cap, out):
    deadline = awake() + cap

    def tick():
        if awake() >= deadline:
            raise TimeoutError('Handoff regeneration awake cap')

    rule = read(OUT / 'RULE.json')
    if name == 'eyes':
        glyphs = labels(read(HANDOFF_1967)['canonical_openings'], depth)
    else:
        language, case = name[:2], int(name[2:]) - 1
        cipher, _, _ = plant(setup(rule), words(ROOT / CORPORA[language]),
                             rule['seeds'][language][case], tick)
        glyphs = labels(cipher, depth)
    sheet = Sheet(glyphs, rule['priors'], tick)
    disk()
    build()
    out.mkdir(parents=True)
    wire = sheet.wire(out / 'sheet.wire')
    result = native(sheet, wire, deadline, index=out / 'index')
    if result['status'] != 'EXACT':
        raise TimeoutError(f"Regeneration capped after {result['schedules']} schedules")
    counts = [sum(result['hist'][arm].values()) for arm in ARMS]
    assert len(set(counts)) == 1
    bins = {arm: [[*key, n, *result['index'][arm][key[:2]]]
                  for _, key, n in ranked_bins(result['hist'][arm], arm, rule['priors'])]
            for arm in ARMS}
    write(out / 'ranked.json', dict(status='EXACT', total=counts[0], glyphs=glyphs,
                                   priors=rule['priors'], deck=sheet.deck,
                                   alphabet=sheet.alphabet, bins=bins,
                                   body_order=rule['body_order']))
    print(f'{out}: {counts[0]:,} patterns')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=('eyes', *(f'{arm[:2]}{i}' for arm in ARMS for i in range(1, 5))))
    parser.add_argument('depth', type=int, choices=(9, 10, 11, 12))
    parser.add_argument('--awake-seconds', type=float, required=True)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    out = (args.out or GEN / f'{args.case}-k{args.depth}').resolve()
    if not out.is_relative_to(GEN.resolve()):
        raise ValueError('Keep generated packs under this step’s ignored directory')
    rebuild(args.case, args.depth, args.awake_seconds, out)


if __name__ == '__main__':
    main()
