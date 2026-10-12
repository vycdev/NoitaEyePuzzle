#!/usr/bin/env python3
"""Compile the preselected small-plaintext source pool; no Eye/cipher/key access."""
import argparse
import collections
import gzip
import hashlib
import json
import pathlib
import re
import sys
import unicodedata

FL = 'results/finnish_literary_cribs_20261012/COMPACT_PREFIXES.json'
TT = 'results/finnish_literary_cribs_20261012/SOURCE_TITLES.json'
FR = 'results/finnish_literary_cribs_20261012/RESULT.json'
FI = 'results/finnish_literary_cribs_20261012/INPUTS.json'
FM = 'results/finnish_literary_cribs_20261012/MANIFEST.json'
SO = 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
CA = 'results/sentence_case_opening_cribs_20261011/GUESSES.json'
GE = 'notes/CRIB_ATTACK_PLAN.md'
EXPECTED = {
 FL: (427705, '883091598f006a8076da8c0d80a4df45f18e2481bc7cbd9f8ac01cc8e0df8719'),
 TT: (30984, '79c008e4818627677e8d579f7faba517dd972ae7cf0a2833ad47c7295c9b8c40'),
 FR: (7647, '3e46e6890e6751a0a8318a74089066ca287e1e317a58117cddf4bb572b46c6df'),
 FI: (4636, 'e40053a798d776a0c2c1bcab89b0879455a2ab142098c2cda1899d1e60ca6d88'),
 FM: (2433, 'e0ffde22be79a641dc224283684c9a9ee3e66559c0768a0272b448c6852ad9d0'),
 SO: (266225, 'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298'),
 CA: (171810, '1258e6a528797aba9629163e95d14141d1c76363d71c966170efd85151804d10'),
 GE: (10325, '44640c0844836cf0d047e06628f1d9832f358aa996d19c18abcf90bb88390f3f'),
}
CONTEXT = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json']
GROUPS = {'G24': {'capacity': 24, 'members': ['east1', 'west1', 'east2'], 'canonical_start': 1},
          'G20': {'capacity': 20, 'members': ['east4', 'west4', 'east5'], 'canonical_start': 1}}
UP = 'NFC_UPPERCASE_NFC_HYPOTHESIS'
ORDERS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
          'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?', 'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
TARGET_ELIGIBILITY = {'EN27': 99, 'FI30': 145, 'EN31': 130, 'FI34': 188}
RULES = {
 'selection': 'preselected219 exact(group,text):100 A14 titles,65 Finnish KOC,38 short SOC,16 generated GEN',
 'inventories': 'EN27 A..Z SPACE; FI30 A..Z U+00C5,U+00C4,U+00D6,SPACE; EN31/FI34 append literal.,!?',
 'case': 'NFC, whole-source uppercase, NFC before title/GEN min24/20 prefix; separate plaintext hypothesis, not recovered case',
 'title_presentation': 'A14-normalized title records: enumeration removed, wrapped lines joined with SPACE,NFC,one presentation terminal full stop removed historically; not verbatim TOC; convention not reapplied',
 'KOC': 'reuse existing exact whole-line-uppercase group text; explicit Finnish/PG7000 origins and all prior source-case aliases retained; no full book/generated origin file read',
 'SOC': 'only existing13/17/19-character source windows, uppercase without expansion; no invented20/24-character continuation',
 'GEN': 'eight guessed greeting/lore full fields plus lower/sentence-case origin aliases; G03/G04 full lengths22/21 retained before declared prefix',
 'shorts': 'TONTTU6/LUMIKKI7 retained for bothgroups without padding; identified action/key sufficiency belongs to downstream model',
 'repair': 'no punctuation deletion,accent folding,space cleanup,placeholder interpretation,source substitution,padding or output-selected membership',
 'dedup': 'exact(group,text) after declared case/prefix; every source/case alias retained; equal texts across groups remain distinct hypotheses',
 'geometry': 'c1..24/c1..20 include15 header events; c0 differs; compiler chooses no marker/deck/action/update/reset rule',
 'provenance': 'no source/edition authenticated as developer choice or Eye plaintext; SOC wording current/unverified-October; GEN generated guesses',
 'credit': 'source-only eligibility; zero Eye,cipher,key,decoder,reading,new-P83-alphabet or SIGNAL credit',
 'scope': 'deadline2026-10-14 18:45:18UTC; old83-plaintext catalog historical; no canonical/private/truth/scratch/web/download/imported-old-code access',
}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def pin(path, b):
    return {'path': str(path).replace('\\', '/'), 'bytes': len(b), 'sha256': sha(b)}

def encode(obj, pretty=True):
    return (json.dumps(obj, ensure_ascii=False, indent=2 if pretty else None,
        separators=None if pretty else (',', ':')) + '\n').encode('utf-8')

def save(out, name, obj, pretty=True):
    b = encode(obj, pretty); (out / name).write_bytes(b); return pin(name, b)

def compressed(out, name, obj):
    b = gzip.compress(encode(obj, False), mtime=0); (out / name).write_bytes(b); return pin(name, b)

def upper(text):
    return unicodedata.normalize('NFC', unicodedata.normalize('NFC', text).upper())

def window(full, group):
    need(group in GROUPS, 'unknown group')
    return upper(full)[:GROUPS[group]['capacity']]

def valid_title(record):
    return (isinstance(record, dict) and set(record) == {'ordinal', 'title'}
        and type(record['ordinal']) is int and isinstance(record['title'], str) and bool(record['title']))

def inventories():
    need(ORDERS['EN31'] == ORDERS['EN27'] + '.,!?' and ORDERS['FI34'] == ORDERS['FI30'] + '.,!?', 'extension order')
    need(ORDERS['FI30'] == ORDERS['EN27'][:-1] + '\u00c5\u00c4\u00d6 ', 'Finnish letter order')
    rows = []
    for name, text in ORDERS.items():
        need(len(text) == len(set(text)) == int(name[2:]), 'inventory literal size')
        rows.append({'id': name, 'characters': text, 'size': len(text),
            'codepoints': ['U+%04X' % ord(c) for c in text], 'UTF8_sha256': sha(text.encode('utf-8')),
            'provenance': 'explicit human steering and root plan2026-10-12; natural A..Z/Finnish suffix,SPACE,punctuation append order'})
    return rows

def dedup(instances):
    rows, seen = [], {}
    for item in instances:
        key = item['group'], item['text']
        if key not in seen:
            row = {'id': 'SPC%03d' % (len(rows) + 1), 'group': key[0], **GROUPS[key[0]],
                'text': key[1], 'length': len(key[1]), 'UTF8_sha256': sha(key[1].encode('utf-8')), 'origins': []}
            seen[key] = row; rows.append(row)
        seen[key]['origins'].append(item['origin'])
    return rows

def support(text):
    return {name: sorted(set(text) - set(chars)) for name, chars in ORDERS.items()}

def controls():
    result = []
    need(upper('a\u0308  x\t%1..') == '\u00c4  X\t%1..', 'Unicode/layout/placeholder preservation')
    need(window('A' * 19 + '\u00dfx', 'G20') == 'A' * 19 + 'S', 'whole-case expansion before prefix')
    result.append({'id': '0001', 'test': 'NFC,whole-field uppercase beforeprefix; Unicode expansion,layout/placeholder/stops preserved', 'status': 'PASS'})
    items = [{'group': g, 'text': upper(t), 'origin': {'source': i}}
        for i, (g, t) in enumerate([('G24', 'Abc'), ('G24', 'ABC'), ('G20', 'Abc')])]
    rows = dedup(items)
    need(len(rows) == 2 and len(rows[0]['origins']) == 2 and len(rows[1]['origins']) == 1, 'case/group/source aliases')
    result.append({'id': '0002', 'test': 'duplicatesource/casefold exactgroup,text; all three origins retained,groups distinct', 'status': 'PASS'})
    text = "A-B, C'?"
    unsupported = support(text)
    need(unsupported['EN27'] == ["'", ',', '-', '?'] and unsupported['FI34'] == ["'", '-'] and text == "A-B, C'?", 'unsupported punctuation must remain')
    need(window('TONTTU', 'G24') == 'TONTTU' and window('LUMIKKI', 'G20') == 'LUMIKKI', 'shorts no padding')
    inventories()
    result.append({'id': '0003', 'test': 'fourliteral inventory orders/sizes; unsupported hyphen/apostrophe retained;6/7shorts unpadded', 'status': 'PASS'})
    need(valid_title({'ordinal': 1, 'title': 'Lumikki'}) and not valid_title({'ordinal': 1})
        and not valid_title({'ordinal': '1', 'title': 'Lumikki'}) and not valid_title({'ordinal': 1, 'title': ''}), 'exact title source schema')
    try:
        window('ABC', 'BAD')
    except ValueError:
        pass
    else:
        raise ValueError('invalid group must stop')
    result.append({'id': '0004', 'test': 'exact source field schema and types; missing/empty/wrongtype/unknown group reject', 'status': 'PASS'})
    guessed = ['Hyv\u00e4\u00e4 p\u00e4iv\u00e4\u00e4, etsij\u00e4', 'Hyv\u00e4\u00e4 P\u00e4iv\u00e4\u00e4, Etsij\u00e4']
    need([upper(t) for t in guessed] == ['HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4'] * 2, 'GEN parent casefold')
    rows = dedup([{'group': 'G24', 'text': window(t, 'G24'), 'origin': {'source': i}} for i, t in enumerate(guessed)])
    need(len(rows) == 1 and len(rows[0]['origins']) == 2, 'GEN case origins retained')
    need(len('NOIDAN SALAINEN VIESTI') == 22 and len('KOLMISILM\u00c4N SALAISUUS') == 21
        and len(window('NOIDAN SALAINEN VIESTI', 'G20')) == 20, 'fullGEN lengths/prefix distinct')
    result.append({'id': '0005', 'test': 'GEN lower/sentence aliases collapse without losingorigin; full22/21fields retained before group prefix', 'status': 'PASS'})
    return {'status': 'PASS', 'cases': result, 'count': 5, 'source_compilations': 0, 'Eye_accesses': 0, 'blindness_claim': False}

def source_pin():
    b = pathlib.Path(__file__).resolve().read_bytes()
    return b, pin('scripts/prepare_small_plaintext_cribs.py', b)

def control_stage(root, out):
    need(not out.exists(), 'controls require fresh --out')
    context = []
    for path in CONTEXT:
        b = (root / path).read_bytes(); context.append({'pin': pin(path, b), 'raw_UTF8_text': b.decode('utf-8')})
    need('Treat83 as deck size/card positions' in context[0]['raw_UTF8_text'], '--root must supply authoritative new AGENTS')
    need('Effective2026-10-12 18:45:18 UTC' in context[1]['raw_UTF8_text'], '--root must supply authoritative new SOLVE_GOAL')
    out.mkdir(parents=True); (out / 'generated').mkdir()
    raw, executed = source_pin(); (out / 'generated/EXECUTED_SOURCE.py').write_bytes(raw)
    context_pin = compressed(out, 'generated/CONTEXT_SNAPSHOTS.json.gz', context)
    try:
        result = controls()
    except Exception as error:
        save(out, 'FAILED_PREPARATION.json', {'stage': 'controls', 'error': str(error), 'source': executed, 'source_compilations': 0})
        raise
    save(out, 'CONTROLS.json', result)
    save(out, 'CONTROL_STAGE.json', {'status': 'PASS_BEFORE_COMPILATION', 'executed_source': executed,
        'primary_root': str(root), 'context_pins': [c['pin'] for c in context], 'raw_context': context_pin,
        'public_source_schema_content_previously_inspected': True, 'scientific_inputs_read_in_controls': 0, 'blindness_claim': False})
    print(json.dumps({'stage': 'controls', 'status': 'PASS', 'cases': 5, 'source': executed}))

def load(root):
    docs, pins = {}, []
    for path, (size, digest) in EXPECTED.items():
        b = (root / path).read_bytes()
        need(len(b) == size and sha(b) == digest, 'raw source pin mismatch: ' + path)
        docs[path] = b.decode('utf-8-sig') if path == GE else json.loads(b.decode('utf-8-sig'))
        pins.append(pin(path, b))
    return docs, pins

def gen_fields(plan):
    found = re.findall(r'^\| (G0[1-8]) \| ([^|]+) \| ([^|]+) \| ([0-9]+) \| GENERATED GUESS \|$', plan, re.M)
    need(len(found) == 8, 'GEN exact eight table fields')
    fields = []
    for i, (ident, kind, text, declared) in enumerate(found, 1):
        text = text.strip(' '); kind = kind.strip(' ')
        need(ident == 'G%02d' % i and len(text) == int(declared) and upper(text) == text, 'GEN literal/length/case')
        fields.append({'id': ident, 'type': kind, 'language': kind[:2], 'text': text,
            'length': len(text), 'provenance': 'GENERATED GUESS,not sourced Noita quote',
            'source_field': 'unchanged GEN table in ' + GE})
    need(fields[2]['length'] == 22 and fields[3]['length'] == 21, 'GEN3/4 complete lengths')
    return fields

def compile_pool(docs):
    p = docs[FL]; fields = docs[TT]['titles']
    need(p['schema'] == 'finnish_literary_cribs_v1' and len(p['hypotheses']) == 330 and len(fields) == 50, 'literary source schema/count')
    need([t['ordinal'] for t in fields] == list(range(1, 51)) and all(valid_title(t['input_record']) for t in fields), 'title all50 exact records')
    titles = {t['ordinal']: t for t in fields}
    for t in fields:
        need(upper(t['input_record']['title']) == t['case_variants'][UP]['text'], 'whole-title uppercase witness')
    gen = gen_fields(docs[GE]); gen_by_id = {g['id']: g for g in gen}
    upper_runo = {}
    for h in p['hypotheses']:
        for o in h['origins']:
            if o['source_kind'] == 'KALEVALA_RUNO_OPENING_PG7000' and o['case'] == UP:
                need(o['language'] == 'Finnish' and upper(h['text']) == h['text'], 'explicit FI uppercase KOC')
                key = o['runo'], h['group']
                need(key not in upper_runo, 'duplicate KOC runo/group uppercase origin')
                upper_runo[key] = h['text']
    need(set(upper_runo) == {(n, g) for n in range(1, 51) for g in GROUPS}, 'all50 FI runos/twogroups')
    instances, complete = [], []
    def add(group, text, pool, original, source_id, case, language, provenance, source_path):
        need(0 < len(text) <= GROUPS[group]['capacity'] and upper(text) == text, 'candidate capacity/case')
        ident = 'SPO%04d' % (len(complete) + 1)
        full = {'id': ident, 'pool': pool, 'source_id': source_id, 'source_case': case, 'language': language,
            'provenance': provenance, 'source_input_pin_reference': source_path,
            'target_case': 'NFC_WHOLE_SOURCE_UPPERCASE_NFC', 'group': group,
            'original_record': original, 'candidate_text': text}
        complete.append(full)
        instances.append({'group': group, 'text': text, 'origin': {
            'id': ident, 'pool': pool, 'source_id': source_id, 'source_case': case, 'language': language,
            'provenance': provenance, 'complete_record_reference': {'file': 'generated/COMPLETE_ORIGINS.json.gz', 'id': ident}}})
    for h in p['hypotheses']:
        group = h['group']
        for o in h['origins']:
            if o['source_kind'] == 'A14_NORMALIZED_GRIMM_CONTENTS_TITLE':
                t = titles[o['title_ordinal']]
                full = t['input_record']['title']
                add(group, window(full, group), 'A14_TITLE', o, o['source_id'], o['case'], 'Finnish',
                    'SOURCED A14-normalized1876FinnishGrimm title; cached Gutenberg update2024; developer choice unknown', FL)
            else:
                need(o['source_kind'] == 'KALEVALA_RUNO_OPENING_PG7000' and o['language'] == 'Finnish', 'only explicit Finnish KOC')
                text = upper_runo[(o['runo'], group)]
                need(upper(h['text']) == text and len(h['text']) == len(text), 'unchanged existing whole-case KOC witness')
                add(group, text, 'KOC_FI', o, o['source_id'], o['case'], 'Finnish',
                    'SOURCED FinnishPG7000 first-runo-line prefix; source-case alias retained; developer edition/source unknown', FL)
    soc = docs[SO]
    need(len(soc['cribs']) == 38 and soc['counts']['source_instances'] == 56, 'SOC source schema')
    soc_ids = set()
    for h in soc['cribs']:
        text = upper(h['text'])
        need(len(text) == len(h['text']) == h['length_codepoints'] and len(text) <= 19, 'SOC unchanged short source window')
        for sid in h['source_instance_ids']:
            need(sid not in soc_ids, 'SOC source instance must occur exactly once')
            soc_ids.add(sid)
            for group in GROUPS:
                add(group, text, 'SOC_SHORT19', {'crib_id': h['id'], 'stored_prefix_text': h['text'],
                    'source_instance_id': sid, 'prior_source_instances_file': soc['source_instances_file']},
                    sid, 'AS_STORED_PRIOR_NFC_PREFIX; exactcase text retained,unseen instance-case field not inferred', 'English',
                    'SOURCED currentEnglish tablet title/description window; OctoberXML-reference provenance,wording unverified-October', SO)
    need(len(soc_ids) == 56, 'all56 SOC origin references')
    guesses = docs[CA]['guesses']
    need(len(guesses) == 16 and len({g['id'] for g in guesses}) == 16, 'CASE exact16 original fields')
    for guess in guesses:
        need(upper(guess['text']) == gen_by_id[guess['parent']]['text'], 'CASE fold equals unchanged GEN parent')
        for group in GROUPS:
            add(group, window(guess['text'], group), 'GEN_GUESS', guess, guess['id'], guess['case'],
                gen_by_id[guess['parent']]['language'], 'GENERATED GUESS; not sourced Noita quote; prior case-origin retained', CA)
    for field in gen:
        for group in GROUPS:
            add(group, window(field['text'], group), 'GEN_GUESS', field, field['id'], 'ORIGINAL_UPPERCASE_GEN_LITERAL',
                field['language'], 'GENERATED GUESS; unchanged complete22/21 and other literals retained before prefix', GE)
    rows = dedup(instances)
    need(len(rows) == 219 and len(complete) == 560, 'preselected219/all560 origin references')
    counts = {'source_group_origin_references': len(instances), 'distinct_group_text_hypotheses': len(rows),
        'internal_case_source_alias_instances': len(instances) - len(rows),
        'source_pool_hypotheses': {}, 'eligibility': {}, 'groups': {}}
    for pool, target in [('A14_TITLE', 100), ('KOC_FI', 65), ('SOC_SHORT19', 38), ('GEN_GUESS', 16)]:
        selected = [h for h in rows if any(o['pool'] == pool for o in h['origins'])]
        need(len(selected) == target, 'pool selection count: ' + pool)
        counts['source_pool_hypotheses'][pool] = len(selected)
    for h in rows:
        unsupported = support(h['text'])
        h['eligible_inventory_ids'] = [a for a, chars in unsupported.items() if not chars]
        h['unsupported_by_inventory'] = {a: chars for a, chars in unsupported.items() if chars}
        h['shorter_than_group_capacity'] = h['length'] < h['capacity']
        h['provenance_class'] = 'GENERATED_GUESS' if any(o['pool'] == 'GEN_GUESS' for o in h['origins']) else 'SOURCED'
    for name in ORDERS:
        selected = [h for h in rows if name in h['eligible_inventory_ids']]
        need(len(selected) == TARGET_ELIGIBILITY[name], 'declared source eligibility mismatch: ' + name)
        counts['eligibility'][name] = {'eligible': len(selected), 'unsupported': len(rows) - len(selected),
            'groups': {g: sum(h['group'] == g for h in selected) for g in GROUPS},
            'by_pool': {pool: sum(any(o['pool'] == pool for o in h['origins']) for h in selected) for pool in counts['source_pool_hypotheses']}}
    for group in GROUPS:
        selected = [h for h in rows if h['group'] == group]
        counts['groups'][group] = {'hypotheses': len(selected), 'length_counts': dict(sorted(collections.Counter(h['length'] for h in selected).items()))}
    counts.update({'sourced_hypotheses': 203, 'generated_hypotheses': 16, 'Eye_accesses': 0,
        'cipher_trials': 0, 'key_derivations': 0, 'decoded_outputs': 0, 'reading_credit': 0,
        'new_P83_inventory_credit': 0, 'new_source_author_use_credit': 0})
    source_fields = {'titles': fields, 'GEN_full_literals': gen, 'CASE_full_guess_records': guesses,
        'SOC_stored_windows': [{'id': h['id'], 'text': h['text'], 'length': h['length_codepoints'],
            'source_instance_ids': h['source_instance_ids']} for h in soc['cribs']],
        'KOC_full_source_records': 'not reopened/copied; exact origin refs and old source-input pins retained',
        'short_titles': [{'ordinal': t['ordinal'], 'uppercase': upper(t['input_record']['title']),
            'length': len(upper(t['input_record']['title']))} for t in fields if len(upper(t['input_record']['title'])) <= 7]}
    catalog = {'literary_source_catalog': p['source_catalog'], 'title_source': docs[TT]['source'],
        'SOC_source_assumptions': soc['assumptions'], 'SOC_source_cache_pin': soc['source_cache_pin'],
        'SOC_source_instances_reference': soc['source_instances_file'],
        'GEN': 'generated guesses,not primary source statements; exact source fields retained'}
    return rows, complete, source_fields, catalog, counts

def compile_stage(root, out):
    need((out / 'CONTROL_STAGE.json').is_file() and not (out / 'MANIFEST.json').exists(), 'passed controls/no earlier compile required')
    control = json.loads((out / 'CONTROL_STAGE.json').read_bytes()); raw, executed = source_pin()
    need(control['status'] == 'PASS_BEFORE_COMPILATION' and control['executed_source'] == executed
        and (out / 'generated/EXECUTED_SOURCE.py').read_bytes() == raw, 'source changed after controls')
    need(control['primary_root'] == str(root), 'primary root changed after controls')
    docs, pins = load(root)
    rows, complete, fields, catalog, counts = compile_pool(docs)
    inventory_pin = save(out, 'ALPHABETS.json', {'schema': 'small_plaintext_inventories_v1',
        'status': 'EXPLICIT_SMALL_PLAINTEXT_ORDERS', 'inventories': inventories(),
        'deck_size': 83, 'deck_size_is_not_plaintext_inventory_size': True,
        'no_historical_P83_inventory_used': True})
    complete_pin = compressed(out, 'generated/COMPLETE_ORIGINS.json.gz', complete)
    fields_pin = save(out, 'SOURCE_FIELDS.json', {'schema': 'small_plaintext_source_fields_v1', 'rules': RULES, 'fields': fields})
    packet_pin = save(out, 'COMPACT_PREFIXES.json', {'schema': 'small_plaintext_cribs_v1', 'status': 'READY_SOURCE_ONLY',
        'inventories': inventories(), 'inventory_file': inventory_pin, 'groups': GROUPS, 'assumptions': RULES,
        'source_catalog': catalog, 'source_input_pins': pins, 'counts': counts,
        'complete_origins': complete_pin, 'source_fields': fields_pin, 'hypotheses': rows}, False)
    save(out, 'INPUTS.json', {'schema': 'small_plaintext_inputs_v1', 'primary_root': str(root),
        'scientific_source_pins': pins, 'context_pins_at_controls': control['context_pins'],
        'raw_context': control['raw_context'], 'executed_source': executed, 'complete_origins': complete_pin,
        'dependency': 'Python3.9+ standard library', 'runtime': sys.version, 'seeds': 'none; deterministic source compilation',
        'input_access': 'exact allowed tracked source receipts only; no canonical,raw book,generated old origins,old-code import/run',
        'blindness_claim': False, 'source_compilations': 1})
    save(out, 'RESULT.json', {'schema': 'small_plaintext_result_v1', 'status': 'READY_SOURCE_ONLY', 'is_SIGNAL': False,
        'counts': counts, 'inventories': inventories(), 'inventory_file': inventory_pin, 'rules': RULES, 'executed_source': executed,
        'controls_passed_before_compile': 5, 'source_unchanged_after_controls': True,
        'machine_packet': packet_pin, 'source_fields': fields_pin, 'complete_origin_references': complete_pin,
        'regeneration': 'python scripts/prepare_small_plaintext_cribs.py --root . --out results/small_plaintext_cribs_FRESH --mode all',
        'verify': 'python scripts/prepare_small_plaintext_cribs.py --out results/small_plaintext_cribs_20261012 --mode verify'})
    command = ('Python3.9+ standard library; no seed/network/book/canonical input. Read authoritative primary --root.\n'
        'Fresh deterministic source compilation to new output:\n'
        'python scripts/prepare_small_plaintext_cribs.py --root . --out results/small_plaintext_cribs_FRESH --mode all\n\n'
        'Executed separate controls/compile from attached codebooks worktree:\n'
        'python scripts/prepare_small_plaintext_cribs.py --root C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle --out results/small_plaintext_cribs_20261012 --mode controls\n'
        'python scripts/prepare_small_plaintext_cribs.py --root C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle --out results/small_plaintext_cribs_20261012 --mode compile\n\n'
        'Verify saved bytes/data without recompiling/rereading original inputs:\n'
        'python scripts/prepare_small_plaintext_cribs.py --out results/small_plaintext_cribs_20261012 --mode verify\n')
    (out / 'COMMANDS.md').write_bytes(command.encode('utf-8'))
    names = ['CONTROLS.json', 'CONTROL_STAGE.json', 'ALPHABETS.json', 'SOURCE_FIELDS.json', 'COMPACT_PREFIXES.json',
        'INPUTS.json', 'RESULT.json', 'COMMANDS.md', 'generated/EXECUTED_SOURCE.py',
        'generated/CONTEXT_SNAPSHOTS.json.gz', 'generated/COMPLETE_ORIGINS.json.gz']
    manifest_pin = save(out, 'MANIFEST.json', {'schema': 'small_plaintext_raw_manifest_v1', 'algorithm': 'SHA256 raw bytes',
        'executed_source': executed, 'files': [pin(n, (out / n).read_bytes()) for n in names],
        'manifest_self_pin': 'reported externally; manifest does not hash itself', 'fresh_commands': 'COMMANDS.md'})
    print(json.dumps({'stage': 'packet', 'counts': counts, 'script': executed, 'packet': packet_pin, 'manifest': manifest_pin}))

def verify(out):
    b = (out / 'MANIFEST.json').read_bytes(); manifest = json.loads(b)
    for record in manifest['files']:
        p = out / record['path']; need(p.resolve().is_relative_to(out.resolve()), 'unsafe manifest path')
        data = p.read_bytes(); need(len(data) == record['bytes'] and sha(data) == record['sha256'], 'manifest mismatch: ' + record['path'])
    packet = json.loads((out / 'COMPACT_PREFIXES.json').read_bytes())
    complete = json.loads(gzip.decompress((out / 'generated/COMPLETE_ORIGINS.json.gz').read_bytes()))
    by_id = {o['id']: o for o in complete}; rows = packet['hypotheses']
    need(len(rows) == len({(h['group'], h['text']) for h in rows}) == 219 and len(by_id) == 560, 'saved source counts')
    need(sum(len(h['origins']) for h in rows) == 560, 'saved all560 origin references')
    need(packet['inventories'] == inventories(), 'saved exact inventory orders')
    for h in rows:
        need(upper(h['text']) == h['text'] and len(h['text']) == h['length'] <= h['capacity']
            and sha(h['text'].encode('utf-8')) == h['UTF8_sha256'], 'saved exact text')
        need(h['eligible_inventory_ids'] == [a for a, chars in support(h['text']).items() if not chars], 'saved support')
        for o in h['origins']:
            full = by_id[o['id']]
            need(full['group'] == h['group'] and full['candidate_text'] == h['text']
                and o['source_id'] == full['source_id'] and o['source_case'] == full['source_case'], 'saved origin binding')
    for name, count in TARGET_ELIGIBILITY.items():
        need(sum(name in h['eligible_inventory_ids'] for h in rows) == count, 'saved eligibility count')
    print(json.dumps({'stage': 'verify', 'status': 'PASS', 'manifest_entries': len(manifest['files']),
        'manifest': pin('MANIFEST.json', b), 'source_recompilations': 0, 'original_or_canonical_input_accesses': 0}))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root')
    parser.add_argument('--out', required=True)
    parser.add_argument('--mode', choices=['all', 'controls', 'compile', 'verify'], default='all')
    args = parser.parse_args(); out = pathlib.Path(args.out).resolve()
    if args.mode == 'verify':
        verify(out); return
    need(args.root is not None, 'mandatory --root supplies primary authoritative instructions')
    root = pathlib.Path(args.root).resolve()
    if args.mode in ['all', 'controls']:
        control_stage(root, out)
    if args.mode in ['all', 'compile']:
        try:
            compile_stage(root, out)
        except Exception as error:
            save(out, 'FAILED_PREPARATION.json', {'stage': 'compile', 'error_type': type(error).__name__,
                'error': str(error), 'source': source_pin()[1], 'Eye_accesses': 0})
            raise
        verify(out)

if __name__ == '__main__':
    main()
