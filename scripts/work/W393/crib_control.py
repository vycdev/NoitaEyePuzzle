"""Independently verify the wrong-root contradictions from the sealed wire cribs."""
from collections import defaultdict
import json
from pathlib import Path
import subprocess

BULK = Path('generated/work_W393/cohort')
RESULT = Path('results/work/W393')


def certificate(packet):
    seen = {}
    same_card = defaultdict(set)
    for row, crib in zip(packet['glyphs'], packet['crib'], strict=True):
        anchor = ()
        offset = 0
        for i, token in enumerate(crib):
            prefix = tuple(row[:i+1])
            before = seen.setdefault(prefix, token)
            if before != token:
                return dict(contradiction='Different reads at the same wire prefix', prefix=prefix,
                            token_pair=[before, token])
            same_card[anchor, row[i]].add((token, offset))
            if token == 26:
                anchor = prefix
                offset = 0
            else:
                offset += 1
    links = defaultdict(list)
    for (anchor, glyph), cells in sorted(same_card.items()):
        reference, position = min(cells)
        for target, offset in sorted(cells - {(reference, position)}):
            step = (position-offset) % 83
            links[reference].append((target, step, len(anchor), glyph))
            links[target].append((reference, -step % 83, len(anchor), glyph))
    remaining = set(links)
    while remaining:
        start = min(remaining)
        coords = {start:0}
        explanation = {start:[]}
        pending = [start]
        while pending:
            a = pending.pop()
            for b, step, anchor_len, glyph in links[a]:
                value = (coords[a]+step) % 83
                edge = [a,b,step,anchor_len,glyph]
                if b not in coords:
                    coords[b] = value
                    explanation[b] = [*explanation[a], edge]
                    pending.append(b)
                elif coords[b] != value:
                    return dict(contradiction='Nonzero cycle sum', left=[*explanation[a], edge],
                                right=explanation[b], residues=[value, coords[b]])
        by_offset = {}
        for token, residue in coords.items():
            previous = by_offset.setdefault(residue, token)
            if previous != token:
                return dict(contradiction='Distinct readers forced to coincide',
                            left=explanation[previous], right=explanation[token],
                            tokens=[previous,token], residue=residue)
        remaining.difference_update(coords)
    raise AssertionError('No independent reader-offset contradiction')


def main():
    assert (RESULT/'seal.json').exists()
    cohort = json.loads((RESULT/'cohort.json').read_text())
    proofs = {item['group']:certificate(json.loads((BULK/ticket/'packet.json').read_text()))
              for ticket,item in cohort['by_ticket'].items() if item['arm'] == 'wrong'}
    assert len(proofs) == 4
    utc = subprocess.check_output(['date','-u','+%Y-%m-%dT%H:%M:%SZ'], text=True).strip()
    (RESULT/'wrong_crib.json').write_text(json.dumps(dict(utc=utc, certificates=proofs),indent=2)+'\n')
    print([(i,p['contradiction']) for i,p in sorted(proofs.items())])


if __name__ == '__main__':
    main()
