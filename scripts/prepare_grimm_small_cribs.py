#!/usr/bin/env python3
"""Source-only Grimm prose supplement to unchanged219 small-plaintext cribs."""
import argparse
import collections
import gzip
import hashlib
import json
import pathlib
import sys
import unicodedata

S = 'results/small_plaintext_cribs_20261012/'
G = 'results/grimm_opening_cribs_20261011/'
EXPECTED = {
 S + 'COMPACT_PREFIXES.json': (289672, '4625a7eb31d2e3cfd492265eca6a5f81995c79846317ba60b57c703d9c86a61f'),
 S + 'ALPHABETS.json': (3855, 'a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08'),
 S + 'RESULT.json': (9460, 'e46f305da3af686d29b114ce4e8a3bf806f5d53265b94dda9d608ffe96cf24c3'),
 S + 'INPUTS.json': (3227, 'd9f19b03cace03c6cc51c842bf885e0009e12cf0b9715e110a44f22e5f22d3fb'),
 S + 'MANIFEST.json': (2103, '676592272a956dc95fd1ebc4b0dbbd770b2cf45355eef8915e97a40f5c9c328f'),
 G + 'COMPACT_PREFIXES.json': (970681, 'fea09228e4d78db81b652f5981ddb9aa3403247b786fcf17d2dfbc4d11b66820'),
 G + 'RESULT.json': (9576, '47feabbdf0f2f3d0555901a69300423fa45bed4a92ea841efea7fa5263470ee1'),
 G + 'SOURCE_ORIGINS.json': (75095, '2b66ece1fac86b239fb2c7574bd81e109fe3701b281bb558cff57415508b2606'),
 G + 'generated/PARAGRAPHS.json': (346211, 'bdaea70084842b46fe13b21ed5e8b432f024eeaaa31c453c1b7f9f53188a3c5d'),
}
CONTEXT = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md',
 'notes/LUMIKKI_ACTION_DECK_PLAN_20261012.md', 'data/research-map.json']
ORDERS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
          'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?', 'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
GROUPS = {'G24': {'capacity': 24, 'members': ['east1', 'west1', 'east2'], 'canonical_start': 1},
          'G20': {'capacity': 20, 'members': ['east4', 'west4', 'east5'], 'canonical_start': 1}}
COMBINED_ELIG = {'EN27': 126, 'FI30': 215, 'EN31': 166, 'FI34': 272}
NEW_ELIG = {'EN27': 27, 'FI30': 70, 'EN31': 36, 'FI34': 84}
SCRIPT = 'scripts/prepare_grimm_small_cribs.py'
RULES = {
 'selection': 'all50 preselected Finnish PG45046 first-prose paragraphs in original numbered order; no outcome/titleword/paragraph selection',
 'source': 'Grimm Koti-satuja Lapsille ja Nuorisolle,Hahnsson,Helsinki1876; recorded Gutenberg release2014/update2024 cache; not authenticated developer source',
 'inherited_wrapping': 'physical paragraph line endings between content lines became exactly one ASCII SPACE; no stripping/collapse/punctuation/markup/accent repair',
 'whole_field': 'validate stored NFC(raw_unwrapped)==NFC_original and NFC(NFC_original.upper())==NFC_uppercase before prefix',
 'prefix': 'whole-paragraph NFC uppercase then first min(length,24/20) codepoints at source index0; never padding or invented continuation',
 'case_origins': 'both stored original and uppercase fields remain source-case aliases of the declared uppercase plaintext hypothesis; every story/case/group origin retained',
 'identity': 'explicit collection languageFinnish/ebook45046; all50 paragraph origin IDs/ordinals/headings/NFC hashes and lengths match exact SOURCE_ORIGINS receipt',
 'boundaries': 'reuse pinned physical line/byte/boundary witnesses without reopening raw book; heading32 Ja/case and heading40 I. selection retained',
 'old219': 'existing219 rows/IDs/order/eligibility/originrefs copied unchanged; original packet bytes immutable; old relative originrefs resolve under explicit old packet reference base',
 'dedup': 'exact(group,text);93new/0old aliases; newGRM namespace; unsupported characters remain present',
 'inventories': 'exact inherited EN27/FI30/EN31/FI34 orders; ALPHABETS bytes unchanged; no P83 inventory/action/key derivation',
 'provenance': 'all new text sourced Finnish prose; developer/author use unknown; old current/unverified-October and generated-guess labels unchanged',
 'geometry': 'G24/G20 known c1 capacities including15header slots; compiler declares no cipher/action/framing reset',
 'credit': 'zero Eye/key/cipher/decryption/reading/SIGNAL or developer source-choice credit; historical P83 negatives do not transfer',
 'access': 'public schema/content inspected before controls,no blindness claim; exact allowed receipts only,no raw book/private/truth/scratch/download/old-code import',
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

def gzraw(out, name, raw):
    b = gzip.compress(raw, mtime=0); (out / name).write_bytes(b)
    return {**pin(name, b), 'uncompressed_bytes': len(raw), 'uncompressed_sha256': sha(raw)}

def nfc(text):
    return unicodedata.normalize('NFC', text)

def upper(text):
    return nfc(nfc(text).upper())

def prefix(text, group):
    need(group in GROUPS, 'unknown group')
    return upper(text)[:GROUPS[group]['capacity']]

def verify_pin(raw, expected):
    need(len(raw) == expected[0] and sha(raw) == expected[1], 'raw input pin mismatch;do not repin')

def valid_field(record):
    return (isinstance(record, dict) and set(record) == {'origin_id', 'ordinal', 'title', 'body_heading',
        'raw_unwrapped', 'NFC_original', 'NFC_uppercase'} and type(record['ordinal']) is int
        and all(isinstance(record[k], str) and record[k] for k in record if k != 'ordinal'))

def dedup(instances):
    rows, by_key = [], {}
    for item in instances:
        key = item['group'], item['text']
        if key not in by_key:
            row = {'id': 'GRM%03d' % (len(rows) + 1), 'group': key[0], **GROUPS[key[0]],
                'text': key[1], 'length': len(key[1]), 'UTF8_sha256': sha(key[1].encode('utf-8')),
                'origins': [], 'shorter_than_group_capacity': len(key[1]) < GROUPS[key[0]]['capacity'],
                'provenance_class': 'SOURCED'}
            by_key[key] = row; rows.append(row)
        by_key[key]['origins'].append(item['origin'])
    for row in rows:
        row['eligible_inventory_ids'] = [a for a, chars in ORDERS.items() if set(row['text']) <= set(chars)]
        row['unsupported_by_inventory'] = {a: sorted(set(row['text']) - set(chars))
            for a, chars in ORDERS.items() if not set(row['text']) <= set(chars)}
    return rows

def controls():
    results = []
    text = 'b' * 18 + 'a\u0308\u00df!!!'
    need(prefix(text, 'G20') == 'B' * 18 + '\u00c4S', 'whole Unicode case before20 prefix')
    need(upper(' a\u0308  \t%s.. ') == ' \u00c4  \t%S.. ', 'layout,placeholder,stops remain literal')
    results.append({'id': '0001', 'test': 'wholeNFC uppercase expansion before prefix; outer/interior layout,placeholder,stops retained', 'status': 'PASS'})
    original = {'origin_id': 'FIX001', 'ordinal': 1, 'title': 'Fixture', 'body_heading': 'Fixture.',
        'raw_unwrapped': 'First literal line.', 'NFC_original': 'First literal line.', 'NFC_uppercase': 'FIRST LITERAL LINE.'}
    need(valid_field(original), 'exact complete field schema')
    for invalid in [dict(original, ordinal='1'), {k: v for k, v in original.items() if k != 'origin_id'},
                    dict(original, NFC_original='')]:
        need(not valid_field(invalid), 'wrong type/missing/empty field must reject')
    results.append({'id': '0002', 'test': 'complete field schema,sourceID/types/empty rejection; original and uppercase witnesses explicit', 'status': 'PASS'})
    instances = []
    for case in ['NFC_original', 'NFC_uppercase']:
        for group in GROUPS:
            instances.append({'group': group, 'text': prefix(original[case], group),
                'origin': {'source_id': original['origin_id'], 'case': case, 'group': group}})
    rows = dedup(instances)
    need(len(rows) == 2 and sum(len(r['origins']) for r in rows) == 4
        and all(len(r['origins']) == 2 for r in rows), 'case/source alias and group distinction')
    results.append({'id': '0003', 'test': 'four story/case/group references retained as two exactgroup/text hypotheses; no source/case alias loss', 'status': 'PASS'})
    text = 'A-B:"\u00c4'
    row = dedup([{'group': 'G24', 'text': text, 'origin': {'id': 'punct'}}])[0]
    need(row['text'] == text and row['unsupported_by_inventory']['FI34'] == ['"', '-', ':']
        and row['unsupported_by_inventory']['EN31'] == ['"', '-', ':', '\u00c4'], 'no unsupported punctuation/accent repair')
    need(ORDERS['EN31'] == ORDERS['EN27'] + '.,!?' and ORDERS['FI34'] == ORDERS['FI30'] + '.,!?'
        and [len(s) for s in ORDERS.values()] == [27, 30, 31, 34], 'exact inherited orders')
    results.append({'id': '0004', 'test': 'literalmembership/order and unsupported quote,hyphen,colon/accents retained', 'status': 'PASS'})
    raw = b'public exact source'
    verify_pin(raw, (len(raw), sha(raw)))
    for wrong in [(len(raw) + 1, sha(raw)), (len(raw), '0' * 64)]:
        try:
            verify_pin(raw, wrong)
        except ValueError:
            pass
        else:
            raise ValueError('mismatched source pin must stop')
    try:
        prefix('ABC', 'BAD')
    except ValueError:
        pass
    else:
        raise ValueError('invalid group must stop')
    results.append({'id': '0005', 'test': 'raw size/hash mismatches stop rather than repin; invalid group stops', 'status': 'PASS'})
    return {'schema': 'grimm_small_controls_v1', 'status': 'PASS', 'count': 5, 'cases': results,
        'source_compilations': 0, 'Eye_accesses': 0, 'cipher_or_key_work': 0, 'blindness_claim': False}

def source():
    b = pathlib.Path(__file__).resolve().read_bytes()
    return b, pin(SCRIPT, b)

def control_stage(root, out):
    need(not out.exists(), 'controls require fresh --out')
    contexts = []
    for path in CONTEXT:
        b = (root / path).read_bytes(); contexts.append({'pin': pin(path, b), 'raw_UTF8_text': b.decode('utf-8')})
    need('Treat83 as deck size/card positions' in contexts[0]['raw_UTF8_text'], 'mandatory primary --root instructions')
    need('Source preparation combines unchanged219' in contexts[3]['raw_UTF8_text'], 'upfront source scope must be recorded')
    out.mkdir(parents=True); (out / 'generated').mkdir()
    raw, executed = source(); (out / 'generated/EXECUTED_SOURCE.py').write_bytes(raw)
    context_pin = gzraw(out, 'generated/CONTEXT_SNAPSHOTS.json.gz', encode(contexts, False))
    try:
        result = controls()
    except Exception as error:
        save(out, 'FAILED_PREPARATION.json', {'stage': 'controls', 'error_type': type(error).__name__,
            'error': str(error), 'source': executed, 'source_compilations': 0, 'Eye_accesses': 0})
        raise
    save(out, 'CONTROLS.json', result)
    save(out, 'CONTROL_STAGE.json', {'status': 'PASS_BEFORE_COMPILE', 'executed_source': executed,
        'primary_root': str(root), 'context_pins': [c['pin'] for c in contexts], 'raw_context': context_pin,
        'mutable_progress_contexts_are_provenance_not_scientific_guards': ['notes/IDEAS.md', CONTEXT[3]],
        'scientific_source_schema_content_previously_inspected': True, 'blindness_claim': False})
    print(json.dumps({'stage': 'controls', 'status': 'PASS', 'cases': 5, 'source': executed, 'Eye_accesses': 0}))

def load(root):
    docs, pins, raw = {}, [], {}
    for path, expected in EXPECTED.items():
        b = (root / path).read_bytes(); verify_pin(b, expected)
        docs[path] = json.loads(b); pins.append(pin(path, b)); raw[path] = b
    return docs, pins, raw

def validate_and_build(docs):
    old = docs[S + 'COMPACT_PREFIXES.json']; prior_rows = old['hypotheses']
    need(len(prior_rows) == len({(h['group'], h['text']) for h in prior_rows}) == 219, 'unchanged219 unique prior records')
    need([h['id'] for h in prior_rows] == ['SPC%03d' % i for i in range(1, 220)], 'old SPC IDs/order')
    need({a['id']: a['characters'] for a in docs[S + 'ALPHABETS.json']['inventories']} == ORDERS, 'four exact old inventory orders')
    grm = docs[G + 'COMPACT_PREFIXES.json']; origin_receipt = docs[G + 'SOURCE_ORIGINS.json']
    paragraphs = docs[G + 'generated/PARAGRAPHS.json']['full_source_paragraphs']
    need(grm['source_URLs']['language'] == 'Finnish' and grm['source_URLs']['ebook'] == 45046, 'explicit Finnish PG45046')
    need(origin_receipt['schema'] == 'grimm_exact_raw_origins_v1' and origin_receipt['source_pin'] == grm['source_pin'], 'origin receipt/source identity')
    need(docs[G + 'generated/PARAGRAPHS.json']['normalization'] == grm['assumptions']
        and origin_receipt['assumptions'] == grm['assumptions'], 'inherited whole-field normalization')
    origins = origin_receipt['origins']
    need(len(paragraphs) == len(origins) == 50 and [p['ordinal'] for p in paragraphs] == list(range(1, 51))
        and [o['ordinal'] for o in origins] == list(range(1, 51)), 'complete50 source namespace')
    by_id = {o['id']: o for o in origins}; need(len(by_id) == 50, 'unique complete source IDs')
    prior_prefix = {(h['group'], h['text']): h for h in grm['cribs']}
    need(len(prior_prefix) == 186, 'old GRM prefix schema')
    instances, complete, field_summaries = [], [], []
    for p in paragraphs:
        need(valid_field(p) and p['origin_id'] in by_id, 'complete paragraph field schema/sourceID')
        o = by_id[p['origin_id']]
        need(o['ordinal'] == p['ordinal'] and o['A14_title'] == p['title'] and o['body_heading'] == p['body_heading']
            and o['status'] == 'RESOLVED', 'exact paragraph origin alignment')
        need(nfc(p['raw_unwrapped']) == p['NFC_original'] and upper(p['NFC_original']) == p['NFC_uppercase'], 'full normalized paragraph witnesses')
        need(len(p['NFC_original']) == o['paragraph_codepoints']
            and sha(p['NFC_original'].encode('utf-8')) == o['paragraph_NFC_UTF8_SHA256'], 'complete paragraph NFC pin')
        span = o['paragraph']; first, last = span['lines_1based_inclusive']
        need(span['byte_end_exclusive'] - span['byte_start_0based'] == span['raw_bytes_including_terminal_EOL']
            and last - first == o['physical_line_breaks_replaced']
            and o['paragraph_boundaries'] == {'before_blank': True, 'after_blank': True}, 'recorded physical span/boundary witnesses')
        field_summaries.append({'origin_id': p['origin_id'], 'ordinal': p['ordinal'], 'title': p['title'],
            'body_heading': p['body_heading'], 'language': 'Finnish', 'source_ebook': 45046,
            'full_field_reference': {'file': 'generated/INPUT_PARAGRAPHS.json.gz', 'origin_id': p['origin_id']},
            'raw_origin_reference': {'file': 'generated/INPUT_SOURCE_ORIGINS.json.gz', 'id': p['origin_id']},
            'field_pins': {k: {'length': len(p[k]), 'UTF8_sha256': sha(p[k].encode('utf-8'))}
                for k in ['raw_unwrapped', 'NFC_original', 'NFC_uppercase']},
            'developer_choice_established': False})
        for field, case in [('NFC_original', 'ORIGINAL_NFC_SOURCE_FIELD'), ('NFC_uppercase', 'UPPERCASE_PLAINTEXT_HYPOTHESIS')]:
            full = p[field]; target = upper(full)
            need(target == p['NFC_uppercase'], 'both case-origin aliases target whole uppercase witness')
            for group in GROUPS:
                prior_key = group, full[:GROUPS[group]['capacity']]
                need(prior_key in prior_prefix, 'original/uppercase prior prefix witness missing')
                previous = prior_prefix[prior_key]
                ident = 'GSP%04d' % (len(complete) + 1)
                text = prefix(full, group)
                details = {'id': ident, 'source_origin_id': p['origin_id'], 'ordinal': p['ordinal'],
                    'group': group, 'source_case': case, 'source_field': field, 'language': 'Finnish',
                    'source_ebook': 45046, 'candidate_text': text, 'prefix_start_codepoint': 0,
                    'full_source_length': len(full), 'full_UTF8_sha256': sha(full.encode('utf-8')),
                    'full_field_reference': field_summaries[-1]['full_field_reference'],
                    'raw_origin_reference': field_summaries[-1]['raw_origin_reference'],
                    'prior_GRM_crib_id': previous['id'], 'prior_crib_origin_alias_ids': previous['source_instance_ids'],
                    'provenance': 'SOURCED FinnishPG45046 firstprose paragraph;wholeuppercase hypothesis;developer source/edition choice unknown',
                    'inherited_normalization': grm['assumptions'], 'source_input_pin_references': [
                        G + 'generated/PARAGRAPHS.json', G + 'SOURCE_ORIGINS.json', G + 'COMPACT_PREFIXES.json']}
                complete.append(details)
                instances.append({'group': group, 'text': text, 'origin': {'id': ident, 'pool': 'GRIMM_PROSE',
                    'source_id': p['origin_id'], 'ordinal': p['ordinal'], 'source_case': case, 'language': 'Finnish',
                    'source_ebook': 45046, 'provenance': 'SOURCED Finnish firstprose paragraph;whole-uppercase hypothesis,developer choice unknown',
                    'complete_record_reference': {'file': 'generated/GRIMM_COMPLETE_ORIGINS.json.gz', 'id': ident}}})
    additions = dedup(instances); old_keys = {(h['group'], h['text']) for h in prior_rows}
    aliases = [h for h in additions if (h['group'], h['text']) in old_keys]
    need(len(instances) == 200 and len(additions) == 93 and not aliases, 'preflight93new/0alias source guard;do not tune')
    combined = prior_rows + additions
    need(len(combined) == len({(h['group'], h['text']) for h in combined}) == 312, 'combined312 exact hypotheses')
    need(encode(combined[:219], False) == encode(prior_rows, False), 'old219 row/ID/data preservation')
    eligibility, added_eligibility = {}, {}
    for name, alphabet in ORDERS.items():
        selected = [h for h in combined if all(c in alphabet for c in h['text'])]
        fresh = [h for h in additions if all(c in alphabet for c in h['text'])]
        need(len(selected) == COMBINED_ELIG[name] and len(fresh) == NEW_ELIG[name], 'preflight eligibility mismatch;do not tune')
        for h in combined:
            need((name in h['eligible_inventory_ids']) == all(c in alphabet for c in h['text']), 'exact membership without repair')
        eligibility[name] = {'eligible': len(selected), 'unsupported': len(combined) - len(selected),
            'G24': sum(h['group'] == 'G24' for h in selected), 'G20': sum(h['group'] == 'G20' for h in selected)}
        added_eligibility[name] = {'eligible_new': len(fresh), 'unsupported_new': len(additions) - len(fresh),
            'G24': sum(h['group'] == 'G24' for h in fresh), 'G20': sum(h['group'] == 'G20' for h in fresh)}
    counts = {'old_hypotheses_preserved': 219, 'validated_complete_paragraphs': 50, 'explicit_Finnish_ebook': 45046,
        'new_case_group_origin_references': 200, 'new_distinct_group_text_hypotheses': 93,
        'new_internal_case_source_alias_instances': 107, 'exact_prior219_aliases': 0,
        'combined_hypotheses': 312, 'distinct_group_text_hypotheses': 312, 'old_origin_references_preserved': sum(len(h['origins']) for h in prior_rows),
        'combined_origin_references': sum(len(h['origins']) for h in combined),
        'groups': {g: sum(h['group'] == g for h in combined) for g in GROUPS},
        'combined_eligibility': eligibility, 'eligibility': eligibility, 'new_eligibility': added_eligibility,
        'new_short_windows': sum(h['shorter_than_group_capacity'] for h in additions),
        'nominal_hypothesis_inventory_pairs': 1248, 'eligible_pairs_source_only': sum(COMBINED_ELIG.values()),
        'source_compilations': 1, 'Eye_accesses': 0, 'cipher_trials': 0, 'key_derivations': 0,
        'reading_credit': 0, 'developer_source_choice_credit': 0, 'historical_P83_negative_transfer_credit': 0}
    return old, combined, additions, complete, field_summaries, counts

def compile_stage(root, out):
    need((out / 'CONTROL_STAGE.json').is_file() and not (out / 'MANIFEST.json').exists(), 'passed controls/onecompile required')
    control = json.loads((out / 'CONTROL_STAGE.json').read_bytes()); raw_source, executed = source()
    need(control['status'] == 'PASS_BEFORE_COMPILE' and control['executed_source'] == executed
        and (out / 'generated/EXECUTED_SOURCE.py').read_bytes() == raw_source, 'source changed after controls')
    need(control['primary_root'] == str(root), 'primary root changed')
    # Stable instruction files are guards; mutable research progress notes are only pinned provenance.
    for original in control['context_pins'][:2]:
        verify_pin((root / original['path']).read_bytes(), (original['bytes'], original['sha256']))
    docs, input_pins, raw = load(root)
    old, combined, additions, complete, fields, counts = validate_and_build(docs)
    inventory_raw = raw[S + 'ALPHABETS.json']; (out / 'ALPHABETS.json').write_bytes(inventory_raw)
    alphabet_pin = pin('ALPHABETS.json', inventory_raw)
    paragraph_pin = gzraw(out, 'generated/INPUT_PARAGRAPHS.json.gz', raw[G + 'generated/PARAGRAPHS.json'])
    origin_pin = gzraw(out, 'generated/INPUT_SOURCE_ORIGINS.json.gz', raw[G + 'SOURCE_ORIGINS.json'])
    complete_pin = gzraw(out, 'generated/GRIMM_COMPLETE_ORIGINS.json.gz', encode(complete, False))
    fields_pin = save(out, 'SOURCE_FIELDS.json', {'schema': 'grimm_small_complete_field_references_v1',
        'source_metadata': docs[G + 'COMPACT_PREFIXES.json']['source_URLs'],
        'source_raw_book_pin_reused_not_accessed': docs[G + 'COMPACT_PREFIXES.json']['source_pin'],
        'inherited_source_normalization': docs[G + 'COMPACT_PREFIXES.json']['assumptions'],
        'full_paragraph_input': paragraph_pin, 'raw_origin_input': origin_pin, 'fields': fields})
    packet_pin = save(out, 'COMPACT_PREFIXES.json', {'schema': 'small_plaintext_cribs_grimm_supplement_v1',
        'status': 'READY_SOURCE_ONLY', 'inventories': docs[S + 'ALPHABETS.json']['inventories'],
        'inventory_file': alphabet_pin, 'groups': GROUPS, 'assumptions': RULES, 'counts': counts,
        'base_packet_pin': next(p for p in input_pins if p['path'] == S + 'COMPACT_PREFIXES.json'),
        'origin_reference_bases': {'SPC': S, 'GRM': 'CURRENT_PACKAGE'},
        'old_complete_origins_reference': {'base': S, 'pin': old['complete_origins']},
        'new_complete_origins': complete_pin, 'source_fields': fields_pin,
        'scientific_source_pins': input_pins, 'source_catalog': {
            'old_catalog_unchanged': old['source_catalog'], 'new_Finnish_prose_source': docs[G + 'COMPACT_PREFIXES.json']['source_URLs'],
            'new_source_raw_book_pin_reused': docs[G + 'COMPACT_PREFIXES.json']['source_pin'],
            'heading_presentation_differences': docs[G + 'RESULT.json']['heading_presentation_differences'],
            'developer_choice_established': False}, 'hypotheses': combined}, False)
    need(packet_pin['bytes'] <= 1048576, 'compact packet over1MiB;stop,no source trimming')
    save(out, 'INPUTS.json', {'schema': 'grimm_small_inputs_v1', 'primary_root': str(root),
        'scientific_source_pins': input_pins, 'executed_source': executed,
        'context_pins_at_controls': control['context_pins'], 'raw_context': control['raw_context'],
        'full_paragraph_snapshot': paragraph_pin, 'raw_origin_snapshot': origin_pin,
        'new_complete_origins': complete_pin, 'old_complete_origin_refs_preserved_without_reopening': old['complete_origins'],
        'dependencies': {'Python': '3.9+ standard library', 'runtime': sys.version, 'seeds': 'none;deterministic source compilation'},
        'access': 'no rawbook/canonical/private/truth/scratch/sourcefetch/download/oldcode import/run',
        'progress_contexts_are_provenance_not_scientific_guards': True, 'blindness_claim': False})
    save(out, 'RESULT.json', {'schema': 'grimm_small_result_v1', 'status': 'READY_SOURCE_ONLY', 'is_SIGNAL': False,
        'counts': counts, 'rules': RULES, 'source': executed, 'source_unchanged_after_controls': source()[1] == executed,
        'controls_passed_before_compile': 5, 'complete_fields_validated_before_serialization': 50,
        'old219_ids_and_rows_byte_for_data_unchanged': True,
        'old219_hypotheses_data_sha256': sha(encode(old['hypotheses'], False)),
        'inventories_file_bytes_unchanged': True, 'machine_packet': packet_pin,
        'source_fields': fields_pin, 'new_complete_origins': complete_pin,
        'regeneration': 'python scripts/prepare_grimm_small_cribs.py --root . --out results/grimm_small_cribs_FRESH --mode all',
        'verify': 'python scripts/prepare_grimm_small_cribs.py --out results/grimm_small_cribs_20261012 --mode verify'})
    commands = ('Python3.9+ standard library,no seed. Mandatory authoritative primary --root; exact nine scientific input pins.\n'
        'Fresh source-only compilation,new --out:\n'
        'python scripts/prepare_grimm_small_cribs.py --root . --out results/grimm_small_cribs_FRESH --mode all\n'
        'Separate executed controls/compile from codebook WT used --root C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle and --out results/grimm_small_cribs_20261012.\n'
        'Verify saved package without source recompilation/input reread:\n'
        'python scripts/prepare_grimm_small_cribs.py --out results/grimm_small_cribs_20261012 --mode verify\n')
    (out / 'COMMANDS.md').write_bytes(commands.encode('utf-8'))
    names = ['CONTROLS.json', 'CONTROL_STAGE.json', 'ALPHABETS.json', 'SOURCE_FIELDS.json', 'COMPACT_PREFIXES.json',
        'INPUTS.json', 'RESULT.json', 'COMMANDS.md', 'generated/EXECUTED_SOURCE.py',
        'generated/CONTEXT_SNAPSHOTS.json.gz', 'generated/INPUT_PARAGRAPHS.json.gz',
        'generated/INPUT_SOURCE_ORIGINS.json.gz', 'generated/GRIMM_COMPLETE_ORIGINS.json.gz']
    entries = []
    for name in names:
        b = (out / name).read_bytes(); record = pin(name, b)
        if name.endswith('.gz'):
            payload = gzip.decompress(b); record.update(uncompressed_bytes=len(payload), uncompressed_sha256=sha(payload))
        entries.append(record)
    manifest_pin = save(out, 'MANIFEST.json', {'schema': 'grimm_small_raw_manifest_v1',
        'algorithm': 'SHA256 raw bytes;gzip raw and decoded bytes separately',
        'source': executed, 'files': entries, 'manifest_self_pin': 'reported externally,not recursive', 'regeneration': 'COMMANDS.md'})
    print(json.dumps({'stage': 'packet', 'counts': counts, 'source': executed,
        'packet': packet_pin, 'manifest': manifest_pin}, ensure_ascii=True))

def verify(out):
    b = (out / 'MANIFEST.json').read_bytes(); manifest = json.loads(b)
    for record in manifest['files']:
        p = out / record['path']; need(p.resolve().is_relative_to(out.resolve()), 'unsafe manifest path')
        raw = p.read_bytes(); verify_pin(raw, (record['bytes'], record['sha256']))
        if 'uncompressed_sha256' in record:
            payload = gzip.decompress(raw); verify_pin(payload, (record['uncompressed_bytes'], record['uncompressed_sha256']))
    need((out / 'generated/EXECUTED_SOURCE.py').read_bytes() == pathlib.Path(__file__).resolve().read_bytes(), 'saved source equality')
    packet = json.loads((out / 'COMPACT_PREFIXES.json').read_bytes()); result = json.loads((out / 'RESULT.json').read_bytes())
    rows = packet['hypotheses']; need(len(rows) == len({(h['group'], h['text']) for h in rows}) == 312, 'saved312 unique')
    need([h['id'] for h in rows[:219]] == ['SPC%03d' % i for i in range(1, 220)]
        and sha(encode(rows[:219], False)) == result['old219_hypotheses_data_sha256'], 'saved old219 IDs/data')
    need([h['id'] for h in rows[219:]] == ['GRM%03d' % i for i in range(1, 94)], 'saved newnamespace')
    fields = json.loads(gzip.decompress((out / 'generated/INPUT_PARAGRAPHS.json.gz').read_bytes()))['full_source_paragraphs']
    by_id = {p['origin_id']: p for p in fields}
    complete = json.loads(gzip.decompress((out / 'generated/GRIMM_COMPLETE_ORIGINS.json.gz').read_bytes()))
    origins = {o['id']: o for o in complete}; need(len(by_id) == 50 and len(origins) == 200, 'saved complete field/origin namespace')
    need(sum(len(h['origins']) for h in rows) == 760, 'saved old560 plusnew200 origins')
    for h in rows[219:]:
        for o in h['origins']:
            full = origins[o['id']]; field = by_id[full['source_origin_id']][full['source_field']]
            need(prefix(field, h['group']) == h['text'] and o['language'] == 'Finnish', 'saved wholefield prefix/origin binding')
    for name, chars in ORDERS.items():
        need(sum(all(c in chars for c in h['text']) for h in rows) == COMBINED_ELIG[name], 'saved eligibility')
    print(json.dumps({'stage': 'verify', 'status': 'PASS', 'manifest_entries': len(manifest['files']),
        'manifest': pin('MANIFEST.json', b), 'source_recompilations': 0, 'original_or_canonical_inputs_read': 0}))

def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--root'); parser.add_argument('--out', required=True)
    parser.add_argument('--mode', choices=['all', 'controls', 'compile', 'verify'], default='all')
    args = parser.parse_args(); out = pathlib.Path(args.out).resolve()
    if args.mode == 'verify':
        verify(out); return
    need(args.root is not None, 'mandatory authoritative primary --root')
    root = pathlib.Path(args.root).resolve()
    if args.mode in ['all', 'controls']:
        control_stage(root, out)
    if args.mode in ['all', 'compile']:
        try:
            compile_stage(root, out)
        except Exception as error:
            save(out, 'FAILED_PREPARATION.json', {'stage': 'compile', 'error_type': type(error).__name__,
                'error': str(error), 'source': source()[1], 'Eye_accesses': 0})
            raise
        verify(out)

if __name__ == '__main__':
    main()
