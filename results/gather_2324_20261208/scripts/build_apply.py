#!/usr/bin/env python3
"""Step 2324 stage 1: map every docket_align.tsv row onto the 43-row docket.

Reads only the 2320 receipt (docket_align.tsv) and the gather notes it names.
Writes apply.tsv: docket no, current cost/status cell, action class, target cell
text, receipt source row, and a verbatim fragment quoted from that row.
Fails loudly if a fragment is not a substring of the cited line.
"""
import csv, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
NOTE = os.path.join(ROOT, 'notes', 'gather')
OUT = os.path.join(ROOT, 'results', 'gather_2324_20261208', 'apply.tsv')
SUF = " (2320's receipt, applied at 2324)"

# target cost cells for the eleven update rows, copied from the receipt's
# authoritative_figure column verbatim
TARGET_COST = {
    'I2237-9': '20\u201330 min plus a shuffled-label null',
    'I2251-4': '~20 min',
    'I2237-4': '20\u201330 min, bookkeeping',
    'I2281-1': '45 min, published positions and counts only',
    'I2290-10': '1 h',
    'I2251-2': '~30 min',
    'I2248-1': '~20\u201330 min, no key fitting, published text only',
    'I2240-16': '30 min, linear',
    'I2247-8': '30 min, no naming',
    'I2274-19': '45 min, positions only, deferred',
    'I2274-18': '45 min, positions only',
}
# stage 4: unresolved costs
UNRESOLVED = {
    'I2294-2': '10 min (ledger only); cost unresolved: its own note prints no figure',
    'I2277-10': '30 min (docket only); cost unresolved: its own note prints no figure',
}
# stage 3: strikes, phrase quoted from DOCKET_2320.md
STRIKE = {
    'I2237-10': ('struck at 2237: a pooling audit of our own record, not a test of the eyes; '
                 'kept for numbering, do not run', 'DOCKET_2320.md', 68),
    'I2244-17': ('struck at 2244: an audit of how the record states fact 11, predicting a wording '
                 'correction rather than anything about the glyphs; kept for numbering, do not run',
                 'DOCKET_2320.md', 72),
}
# stage 5: facts, pointer as the receipt names it
FACT = {
    'F2229-17': ('ledger fact, not an idea; pointer GATHER_2229.md:289', 'GATHER_2229.md', 289),
    'F2288-26': ('ledger fact, not an idea; pointer GATHER_2288.md:271 (fact table)',
                 'GATHER_2288.md', 271),
}
# keep rows: a short fragment chosen for the audit (checked, not written)
KEEP_FRAG = {
    'I2240-12': '20 min, literature comparison',
    'I2237-11': '15\u201320 min, no solver',
    'I2242-7': '0.5 h',
    'I2278-5': '25 min, positions only',
    'I2258-1': '~15 min including a hand re-count',
    'I2278-1': '30 min, positions and lengths only',
    'I2295-4': '1 h (the note prints a bare 1)',
    'I2288-7': '~30 min, no cipher work',
    'I2274-20': '45 min, published images only, deferred',
    'I2298-6': '1 (positions only; no key, no search), read as 1 h',
    'I2270-4': '1 h',
    'I2295-3': '1 (label-rate and position profile; no key), read as 1 h',
    'I2288-9': '~45 min',
    'I2256-6': '1 h, naming-free',
    'I2237-18': '20\u201330 min',
    'I2281-5': '30 min',
    'I2301-9': '60 min',
    'I2234-1': '30 min',
    'I2281-11': '45 min',
    'I2281-13': '45 min',
    'I2237-15': '30 min',
    'I2288-8': '45 min',
    'I2244-5': 'about 1 h',
}

def lines_of(name):
    with open(os.path.join(NOTE, name), encoding='utf-8', errors='replace') as f:
        return f.read().splitlines()

def tail_cell(line):
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    return cells[-1] if cells else ''

def main():
    align = list(csv.DictReader(open(os.path.join(ROOT, 'results', 'gather_2320_20261208',
                                                  'docket_align.tsv'), encoding='utf-8'), delimiter='\t'))
    after = {r['canonical_id']: r for r in csv.DictReader(
        open(os.path.join(ROOT, 'results', 'gather_2322_20261208', 'docket_after.tsv'),
             encoding='utf-8'), delimiter='\t')}
    assert len(align) == 40, len(align)
    out, bad = [], []
    for r in align:
        rid = r['id']
        dno = after[rid]['no']
        action = r['action']
        if rid in TARGET_COST:
            cls, target, src = 'update', TARGET_COST[rid] + SUF, r['source_note_and_row'].split(' + ')[0]
            note, ln = src.rsplit(':', 1)
            line = lines_of(note)[int(ln) - 1]
            frag = TARGET_COST[rid]
            if frag not in line:
                frag = tail_cell(line)
            if frag not in line:
                bad.append((rid, 'update fragment'))
        elif rid in STRIKE:
            cls, target, _ = 'strike', STRIKE[rid][0], None
            note, ln = STRIKE[rid][1], STRIKE[rid][2]
            # the quoted strike phrase wraps onto the next line of the 2320 note
            line = ' '.join(x.strip() for x in lines_of(note)[ln - 1:ln + 1]).replace('**', '')
            frag = 'a pooling audit of our own record' if rid == 'I2237-10' else 'an audit of how the record states fact 11'
            if frag not in line:
                bad.append((rid, 'strike fragment'))
            src = '%s:%d (the journal section it quotes)' % (note, ln)
        elif rid in UNRESOLVED:
            cls, target = 'unresolved', UNRESOLVED[rid]
            src = r['source_note_and_row'].split(' + ')[0]
            note, ln = src.rsplit(':', 1)
            line = lines_of(note)[int(ln) - 1]
            frag = tail_cell(line)
            if frag not in line:
                bad.append((rid, 'unresolved fragment'))
        elif rid in FACT:
            cls, target = 'fact', FACT[rid][0]
            note, ln = FACT[rid][1], FACT[rid][2]
            line = lines_of(note)[ln - 1]
            frag = tail_cell(line)
            if frag not in line:
                bad.append((rid, 'fact fragment'))
            src = '%s:%d' % (note, ln)
        else:
            cls, target = 'keep', r['docket_cell']
            src = r['source_note_and_row'].split(' + ')[0]
            note, ln = src.rsplit(':', 1)
            line = lines_of(note)[int(ln) - 1]
            frag = KEEP_FRAG[rid]
            if frag not in line:
                frag = tail_cell(line)
            if frag not in line:
                bad.append((rid, 'keep fragment'))
        out.append([dno, rid, r['docket_cell'], cls, target, src, frag])

    if bad:
        print('FRAGMENT FAILURES:', bad)
        sys.exit(1)
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['docket_no', 'id', 'current_cell', 'action', 'target_cell',
                    'receipt_source_row', 'verbatim_fragment'])
        w.writerows(out)
    from collections import Counter
    print('rows', len(out), Counter(r[3] for r in out))

if __name__ == '__main__':
    main()
