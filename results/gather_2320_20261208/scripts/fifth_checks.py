#!/usr/bin/env python3
"""Fifth-session record checks for step 2320. Reads notes/IDEAS.md only.

Writes continuation4/findability_fifth.tsv and continuation4/paste_shapes.tsv.
No statistic, no test, no Eye-derived file.
"""
import csv
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(ROOT, 'results', 'gather_2320_20261208', 'continuation4')

LEDGER = os.path.join(ROOT, 'notes', 'IDEAS.md')
ALIGN = os.path.join(ROOT, 'results', 'gather_2320_20261208', 'docket_align.tsv')

lines = open(LEDGER).read().split('\n')
ids = [r['id'] for r in csv.DictReader(open(ALIGN), delimiter='\t')]


def canon(i):
    pat = re.compile(r'^\|\s*' + re.escape(i) + r'\s*\|')
    return [n for n, l in enumerate(lines, 1) if pat.match(l)]


def paste(i):
    pat = re.compile(r'^\|\s*\d{4}-\d\d-\d\d\s*/\s*Tier1\s*/\s*' + re.escape(i) + r'\s*\|')
    return [n for n, l in enumerate(lines, 1) if pat.match(l)]


os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'findability_fifth.tsv'), 'w', newline='') as fh:
    w = csv.writer(fh, delimiter='\t')
    w.writerow(['id', 'canonical_rows', 'pasted_rows', 'substring_hits',
                'delimited_hits', 'verdict'])
    for i in ids:
        c, p = canon(i), paste(i)
        sub = [n for n, l in enumerate(lines, 1) if i in l]
        dpat = re.compile(r'(?<![0-9A-Za-z-])' + re.escape(i) + r'(?!\d)')
        dl = [n for n, l in enumerate(lines, 1) if dpat.search(l)]
        if len(c) + len(p) == 0:
            v = 'absent (by design)'
        elif len(c) + len(p) > 1:
            v = 'duplicate'
        else:
            v = 'one row'
        w.writerow([i, len(c), len(p), len(sub), len(dl), v])

paste_re = re.compile(r'^\|\s*\d{4}-\d\d-\d\d\s*/\s*Tier1\s*/\s*I\d{4}-\d+\s*\|')
with open(os.path.join(OUT, 'paste_shapes.tsv'), 'w', newline='') as fh:
    w = csv.writer(fh, delimiter='\t')
    w.writerow(['line', 'cells', 'id', 'wellformed_4'])
    for n, l in enumerate(lines, 1):
        if paste_re.match(l):
            cells = [x.strip() for x in l.strip().strip('|').split('|')]
            w.writerow([n, len(cells), cells[0].split('/')[-1].strip(),
                        'yes' if len(cells) == 4 else 'no'])
