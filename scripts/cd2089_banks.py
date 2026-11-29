"""Inventory recorded opening guesses using published fork geometry only."""

import ast
from collections import Counter
from hashlib import sha256
import json
from itertools import product

from ft1578_runtime import ROOT, pin, read, verify, write

OUT = ROOT / 'results/cribdrag_2089_20261129'
WORK = OUT / 'generated'
GEOMETRY = ROOT / 'results/windowmove_2068_20261129/GEOMETRY.json'
DEPTH = 30
SPACE = 26


def digest(value):
    return sha256(json.dumps(value, separators=(',', ':'), sort_keys=True).encode()).hexdigest()


def pattern(rows, space=SPACE):
    names = {space: SPACE}
    return [[names.setdefault(a, len(names) - 1) for a in row[:DEPTH]] for row in rows]


def tree_ok(rows, geometry):
    return all(a[:d] == b[:d] and a[d] != b[d]
               for i, j, d in geometry['opening_pairs']
               for a, b in [(rows[i], rows[j])])


def replay_forms():
    """Rebuild only the frozen 1132 literal guesses, with no historical solver imports."""
    base = 'results/cribform_1132_20261106/'
    template, menu, source = base + 'TEMPLATES1132.json', base + 'MENU1132.json', 'scripts/cf1132_menu.py'
    freeze, recorded = read(ROOT / template), read(ROOT / menu)
    parsed = ast.parse((ROOT / source).read_text(), filename=source)
    names = {'norm', 'fields'}
    nodes = [n for n in parsed.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == names
    alphabet = 'abcdefghijklmnopqrstuvwxyz '
    scope = {'ABC': alphabet}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), source, 'exec'), scope)
    shape = [24, 24, 24, 5, 9, 5, 20, 20, 20]
    sources = []
    for spec in freeze['sources']:
        rows = []
        for ti, title in enumerate(spec['titles']):
            for primary, secondary, code in product(spec['primary'], spec['secondary'], range(2)):
                full = scope['fields'](spec, title, primary, secondary, freeze['codesets'][code])
                prefixes = [text[:d] for text, d in zip(full, shape, strict=True)]
                rows.append(dict(source=spec['source'], template=ti, title=title, full_headers=full,
                                 slots=dict(primary=primary, secondary=secondary, codeset=code),
                                 prefixes=prefixes, crib=[[alphabet.index(a) for a in text] for text in prefixes]))
        sources.append(rows)
    assert recorded['skeleton_rejects'] == recorded['old_tried_rejects'] == recorded['within_aliases'] == 0
    rows = [dict(indexed, i=i) for i, indexed in enumerate(row for bunch in zip(*sources, strict=True) for row in bunch)]
    data = (json.dumps(rows, sort_keys=True, indent=2) + '\n').encode()
    assert len(data) == recorded['real']['bytes'] and sha256(data).hexdigest() == recorded['real']['sha256']
    return rows, [template, menu, source]


def inventory():
    geometry = read(GEOMETRY)
    tables, patterns, seen = [], [], set()

    def add(name, sources, contract, records=(), too_short=0):
        counts = Counter(qualifying=0, too_short=too_short, tree_inconsistent=0,
                         duplicate_pattern=0, alphabet_incompatible=0)
        for entry_id, rows, space in records:
            if len(rows) != 9 or any(row is None or len(row) < DEPTH for row in rows):
                counts['too_short'] += 1
                continue
            if not tree_ok(rows, geometry):
                counts['tree_inconsistent'] += 1
                continue
            names = {a for row in rows for a in row[:DEPTH]} - {space}
            if len(names) > SPACE:
                counts['alphabet_incompatible'] += 1
                continue
            equality = pattern(rows, space)
            # The universal bank rule forbids adjacent equal *glyphs*. Repeated
            # letters, including a repeated space where legal, cannot reject a guess.
            code = digest(equality)
            if code in seen:
                counts['duplicate_pattern'] += 1
                continue
            seen.add(code)
            counts['qualifying'] += 1
            patterns.append(dict(bank=name, id=entry_id, sha256=code, pattern=equality))
        tables.append(dict(bank=name, sources=[pin(ROOT / path) for path in sources],
                           recorded=sum(counts.values()), counts=dict(counts), contract=contract))

    base = 'results/cribbatch2_1129_20261106/'
    frozen, menus = base + 'FREEZE1129.json', base + 'MENUS1129.json'
    spec = read(ROOT / frozen)
    assert sum(read(ROOT / menus)['shape']) == 151 < 9 * DEPTH
    add('1129 real and decoy', [frozen, menus], '151 cells total. Includes the 25 replay entries per arm.',
        too_short=spec['real_entries'] + spec['decoy_entries'] + 2 * spec['replay_entries_each'])

    for suffix in ('', '_SP'):
        for prefix in ('BANK', 'DECOYS'):
            path = f'results/cribbank2_1236_20261109/{prefix}1236{suffix}.json'
            entries = read(ROOT / path)['entries']
            assert all(len(r['letters']) == 9 and set(map(len, r['letters'])) == {12} for r in entries)
            add(f'1236 {prefix}{suffix}', [path], 'Nine 12-cell prefixes.',
                ((r['id'], r['letters'], 26) for r in entries))

    for name, path in (
        ('1589', 'notes/CRIBPOOL29_20261122.md'),
        ('1583', 'notes/CRIBFIRST29_20261122.md'),
        ('1613', 'notes/CRIBALLOC29_20261122.md'),
    ):
        add(name, [path], 'Supplied or recovered practice-sheet text. The report records no Eye opening-guess bank.')

    base = 'results/crib_drag_985_20261103/'
    pilot = base + 'PILOT_FREEZE985.json'
    form = 'results/form_templates_20261102/'
    build, scan, grammar = [form + f for f in ('MENU_BUILD.json', 'CORPUS_SCAN.json', 'GRAMMARS.json')]
    counts = read(ROOT / build)['alphabets']
    controls = read(ROOT / scan)['rows']
    rule = read(ROOT / grammar)
    assert all(not detail['full_tree_hit'] for doc in controls for detail in doc['rows']
               if detail['kind'] == 'natural')
    assert all(min(map(len, rule[f'secondary_{lang}'])) < DEPTH for lang in ('english', 'finnish'))
    add('985/972/944', [pilot, build, scan, grammar, 'scripts/form944_menu.py'],
        'Exact 944 bank used by 972/985. The natural scan found no nine-body records. Every persona shares a short fixed branch.',
        too_short=sum(row['entries'] for row in counts.values()))

    index = 'results/marathon68_980_20261103/MENU_INDEX980.json'
    index_data = read(ROOT / index)
    for name in ('A27_real', 'A30_real', 'A27_decoy', 'A30_decoy'):
        item = index_data[name]
        path = ROOT / verify(item)['path']
        entries = [json.loads(line) for line in path.read_text().splitlines()]
        assert len(entries) == item['entries']
        add(f'980 {name}', [index, item['path']],
            'Original recorded long prefixes, before the 1129 crop. Space is a reserved token.',
            ((entry['id'], entry['prefixes'], ' ') for entry in entries))

    forms, sources = replay_forms()
    add('1132 real', sources, 'Full recorded scaffolds. Reconstructed menu matches its historical SHA-256 and byte count.',
        ((str(r['i']), r['full_headers'], ' ') for r in forms))
    add('1132 decoy', [sources[1]], 'Only the 151-cell recorded projections are menu entries.', too_short=len(forms))

    for step, path, field, contract in (
        (1172, 'results/toffcrib_1172_20261107/MENU_LITERALS1172.json', 'menu', 'Twelve-cell group projections.'),
        (1179, 'results/formgate_1179_20261107/MENU_LITERALS1179.json', 'real', 'Twelve-cell group projections.'),
        (312, 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json', 'cribs', 'Single tablet excerpts of up to 19 cells.'),
    ):
        add(str(step), [path], contract, too_short=len(read(ROOT / path)[field]))

    path = 'results/namefirst_1192_20261108/MENU1192.json'
    prior = read(ROOT / path)
    assert prior['rung'] == 'G12'
    add('1192', [path], 'Twelve-cell guesses for a single group.', too_short=2 * prior['entries_each'])

    path = 'results/cribl1249_1479_20261119/PROTOCOL.json'
    add('1479', [path], 'Local candidates for an internal copy window, with no nine-body openings.',
        too_short=read(ROOT / path)['stage3']['row_count'])

    path = 'results/b2_eye_crib_20261102/MENU_COMPACT.json'
    b2 = read(ROOT / path)
    data = b2['alphabets']
    add('921 B2', [path], 'One six-cell phrase per entry. The shared form copies it to three bodies.',
        ((f'{a}-{i}', [r[0]], ' ') for a, rows in data.items() for i, r in enumerate(rows)))
    add('921 form witnesses', [path], 'Twelve templates with nine 25-cell prefixes per alphabet.',
        ((f'{form["id"]}-{a}', row['body_prefixes'], ' ') for form in b2['templates'] if form['kept']
         for a, row in form['witnesses'].items()))

    bank_order = {row['bank']: i for i, row in enumerate(tables)}
    patterns.sort(key=lambda row: (bank_order[row['bank']], row['sha256']))
    manifest = dict(geometry=pin(GEOMETRY), cells_per_body=DEPTH,
                    order='bank order then SHA-256 of space-anchored equality pattern',
                    row_fields=['id', 'sha256'],
                    banks=[dict(bank=table['bank'], rows=[[row['id'], row['sha256']] for row in patterns
                                if row['bank'] == table['bank']]) for table in tables if table['counts']['qualifying']],
                    eye_screened=[], eye_unscreened_count=len(patterns))
    (OUT / 'SCREENED_PATTERNS.json').write_text(json.dumps(manifest, separators=(',', ':')) + '\n')
    write(WORK / 'BANK_PATTERNS.json', patterns)
    write(OUT / 'BANKS.json', dict(banks=tables, totals=dict(Counter({k: sum(t['counts'][k] for t in tables)
          for k in tables[0]['counts']})), full_pattern_count=len(patterns)))
    return patterns


if __name__ == '__main__':
    inventory()
