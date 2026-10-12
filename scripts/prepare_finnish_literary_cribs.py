#!/usr/bin/env python3
"""Source-only compiler: all50 A14 Finnish titles plus exact50 Finnish KOC runos."""
import argparse
import collections
import gzip
import hashlib
import json
import pathlib
import re
import unicodedata

TITLE = 'results/tier1_fairy_titles_20261010/RESULT.json'
SOC = 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
KOC = 'results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json'
KOR = 'results/kalevala_opening_cribs_20261011/RESULT.json'
KOI = 'results/kalevala_opening_cribs_20261011/SOURCE_INSTANCES.json'
CASE = 'results/sentence_case_opening_cribs_20261011/GUESSES.json'
GRM = 'results/grimm_opening_cribs_20261011/COMPACT_PREFIXES.json'
ALPHA = 'results/plaintext_alphabets_20261011/ALPHABETS.json'
BASE = 'results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json'
GEN = 'notes/CRIB_ATTACK_PLAN.md'
EXPECTED = {
 TITLE: (15891, '6068ae2b46b6aa9a406d8ea9a89927dadbe2daa14a54f511310f244cf9b9d52f'),
 SOC: (266225, 'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298'),
 KOC: (255952, '2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34'),
 KOR: (9062, '5d2e0ff524e1121882ee5833f2f75b51ff9ce9af53f9ab43d726dad9649cece6'),
 KOI: (340370, '9cb3b6c9d8b4da6489376d8b69c755cdac01c72879ffc0fd12db6fb085036942'),
 CASE: (171810, '1258e6a528797aba9629163e95d14141d1c76363d71c966170efd85151804d10'),
 GRM: (970681, 'fea09228e4d78db81b652f5981ddb9aa3403247b786fcf17d2dfbc4d11b66820'),
 ALPHA: (78202, '1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'),
 BASE: (3352, 'ba593168eba45ac01b1f237abdf127a46142bd63d3d393ffa1416f83c382f027'),
 GEN: (10325, '44640c0844836cf0d047e06628f1d9832f358aa996d19c18abcf90bb88390f3f'),
}
CONTEXT = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md',
 'data/research-map.json', 'notes/DEV_STATEMENTS.md', 'notes/UNCLEAR_TRIAGE.md',
 'notes/LORE_CLUES.md', 'notes/DECRYPTION_ASSUMPTIONS.md',
 'notes/PLAINTEXT_ALPHABETS.md', 'notes/SOURCED_OPENING_CRIBS.md']
GROUPS = {'G24': {'capacity': 24, 'members': ['east1', 'west1', 'east2']},
          'G20': {'capacity': 20, 'members': ['east4', 'west4', 'east5']}}
CASES = ['ORIGINAL_NFC_QUOTE', 'NFC_UPPERCASE_NFC_HYPOTHESIS']
FI_RAW_SHA = '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'
FI_URL = 'https://www.gutenberg.org/cache/epub/7000/pg7000.txt'
FI_CAT = 'https://www.gutenberg.org/ebooks/7000'
TITLE_RULE = ('All50 numbered contents titles. Strip enumeration, join wrapped '
 'lines with single spaces, normalize NFC and remove one presentation terminal full stop; '
 'preserve internal punctuation and complete hyphenated names.')
FETCH_REFERENCE = {'path': 'results/tier1_fairy_titles_20261010/generated/FETCH.json',
 'bytes': 6145, 'sha256': 'a57434300c65e8427608671e9f4f2d9f061b60b51adba153192deb32d1a6caab',
 'fetched_utc': '2026-10-10T12:22:34.948071+00:00',
 'status': 'previously inspected metadata reference; compiler does not reopen FETCH or raw book'}
LIMITS = {
 'selection': 'all50 A14 normalized Finnish titles and all50 explicit Finnish PG7000 runo openings; two source cases,groups24/20',
 'titles': 'A14-normalized fields, not verbatim TOC; inherited enumeration/wrap/final-stop rule is explicit and not reapplied',
 'title_original': 'NFC(complete stored title); no strip or whitespace/punctuation/placeholder repair',
 'title_uppercase': 'NFC(NFC(stored title).upper()); whole-field transform before prefix; separate hypothesis',
 'KOC': 'existing exact FI group/text/cases and every actual origin field; no English or new source spelling',
 'prefix': 'title source-start min(full length,24/20) Unicode codepoints; KOC group/text copied unchanged',
 'dedup': 'exact(group,text); retain all origins/internal aliases, prior exact aliases and strict prefix relations separately',
 'support': 'fixed30 orders/14 memberships unchanged; source eligibility only,unsupported symbols retained',
 'geometry': 'shared raw-label capacities from c1: G24 east1/west1/east2;G20 east4/west4/east5; no body reset or cipher framing selected',
 'provenance': 'No developer source/edition choice or Eye plaintext established; earlier title hashes and KOC/GRM attempts remain prior evidence',
 'access': 'authorized public schema/content inspected before controls; no blind claim,book payload,source fetch,login,download,old-code execution or canonical/private/truth/scratch access',
 'credit': 'zero Eye,cipher,key,decryption,new-alphabet,SIGNAL credit; source aliases/compilation are not cipher checks',
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def pin(path, data):
    return {'path': str(path).replace('\\', '/'), 'bytes': len(data), 'sha256': sha(data)}

def need(condition, message):
    if not condition:
        raise ValueError(message)

def encode(obj, pretty=True):
    return (json.dumps(obj, ensure_ascii=False, indent=2 if pretty else None,
        separators=None if pretty else (',', ':')) + '\n').encode('utf-8')

def save(out, name, obj, pretty=True):
    b = encode(obj, pretty); (out / name).write_bytes(b); return pin(name, b)

def save_gzip(out, name, obj):
    b = gzip.compress(encode(obj, False), mtime=0)
    (out / name).write_bytes(b); return pin(name, b)

def cases(text):
    original = unicodedata.normalize('NFC', text)
    return {CASES[0]: original, CASES[1]: unicodedata.normalize('NFC', original.upper())}

def prefix(text, group):
    need(group in GROUPS, 'unknown group')
    return text[:GROUPS[group]['capacity']]

def explicit_fi(row):
    src = row.get('edition_source', {})
    return (row.get('edition') == 'finnish_pg7000' and src.get('language') == 'Finnish'
        and src.get('url') == FI_URL and src.get('catalogue') == FI_CAT
        and src.get('sha256') == FI_RAW_SHA and src.get('size_bytes') == 658382)

def dedup(instances):
    rows, seen = [], {}
    for item in instances:
        key = item['group'], item['text']
        if key not in seen:
            row = {'id': 'FLC%03d' % (len(rows) + 1), 'group': key[0],
                'capacity': GROUPS[key[0]]['capacity'], 'members': GROUPS[key[0]]['members'],
                'text': key[1], 'length': len(key[1]), 'UTF8_sha256': sha(key[1].encode('utf-8')), 'origins': []}
            seen[key] = row; rows.append(row)
        seen[key]['origins'].append(item['origin'])
    return rows

def classify(rows, old):
    for row in rows:
        row['prior_exact_group_text_aliases'] = old.get((row['group'], row['text']), [])
        row['new_exact_group_text'] = not bool(row['prior_exact_group_text_aliases'])
    return rows

def controls():
    reports = []
    text = 'a\u0308  x\t%1..'; result = cases(text)
    need(result == {CASES[0]: '\u00e4  x\t%1..', CASES[1]: '\u00c4  X\t%1..'}, 'NFC/layout control')
    need(prefix(result[CASES[0]], 'G24') == '\u00e4  x\t%1..', 'short-source control')
    reports.append({'id': '0001', 'test': 'NFC/separate uppercase preserve layout,tab,placeholder,two terminal stops',
        'input': text, 'expected_and_observed': result, 'status': 'PASS'})
    text = 'A' * 19 + '\u00df' + 'b' * 6; result = cases(text)
    need(prefix(result[CASES[0]], 'G20') == 'A' * 19 + '\u00df', 'original20 boundary')
    need(prefix(result[CASES[1]], 'G20') == 'A' * 19 + 'S', 'whole-uppercase before prefix')
    need(len(prefix(result[CASES[1]], 'G24')) == 24, 'long24 boundary')
    reports.append({'id': '0002', 'test': 'uppercase expansion before exact20/24 codepoint prefix; no short-source padding',
        'input': text, 'expected_and_observed_G20': {c: prefix(t, 'G20') for c, t in result.items()}, 'status': 'PASS'})
    fi = {'edition': 'finnish_pg7000', 'edition_source': {'language': 'Finnish',
        'url': FI_URL, 'catalogue': FI_CAT, 'sha256': FI_RAW_SHA, 'size_bytes': 658382}}
    wrong_language = json.loads(json.dumps(fi)); wrong_language['edition_source']['language'] = 'English'
    wrong_url = json.loads(json.dumps(fi)); wrong_url['edition_source']['url'] = 'https://www.gutenberg.org/cache/epub/5186/pg5186.txt'
    need(explicit_fi(fi) and not explicit_fi(wrong_language) and not explicit_fi(wrong_url)
        and not explicit_fi({'edition': 'finnish_pg7000'}), 'explicit origin identity control')
    reports.append({'id': '0003', 'test': 'explicit FI/PG7000 edition,language,URLs,raw pin,size; reject wrong/missing identity',
        'accepted': 1, 'rejected': 3, 'status': 'PASS'})
    fixture = [{'group': g, 'text': t, 'origin': {'id': 'fixture%02d' % i}}
        for i, (g, t) in enumerate([('G24', 'a'), ('G24', 'a'), ('G20', 'a'), ('G24', 'a\U0001f642')], 1)]
    rows = classify(dedup(fixture), {('G24', 'a'): [{'packet': 'fixture', 'id': 'prior'}]})
    need(len(rows) == 3 and len(rows[0]['origins']) == 2 and sum(r['new_exact_group_text'] for r in rows) == 2, 'group/dedup/alias control')
    need(rows[2]['text'] == 'a\U0001f642' and sorted(set(rows[2]['text']) - set('abc')) == ['\U0001f642'], 'unsupported preservation')
    try:
        prefix('x', 'BAD')
    except ValueError:
        pass
    else:
        raise ValueError('invalid group must stop')
    reports.append({'id': '0004', 'test': 'exactgroup/text dedup,all origins,group distinction,old aliases,unsupported preservation,invalid group stops',
        'instances': 4, 'unique': 3, 'internal_aliases': 1, 'old_exact': 1, 'new_exact': 2, 'status': 'PASS'})
    return {'schema': 'finnish_literary_controls_v1', 'status': 'PASS', 'count': 4, 'cases': reports,
        'source_compilations': 0, 'Eye_accesses': 0, 'blindness_claim': False}

def current_source():
    b = pathlib.Path(__file__).resolve().read_bytes()
    return b, pin('scripts/prepare_finnish_literary_cribs.py', b)

def control_stage(root, out):
    need(not out.exists(), 'controls require fresh --out')
    out.mkdir(parents=True); (out / 'generated').mkdir()
    source, source_pin = current_source(); (out / 'generated/EXECUTED_SOURCE.py').write_bytes(source)
    context = [pin(path, (root / path).read_bytes()) for path in CONTEXT]
    try:
        result = controls()
    except Exception as error:
        save(out, 'FAILED_PREPARATION.json', {'stage': 'controls', 'error': str(error),
            'source': source_pin, 'source_compilations': 0})
        raise
    save(out, 'CONTROLS.json', result)
    save(out, 'CONTROL_STAGE.json', {'status': 'PASS_BEFORE_FINAL_COMPILATION', 'executed_source': source_pin,
        'context_pins_at_controls': context, 'public_source_schema_content_previously_inspected': True,
        'blindness_claim': False, 'scientific_inputs_read_in_control_stage': 0})
    print(json.dumps({'stage': 'controls', 'status': 'PASS', 'cases': 4, 'source': source_pin}))

def load_inputs(root):
    docs, pins = {}, []
    for path, (size, digest) in EXPECTED.items():
        b = (root / path).read_bytes()
        need(len(b) == size and sha(b) == digest, 'raw input pin mismatch: ' + path)
        pins.append(pin(path, b))
        docs[path] = b.decode('utf-8-sig') if path == GEN else json.loads(b.decode('utf-8-sig'))
    return docs, pins

def prior_hypotheses(docs):
    rows = []
    for r in docs[SOC]['cribs']:
        for group in GROUPS:
            rows.append({'packet': 'SOC', 'id': r['id'] + '-' + group, 'group': group, 'text': r['text']})
    for path, packet, field in [(KOC, 'KOC', 'cribs'), (CASE, 'CASE', 'hypotheses'), (GRM, 'GRM', 'cribs')]:
        for r in docs[path][field]:
            rows.append({'packet': packet, 'id': r['id'], 'group': r['group'], 'text': r['text']})
    literals = ['TERVETULOA MATKAAJA', 'HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4',
        'NOIDAN SALAINEN VIESTI', 'KOLMISILM\u00c4N SALAISUUS', 'WELCOME TO THE WORLD',
        'GREETINGS, TRAVELLER', 'A MESSAGE FOR YOU', 'THE SONG OF KALEVALA']
    lengths = [19, 20, 22, 21, 20, 20, 17, 20]
    matches = re.findall(r'^\| (G0[1-8]) \| [^|]+ \| ([^|]+) \| ([0-9]+) \| GENERATED GUESS \|$', docs[GEN], re.M)
    need(len(matches) == 8, 'GEN table count')
    for i, (ident, cell, declared) in enumerate(matches):
        text = cell.strip(' ')
        need(ident == 'G%02d' % (i + 1) and text == literals[i] and len(text) == int(declared) == lengths[i], 'GEN literal/length')
        for group in GROUPS:
            rows.append({'packet': 'GEN', 'id': ident + '-' + group, 'group': group, 'text': text})
    need(len(rows) == 598, 'prior nominal598 count')
    old = collections.defaultdict(list)
    for row in rows:
        old[(row['group'], row['text'])].append({'packet': row['packet'], 'id': row['id']})
    return rows, dict(old)

def selected_titles(docs):
    p = docs[TITLE]['source_preflight']
    need(p['status'] == 'PASS' and p['primary_source']['language'] == 'Finnish'
        and p['primary_source']['ebook'] == 45046, 'A14 source language/schema')
    need(p['naming_rule']['full_titles'] == TITLE_RULE, 'inherited title rule')
    records = p['complete_title_list']
    need(len(records) == 50 and [r['ordinal'] for r in records] == list(range(1, 51)), 'A14 all50 ordinals')
    fields, instances = [], []
    for record in records:
        need(set(record) == {'ordinal', 'title'} and isinstance(record['title'], str) and record['title'], 'A14 record schema')
        variants = cases(record['title'])
        need(variants[CASES[0]] == record['title'], 'stored title unexpectedly non-NFC')
        fields.append({'ordinal': record['ordinal'], 'input_record': record,
            'case_variants': {c: {'text': t, 'length': len(t), 'UTF8_sha256': sha(t.encode('utf-8'))} for c, t in variants.items()}})
        for case, full in variants.items():
            for group in GROUPS:
                instances.append({'group': group, 'text': prefix(full, group), 'origin': {
                    'language': 'Finnish', 'source_kind': 'A14_NORMALIZED_GRIMM_CONTENTS_TITLE',
                    'source_id': 'A14-T%03d' % record['ordinal'], 'case': case,
                    'source_packet': TITLE, 'source_field': 'source_preflight.complete_title_list',
                    'title_ordinal': record['ordinal'], 'title_fields_file': 'SOURCE_TITLES.json',
                    'full_case_field': case, 'full_length': len(full),
                    'full_UTF8_sha256': sha(full.encode('utf-8')), 'prefix_start_codepoint': 0,
                    'prefix_shortened': len(full) > GROUPS[group]['capacity'],
                    'inherited_presentation_normalization': True, 'author_selected_source_established': False}})
    catalog = {'kind': 'A14_NORMALIZED_GRIMM_CONTENTS_TITLES', 'primary_source': p['primary_source'],
        'book_raw_sha256_reused_not_rehashed': p['source_sha256'], 'inherited_title_normalization': TITLE_RULE,
        'prior_metadata_receipt': FETCH_REFERENCE, 'prior_scope': p['scope_limit'], 'developer_choice_established': False}
    return fields, instances, catalog

def selected_koc(docs):
    origins = docs[KOI]
    need(origins['schema'] == 'kalevala_opening_crib_origins_v1', 'KOC origin schema')
    records = origins['source_instances']
    need(len(records) == 200 and len({r['id'] for r in records}) == 200, 'KOC origin IDs/count')
    fi = [r for r in records if explicit_fi(r)]
    need(len(fi) == 100, 'require exact100 explicit Finnish source cases')
    need(collections.Counter((r['runo'], r['case']) for r in fi)
        == collections.Counter((n, c) for n in range(1, 51) for c in CASES), 'all50 runos/two cases')
    by_id = {r['id']: r for r in docs[KOC]['cribs']}
    need(len(by_id) == 288, 'KOC compact unique IDs')
    reverse = collections.defaultdict(list)
    for r in by_id.values():
        for ident in r['source_instance_ids']:
            reverse[ident].append((r['group'], r['id']))
    instances = []
    for row in fi:
        need(unicodedata.normalize('NFC', row['raw_verse_line'].strip(' \t')) == row['literal'], 'KOC literal normalization')
        need(row['full_spelling'] == cases(row['literal'])[row['case']], 'KOC stored case')
        need(len(row['full_spelling']) == row['full_length_codepoints'] and sha(row['full_spelling'].encode('utf-8')) == row['full_UTF8_sha256'], 'KOC full spelling pin')
        need(len(row['prefixes']) == 2 and {p['group'] for p in row['prefixes']} == set(GROUPS), 'KOC prefix groups')
        need(sorted(reverse[row['id']]) == sorted((p['group'], p['crib_id']) for p in row['prefixes']), 'KOC exact reverse origin mapping')
        for descriptor in row['prefixes']:
            record = by_id[descriptor['crib_id']]
            group, text = descriptor['group'], record['text']
            need(record['group'] == group and record['capacity'] == GROUPS[group]['capacity'], 'KOC group/capacity')
            need(text == prefix(row['full_spelling'], group) and len(text) == record['length_codepoints'] == descriptor['length_codepoints']
                and sha(text.encode('utf-8')) == record['UTF8_sha256'], 'KOC unchanged group/text pin')
            instances.append({'group': group, 'text': text, 'origin': {
                'language': 'Finnish', 'source_kind': 'KALEVALA_RUNO_OPENING_PG7000',
                'source_id': row['id'], 'case': row['case'], 'source_packet': KOI,
                'existing_crib_id': record['id'], 'runo': row['runo'],
                'origin_record_reference': {'file': 'generated/SELECTED_KOC_ORIGINS.json.gz',
                    'source_id': row['id'], 'source_input_pin_reference': KOI},
                'author_selected_source_established': False}})
    books = [b for b in origins['book_sources'] if b['language'] == 'Finnish' and b['url'] == FI_URL and b['sha256'] == FI_RAW_SHA]
    need(len(books) == 1 and all(r['edition_source'] == books[0] for r in fi), 'explicit KOC book identity')
    source_pin = [p for p in docs[KOR]['compact_pins'] if p['path'] == 'SOURCE_INSTANCES.json']
    need(len(source_pin) == 1 and source_pin[0]['sha256'] == EXPECTED[KOI][1], 'KOC recorded origin pin')
    return fi, instances, {'kind': 'KALEVALA_FINNISH_PG7000_RUNO_OPENINGS', 'book_source': books[0],
        'normalization_unchanged': docs[KOC]['assumptions'], 'prior_origin_validation': docs[KOR]['origin_checks'],
        'developer_choice_established': False}

def fixed_alphabets(docs):
    rows = docs[ALPHA]['alphabets'] + docs[BASE]['alphabets']
    need([r['id'] for r in rows] == ['P83-%03d' % n for n in range(1, 31)], 'fixed30 IDs')
    for r in rows:
        t = r['characters']
        need(len(t) == len(set(t)) == 83 and sha(t.encode('utf-8')) == r['UTF8_sha256'], 'fixed alphabet pin')
    groups = collections.OrderedDict()
    for r in rows:
        groups.setdefault(''.join(sorted(r['characters'])), []).append(r['id'])
    need(len(groups) == 14, 'fixed14 memberships')
    return rows, [{'id': 'FM%02d' % (i + 1), 'characters_codepoint_order': t, 'ordered_ids': ids}
        for i, (t, ids) in enumerate(groups.items())]

def compile_stage(root, out):
    need((out / 'CONTROL_STAGE.json').is_file() and not (out / 'MANIFEST.json').exists(), 'requires controls/no previous compilation')
    control = json.loads((out / 'CONTROL_STAGE.json').read_bytes())
    source, source_pin = current_source()
    need(control['status'] == 'PASS_BEFORE_FINAL_COMPILATION' and control['executed_source'] == source_pin
        and (out / 'generated/EXECUTED_SOURCE.py').read_bytes() == source, 'source changed after controls')
    docs, input_pins = load_inputs(root)
    titles, title_instances, title_catalog = selected_titles(docs)
    fi, fi_instances, fi_catalog = selected_koc(docs)
    instances = title_instances + fi_instances
    need(len(title_instances) == len(fi_instances) == 200 and len(instances) == 400, '400source/group origins')
    for i, item in enumerate(instances, 1):
        item['origin']['instance_id'] = 'FLI%04d' % i
    old_rows, old = prior_hypotheses(docs)
    rows = classify(dedup(instances), old)
    alphabets, memberships = fixed_alphabets(docs)
    coverage = collections.Counter()
    for row in rows:
        row['eligible_alphabet_ids'] = []; row['unsupported_by_membership'] = {}
        for m in memberships:
            absent = sorted(set(row['text']) - set(m['characters_codepoint_order']))
            if absent:
                row['unsupported_by_membership'][m['id']] = absent
            else:
                row['eligible_alphabet_ids'].extend(m['ordered_ids']); coverage.update(m['ordered_ids'])
        row['eligible_alphabet_ids'].sort()
    relations = []
    for row in rows:
        for (group, text), aliases in old.items():
            if group != row['group'] or text == row['text']:
                continue
            relation = ('NEW_STRICT_EXTENSION' if row['text'].startswith(text) else
                'NEW_STRICT_RESTRICTION' if text.startswith(row['text']) else None)
            if relation:
                relations.append({'hypothesis_id': row['id'], 'prior_aliases': aliases,
                    'relation': relation, 'prior_text_length': len(text)})
    counts = {
        'A14_titles': len(titles), 'Finnish_runos': 50, 'KOC_Finnish_case_records': len(fi),
        'title_case_records': 100, 'source_group_origin_instances': len(instances),
        'title_group_origin_instances': 200, 'KOC_FI_group_origin_instances': 200,
        'distinct_group_text_hypotheses': len(rows), 'internal_alias_instances': len(instances) - len(rows),
        'prior_nominal_hypotheses': len(old_rows), 'prior_distinct_group_text_hypotheses': len(old),
        'prior_exact_alias_hypotheses': sum(not r['new_exact_group_text'] for r in rows),
        'new_exact_group_text_hypotheses': sum(r['new_exact_group_text'] for r in rows),
        'prior_exact_alias_origin_instances': sum(len(r['origins']) for r in rows if not r['new_exact_group_text']),
        'new_exact_origin_instances': sum(len(r['origins']) for r in rows if r['new_exact_group_text']),
        'strict_prefix_relation_rows': len(relations),
        'strict_extension_hypotheses': len({r['hypothesis_id'] for r in relations if r['relation'] == 'NEW_STRICT_EXTENSION'}),
        'strict_restriction_hypotheses': len({r['hypothesis_id'] for r in relations if r['relation'] == 'NEW_STRICT_RESTRICTION'}),
        'ordered_alphabets': 30, 'membership_sets': 14,
        'eligible_hypothesis_alphabet_pairs_source_only': sum(len(r['eligible_alphabet_ids']) for r in rows),
        'new_eligible_hypothesis_alphabet_pairs_source_only': sum(len(r['eligible_alphabet_ids']) for r in rows if r['new_exact_group_text']),
        'Eye_accesses': 0, 'cipher_trials': 0, 'key_derivations': 0, 'decoded_outputs': 0,
        'new_alphabet_credit': 0, 'new_cipher_check_credit': 0, 'reading_credit': 0}
    counts['groups'] = {g: {'distinct': sum(r['group'] == g for r in rows),
        'new_exact': sum(r['group'] == g and r['new_exact_group_text'] for r in rows),
        'prior_exact_aliases': sum(r['group'] == g and not r['new_exact_group_text'] for r in rows)} for g in GROUPS}
    counts['source_kinds'] = {k: {'origin_instances': sum(i['origin']['source_kind'] == k for i in instances),
        'hypotheses_with_origin': sum(any(o['source_kind'] == k for o in r['origins']) for r in rows),
        'new_hypotheses_with_origin': sum(r['new_exact_group_text'] and any(o['source_kind'] == k for o in r['origins']) for r in rows)}
        for k in ['A14_NORMALIZED_GRIMM_CONTENTS_TITLE', 'KALEVALA_RUNO_OPENING_PG7000']}
    need(sum(len(r['origins']) for r in rows) == 400 and all(0 < r['length'] <= r['capacity'] for r in rows), 'packet coverage/capacity')
    need(all(o['language'] == 'Finnish' for r in rows for o in r['origins']), 'packet language')
    save(out, 'SOURCE_TITLES.json', {'schema': 'A14_normalized_title_case_fields_v1', 'source': title_catalog,
        'input_pin': next(p for p in input_pins if p['path'] == TITLE), 'titles': titles})
    selected_pin = save_gzip(out, 'generated/SELECTED_KOC_ORIGINS.json.gz', fi)
    old_pin = save_gzip(out, 'generated/PRIOR_HYPOTHESES.json.gz', old_rows)
    relation_pin = save_gzip(out, 'generated/PREFIX_RELATIONS.json.gz', relations)
    packet_pin = save(out, 'COMPACT_PREFIXES.json', {'schema': 'finnish_literary_cribs_v1', 'status': 'READY_SOURCE_ONLY',
        'assumptions': LIMITS, 'groups': GROUPS, 'source_catalog': [title_catalog, fi_catalog],
        'input_pin_references': input_pins, 'counts': counts, 'fixed_memberships': memberships, 'hypotheses': rows}, False)
    need(packet_pin['bytes'] <= 1048576, 'packet over1MiB; stop,no source trimming')
    save(out, 'PRIOR_COMPARISON.json', {'schema': 'finnish_literary_prior_aliases_v1',
        'rule': 'exact(group,text) against all598 unchanged SOC/GEN/KOC/CASE/GRM records',
        'counts': {k: v for k, v in counts.items() if 'alias' in k or 'prior' in k or 'new_exact' in k or 'strict_' in k},
        'prior_hypotheses': old_pin, 'strict_prefix_relations': relation_pin,
        'exact_aliases': [{'id': r['id'], 'aliases': r['prior_exact_group_text_aliases']} for r in rows if not r['new_exact_group_text']],
        'novelty_limit': 'new_exact is source identity only; source/old/internal aliases and prefix relations give zero cipher/reading credit'})
    save(out, 'INPUTS.json', {'schema': 'finnish_literary_inputs_v1', 'scientific_inputs': input_pins,
        'context_pins_at_controls': control['context_pins_at_controls'], 'executed_source': source_pin,
        'prior_metadata_reference': FETCH_REFERENCE, 'selected_KOC_origins': selected_pin,
        'dependency': 'Python3 standard library only', 'canonical_or_private_inputs': 0,
        'snapshots': 'selected public origin records/prior group-text comparison/executed source only; old corpora not copied',
        'fresh_dependencies': 'ten immutable tracked input paths/pins above; no raw book or FETCH cache required'})
    save(out, 'VERIFICATION.json', {'schema': 'finnish_literary_compilation_checks_v1', 'status': 'PASS',
        'controls_before_compilation': True, 'source_unchanged': True, 'A14_all50_ordinals': True,
        'FI_all50_runos_two_cases': True, 'all_actual_KOC_origin_fields_preserved': True,
        'KOC_group_text_and_case_byte_exact': True, 'all400_origins_retained': True,
        'fixed30_input_rawpins_validated': True, 'prior598_literals_retained_no_trim': True,
        'unsupported_never_repaired': True, 'source_compilations': 1, 'Eye_accesses': 0, 'blindness_claim': False})
    save(out, 'RESULT.json', {'schema': 'finnish_literary_result_v1', 'status': 'READY_SOURCE_ONLY', 'is_SIGNAL': False,
        'counts': counts, 'limits': LIMITS, 'executed_source': source_pin, 'machine_packet': packet_pin,
        'selected_origins': selected_pin, 'source_eligibility_by_order': [
            {'alphabet_id': a['id'], 'eligible_hypotheses': coverage[a['id']],
             'new_eligible_hypotheses': sum(a['id'] in r['eligible_alphabet_ids'] and r['new_exact_group_text'] for r in rows)}
            for a in alphabets],
        'regeneration': 'python scripts/prepare_finnish_literary_cribs.py --input-root . --out results/finnish_literary_cribs_FRESH --mode all',
        'verify': 'python scripts/prepare_finnish_literary_cribs.py --out results/finnish_literary_cribs_20261012 --mode verify'})
    commands = ('Source-only; Python3 standard library,ten exact tracked scientific inputs; no book/FETCH/network/Eye access.\n'
        'Fresh command (use new --out):\n'
        'python scripts/prepare_finnish_literary_cribs.py --input-root . --out results/finnish_literary_cribs_FRESH --mode all\n\n'
        'Executed separate stages, from codebooks worktree:\n'
        'python scripts/prepare_finnish_literary_cribs.py --input-root C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle --out results/finnish_literary_cribs_20261012 --mode controls\n'
        'python scripts/prepare_finnish_literary_cribs.py --input-root C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle --out results/finnish_literary_cribs_20261012 --mode compile\n\n'
        'Verify package bytes/accounting only,no source rerun/input reread:\n'
        'python scripts/prepare_finnish_literary_cribs.py --out results/finnish_literary_cribs_20261012 --mode verify\n')
    (out / 'COMMANDS.md').write_bytes(commands.encode('utf-8'))
    names = ['CONTROLS.json', 'CONTROL_STAGE.json', 'SOURCE_TITLES.json', 'COMPACT_PREFIXES.json',
        'PRIOR_COMPARISON.json', 'INPUTS.json', 'VERIFICATION.json', 'RESULT.json', 'COMMANDS.md',
        'generated/EXECUTED_SOURCE.py', 'generated/SELECTED_KOC_ORIGINS.json.gz',
        'generated/PRIOR_HYPOTHESES.json.gz', 'generated/PREFIX_RELATIONS.json.gz']
    files = [pin(n, (out / n).read_bytes()) for n in names]
    manifest_pin = save(out, 'MANIFEST.json', {'schema': 'finnish_literary_raw_manifest_v1',
        'algorithm': 'SHA256 raw bytes', 'files': files, 'executed_source': source_pin,
        'manifest_self_pin': 'reported externally; manifest does not hash itself', 'fresh_command': 'COMMANDS.md'})
    print(json.dumps({'stage': 'packet', 'counts': counts, 'source': source_pin,
        'packet': packet_pin, 'manifest': manifest_pin}, ensure_ascii=True))

def verify(out):
    raw = (out / 'MANIFEST.json').read_bytes(); manifest = json.loads(raw)
    for item in manifest['files']:
        p = out / item['path']
        need(p.resolve().is_relative_to(out.resolve()), 'unsafe manifest path')
        b = p.read_bytes()
        need(len(b) == item['bytes'] and sha(b) == item['sha256'], 'manifest mismatch: ' + item['path'])
    packet = json.loads((out / 'COMPACT_PREFIXES.json').read_bytes())
    rows, counts = packet['hypotheses'], packet['counts']
    selected_origins = json.loads(gzip.decompress((out / 'generated/SELECTED_KOC_ORIGINS.json.gz').read_bytes()))
    origin_by_id = {r['id']: r for r in selected_origins}
    title_fields = json.loads((out / 'SOURCE_TITLES.json').read_bytes())['titles']
    title_by_ordinal = {r['ordinal']: r for r in title_fields}
    need(len(origin_by_id) == 100 and len(title_by_ordinal) == 50, 'saved complete sources')
    need(len(rows) == counts['distinct_group_text_hypotheses'] and len({(r['group'], r['text']) for r in rows}) == len(rows), 'saved dedup')
    need(sum(len(r['origins']) for r in rows) == 400 and len({o['instance_id'] for r in rows for o in r['origins']}) == 400, 'saved400origin IDs')
    need(sum(r['new_exact_group_text'] for r in rows) == counts['new_exact_group_text_hypotheses'], 'saved aliases')
    for row in rows:
        need(len(row['text']) == row['length'] <= row['capacity'] and sha(row['text'].encode('utf-8')) == row['UTF8_sha256'], 'saved text pin')
        for o in row['origins']:
            need(o['language'] == 'Finnish', 'saved language')
            if o['source_kind'] == 'KALEVALA_RUNO_OPENING_PG7000':
                original = origin_by_id[o['origin_record_reference']['source_id']]
                need(explicit_fi(original) and original['runo'] == o['runo'] and original['case'] == o['case'], 'saved explicit FI origin')
                full = original['full_spelling']
            else:
                full = title_by_ordinal[o['title_ordinal']]['case_variants'][o['full_case_field']]['text']
            need(prefix(full, row['group']) == row['text'], 'saved source prefix')
    print(json.dumps({'stage': 'verify', 'status': 'PASS', 'verified_files': len(manifest['files']),
        'manifest': pin('MANIFEST.json', raw), 'source_recompilations': 0, 'canonical_or_original_input_accesses': 0}))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-root', default='.')
    parser.add_argument('--out', required=True)
    parser.add_argument('--mode', choices=['all', 'controls', 'compile', 'verify'], default='all')
    args = parser.parse_args()
    root, out = pathlib.Path(args.input_root).resolve(), pathlib.Path(args.out).resolve()
    if args.mode == 'verify':
        verify(out); return
    if args.mode in ['all', 'controls']:
        control_stage(root, out)
    if args.mode in ['all', 'compile']:
        try:
            compile_stage(root, out)
        except Exception as error:
            save(out, 'FAILED_PREPARATION.json', {'stage': 'compile', 'error_type': type(error).__name__,
                'error': str(error), 'executed_source': current_source()[1], 'Eye_accesses': 0})
            raise
        verify(out)

if __name__ == '__main__':
    main()
