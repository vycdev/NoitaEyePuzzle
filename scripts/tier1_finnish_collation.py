"""A26 Tier 1: fixed first-83 sorted authored-game keys versus source order.

Static parsing only. This reuses S04's initial extraction and fixed corpus
bigram log-lift, but does not repeat its declaration sliding-window menu.
Modern Finnish and ASCII casefold sorts are duplicate aliases on these ASCII
source keys. No Finnish-specific effect can be inferred from this packet.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import re
import struct
import time
import unicodedata

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
RESULT_DIR = 'results/tier1_finnish_collation_20261010'
SCRIPT = 'scripts/tier1_finnish_collation.py'
SEED = 2026101026
NULLS = 199
HEADER = 16
WAK_SHA = '4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
ASSETS = (
    'data/scripts/gun/gun_actions.lua',
    'data/scripts/perks/perk_list.lua',
    'data/materials.xml',
    'data/biome/_biomes_all.xml',
)
ROOT_FILES = (
    'notes/IDEAS.md', 'data/research-map.json',
    'scripts/tier1_game_codebooks.py',
    'results/tier1_game_codebooks_20261010/INPUTS.json',
    'results/tier1_game_codebooks_20261010/RESULT.json',
)
CORPORA = {
    'english': 'data/reference_texts/kalevala_english_pg5186.txt',
    'finnish': 'data/reference_texts/kalevala_finnish_pg7000.txt',
}
PURE_DEFS = (
    'sha', 'wak_index', 'lua_uncomment', 'lua_records', 'xml_tags',
    'letters', 'initial', 'corpus_weights', 'pair_counts',
)
PRIMARY_SOURCES = (
    {
        'url': 'https://kielitoimistonohjepankki.fi/ohje/aakkostus-vieraat-kirjaimet-2/',
        'publisher': 'Institute for the Languages of Finland / Kielitoimiston ohjepankki',
        'accessed': '2026-10-10',
        'used_claim': 'The 2022 standard separates V and W, with V before W. The older W=V variant is not in this menu.',
    },
    {
        'url': 'https://unicode.org/cldr/charts/41/summary/fi.html',
        'publisher': 'Unicode CLDR',
        'accessed': '2026-10-10',
        'used_claim': 'Finnish alphabetic index order A through Z, then Å, Ä, Ö; W follows V.',
    },
)
MENU = {
    'lists': ['spells', 'materials', 'biomes'],
    'ineligible_list': 'perks: 75 authored records, fewer than 83',
    'sort_layers_and_initial_layers': [['id', 'id'], ['key', 'key']],
    'collations': ['ASCII casefold', 'Finnish casefold A..Z Å Ä Ö (modern separate W)'],
    'collation_alias_rule': 'Identical complete source orders are aliases and evaluated once.',
    'selection': 'Stable sort the complete authored list, retain duplicates, then take the first 83 records.',
    'source_baseline': 'Same list/layer, first 83 declaration records, same origin and corpus.',
    'origin_indices': {'0': 'v', '1': '(v-1) modulo 83 within the selected 83 records'},
    'origin_limitation': 'Origin 1 maps symbol 0 to selected record 82. It is a cyclic 83-entry convention, not full-source modulo indexing.',
    'header': 'Remove the first 16 canonical trigram labels from each of the nine messages before scoring.',
    'framing': 'Canonical physical-trigram value order, no stream reversal or fitted windows.',
    'scorer': 'Unchanged S04 NFKD a-z initials and add-0.5 mean bigram log-lift; pooled within-message body edges.',
    'corpus_menu': ['english', 'finnish'],
    'paired_gain': 'Maximum of sorted score minus declaration score for the same list/layer/origin/corpus.',
    'null': '199 independent uniform permutations of the 83 canonical labels; one permutation shared by all nine messages and both orderings.',
    'primary': 'Whole combined sorted/declaration score maximum, plus full paired-gain maximum.',
    'signal_rule': 'Sorted absolute p <= .01 AND combined full-menu p <= .01 AND positive maximum paired gain with gain p <= .01.',
    'limits': 'No sliding windows, unique-record list variants, suffix fitting, free substitutions, legacy W=V variant, new corpora or game execution.',
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def normalized_hash(b):
    return sha(b.decode('utf8').replace('\r\n', '\n').replace('\r', '\n').encode('utf8'))


def receipt(p, b):
    return {'path': str(p), 'bytes': len(b), 'sha256': sha(b),
            'normalized_utf8_lf_sha256': normalized_hash(b)}


def write_json(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf8')


def load_s04_defs(b):
    tree = ast.parse(b.decode('utf8'))
    functions = [x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name in PURE_DEFS]
    assert {x.name for x in functions} == set(PURE_DEFS)
    namespace = dict(Counter=Counter, hashlib=hashlib, json=json, math=math,
                     Path=Path, re=re, struct=struct, unicodedata=unicodedata)
    exec(compile(ast.Module(body=functions, type_ignores=[]), 'S04 exact pure definitions', 'exec'), namespace)
    return namespace


def ascii_casefold(s):
    # Keys are ASCII; avoid OS locale dependence. Unicode uppercase Å Ä Ö is
    # handled only by the Finnish comparator, which is immaterial to this data.
    return ''.join(chr(ord(c) + 32) if 'A' <= c <= 'Z' else c for c in s)


def ascii_sort_key(s):
    return tuple(ord(c) for c in ascii_casefold(s))


def finnish_sort_key(s):
    # This is a specified simple alphabet comparator, not a full UCA/locale
    # implementation. ASCII punctuation/digit positions are retained. Å Ä Ö
    # follow z, ahead of ASCII punctuation above z; other codepoints retain
    # codepoint order. All source strings are verified ASCII before testing.
    s = unicodedata.normalize('NFC', ascii_casefold(s).translate(str.maketrans('ÅÄÖ', 'åäö')))
    extra = {'å': 4 * ord('z') + 1, 'ä': 4 * ord('z') + 2, 'ö': 4 * ord('z') + 3}
    return tuple(extra[c] if c in extra else 4 * ord(c) for c in s)


def ordered_indices(records, layer, comparator):
    # Python's stable sort preserves source ordinal when keys compare equal.
    return sorted(range(len(records)), key=lambda i: comparator(records[i][layer]))


def build_maps(lists, initial):
    maps, audit = [], {}
    for lname, records in lists.items():
        fields_ascii = {layer: all(r[layer].isascii() for r in records) for layer in ('id', 'key')}
        assert all(fields_ascii.values()), 'This packet no longer has the verified ASCII-only scope.'
        audit[lname] = {
            'count': len(records), 'all_fields_ascii': fields_ascii,
            'duplicate_ids': len(records) - len({r['id'] for r in records}),
            'eligible': len(records) >= 83,
            'layers': {},
        }
        for layer in ('id', 'key'):
            ascii_order = ordered_indices(records, layer, ascii_sort_key)
            finnish_order = ordered_indices(records, layer, finnish_sort_key)
            assert ascii_order == finnish_order
            audit[lname]['layers'][layer] = {
                'ascii_equals_finnish_full_order': True,
                'complete_order_sha256': sha(json.dumps(ascii_order, separators=(',', ':')).encode()),
                'stable_ties': all(
                    ascii_order[j] < ascii_order[j + 1]
                    for j in range(len(ascii_order) - 1)
                    if ascii_sort_key(records[ascii_order[j]][layer]) == ascii_sort_key(records[ascii_order[j + 1]][layer])
                ),
            }
            if len(records) < 83:
                continue
            sorted_indices = ascii_order[:83]
            declared_indices = list(range(83))
            base_sorted = [initial(records[i][layer]) for i in sorted_indices]
            base_declared = [initial(records[i][layer]) for i in declared_indices]
            audit[lname]['layers'][layer].update({
                'selected_sorted_source_ordinals': sorted_indices,
                'sorted_initials': ''.join(chr(x + 97) for x in base_sorted),
                'declaration_initials': ''.join(chr(x + 97) for x in base_declared),
                'selected_sorted_ascii_keys_sha256': sha(json.dumps([records[i][layer] for i in sorted_indices], separators=(',', ':')).encode()),
            })
            for origin in (0, 1):
                indices = [(v - origin) % 83 for v in range(83)]
                assert sorted(indices) == list(range(83))
                maps.append({
                    'list': lname, 'layer': layer, 'origin': origin,
                    'collation_aliases': ['ASCII casefold', 'modern Finnish casefold'],
                    'selected_indices': indices,
                    'sorted_chars': [base_sorted[i] for i in indices],
                    'declaration_chars': [base_declared[i] for i in indices],
                })
    assert len(maps) == 12
    return maps, audit


def p_summary(actual, nulls):
    ge = sum(x >= actual - 1e-12 for x in nulls)
    return {'actual': actual, 'null_ge': ge, 'p': (1 + ge) / (1 + len(nulls)),
            'null_mean': sum(nulls) / len(nulls), 'null_min': min(nulls), 'null_max': max(nulls)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, default=WORK / RESULT_DIR)
    args = parser.parse_args()
    start = time.time()
    rb = {p: (args.root / p).read_bytes() for p in ROOT_FILES}
    previous_inputs = json.loads(rb['results/tier1_game_codebooks_20261010/INPUTS.json'])
    previous_result = json.loads(rb['results/tier1_game_codebooks_20261010/RESULT.json'])
    defs = load_s04_defs(rb['scripts/tier1_game_codebooks.py'])
    packet_path = WORK / 'data/derived/messages.json'
    packet_raw = packet_path.read_bytes()
    packet = json.loads(packet_raw)
    names = list(packet['messages'])
    original = [packet['messages'][name]['values'] for name in names]
    assert len(names) == 9 and sum(map(len, original)) == 1036
    assert set(v for a in original for v in a) == set(range(83))
    messages = [a[HEADER:] for a in original]
    assert sum(map(len, messages)) == 892
    edges = defs['pair_counts'](messages)
    total = sum(n for x, y, n in edges)
    assert total == 883

    # Verify the whole pinned archive, but decode/access only the four listed
    # member payloads. Header/index metadata is read to locate those members.
    archive_path = Path(previous_inputs['archive']['path'])
    archive = archive_path.read_bytes()
    assert sha(archive) == previous_inputs['archive']['sha256'] == WAK_SHA
    assert len(archive) == previous_inputs['archive']['bytes']
    index = defs['wak_index'](archive)
    texts, asset_manifest = {}, {}
    for name in ASSETS:
        offset, size = index[name]
        data = archive[offset:offset + size]
        expected = previous_inputs['source_assets'][name]
        assert len(data) == expected['bytes'] and sha(data) == expected['sha256']
        texts[name] = data.decode('utf8').replace('\r', '')
        asset_manifest[name] = {'bytes': len(data), 'sha256': sha(data),
                                'normalized_utf8_lf_sha256': normalized_hash(data)}
    lists = {
        'spells': defs['lua_records'](texts[ASSETS[0]], 'actions', 'name'),
        'perks': defs['lua_records'](texts[ASSETS[1]], 'perk_list', 'ui_name'),
        'materials': [{'id': r['name'], 'key': r.get('ui_name', r['name'])}
                      for r in defs['xml_tags'](texts[ASSETS[2]], 'CellData(?:Child)?') if 'name' in r],
        'biomes': [{'id': r['biome_filename'], 'key': r['biome_filename']}
                   for r in defs['xml_tags'](texts[ASSETS[3]], 'Biome') if 'biome_filename' in r],
    }
    assert {k: len(v) for k, v in lists.items()} == {k: previous_result['list_counts'][k] for k in lists}
    maps, source_audit = build_maps(lists, defs['initial'])

    # Cheap definition checks, independent of language scores.
    assert sorted(['Ö', 'w', 'ä', 'Z', 'v', 'Å', 'a'], key=finnish_sort_key) == ['a', 'v', 'w', 'Z', 'Å', 'ä', 'Ö']
    ascii_test = ''.join(chr(i) for i in range(128))
    assert sorted(ascii_test, key=ascii_sort_key) == sorted(ascii_test, key=finnish_sort_key)
    assert all(x['stable_ties'] for a in source_audit.values() for x in a['layers'].values())
    models, corpora_meta, corpus_receipts = {}, {}, {}
    for lang, name in CORPORA.items():
        path = WORK / name
        b = path.read_bytes()
        models[lang], corpora_meta[lang] = defs['corpus_weights'](b.decode('utf8'))
        corpus_receipts[lang] = receipt(path, b)
        assert corpora_meta[lang] == previous_result['S04']['corpora'][lang]

    configs = [(m, lang) for m in maps for lang in models]
    assert len(configs) == 24
    rng = random.Random(SEED)
    permutations = [list(range(83))]
    for _ in range(NULLS):
        p = list(range(83)); rng.shuffle(p); permutations.append(p)
    assert all(sorted(p) == list(range(83)) for p in permutations)
    rows = []
    for number, permutation in enumerate(permutations):
        sorted_scores, declaration_scores = [], []
        for m, lang in configs:
            weights = models[lang]
            for field, into in [('sorted_chars', sorted_scores), ('declaration_chars', declaration_scores)]:
                chars = [m[field][v] for v in permutation]
                into.append(sum(n * weights[chars[x] * 26 + chars[y]] for x, y, n in edges) / total)
        gains = [s - d for s, d in zip(sorted_scores, declaration_scores)]
        rows.append({'sorted': sorted_scores, 'declaration': declaration_scores, 'gains': gains,
                     'sorted_max': max(sorted_scores), 'declaration_max': max(declaration_scores),
                     'combined_max': max(sorted_scores + declaration_scores), 'gain_max': max(gains)})
        if number and number % 50 == 0:
            print('A26 nulls', number, flush=True)
    actual, nulls = rows[0], rows[1:]
    summary = {key: p_summary(actual[key], [r[key] for r in nulls])
               for key in ('sorted_max', 'declaration_max', 'combined_max', 'gain_max')}
    is_signal = (summary['sorted_max']['p'] <= .01 and summary['combined_max']['p'] <= .01
                 and summary['gain_max']['actual'] > 0 and summary['gain_max']['p'] <= .01)

    def describe(i):
        m, lang = configs[i]
        return {k: m[k] for k in ('list', 'layer', 'origin', 'collation_aliases')} | {
            'corpus': lang, 'sorted_score': actual['sorted'][i],
            'declaration_score': actual['declaration'][i], 'paired_gain': actual['gains'][i],
            'first_two_body_initials_preview': [
                ''.join(chr(m['sorted_chars'][v] + 97) for v in a[:64]) for a in messages[:2]],
        }

    winners = {key: describe(max(range(len(configs)), key=lambda i: actual[field][i]))
               for key, field in [('sorted', 'sorted'), ('declaration', 'declaration'), ('paired_gain', 'gains')]}
    scope_lines = [line for line in rb['notes/IDEAS.md'].decode('utf8').splitlines()
                   if re.search(r'\b(?:A26|S04)\b', line)]
    result = {
        'screen': 'A26', 'tier': 1, 'date': '2026-10-10',
        'status': 'SIGNAL' if is_signal else 'NOTHING',
        'primary_result_scope': 'Fixed first-83 authored-key sorting and initials language screen only.',
        'finnish_specific': {
            'status': 'NO DISTINCT TEST', 'all_four_lists_all_id_and_key_fields_ascii': True,
            'finnish_ascii_distinct_complete_orders': 0,
            'interpretation': 'Modern Finnish sorting equals ASCII casefold on every source layer. A numerical outcome is not evidence for Finnish collation.',
        },
        'menu': MENU, 'numeric': summary, 'winners': winners,
        'mapping_candidates': len(maps), 'corpus_candidates': len(models),
        'sorted_score_columns': len(configs), 'baseline_score_columns': len(configs),
        'full_score_menu_columns': 2 * len(configs), 'paired_gain_columns': len(configs),
        'distinct_sorted_initial_vectors': len({tuple(m['sorted_chars']) for m in maps}),
        'distinct_declaration_initial_vectors': len({tuple(m['declaration_chars']) for m in maps}),
        'distinct_combined_initial_vectors': len({tuple(m[field]) for m in maps for field in ('sorted_chars', 'declaration_chars')}),
        'messages': {'names': names, 'body_lengths': list(map(len, messages)),
                     'body_symbols': sum(map(len, messages)), 'pooled_pair_occurrences': total,
                     'distinct_label_pairs': len(edges), 'all_nine_previously_exposed': True},
        'source_audit': source_audit, 'corpus_models': corpora_meta,
        'nulls': {'seed': SEED, 'replicates': NULLS,
                 'permutation_array_sha256': sha(json.dumps(permutations[1:], separators=(',', ':')).encode()),
                 'menu_maxima': [{key: r[key] for key in ('sorted_max', 'declaration_max', 'combined_max', 'gain_max')} for r in nulls]},
        'controls': {'all_83_selected_indices_covered_by_each_origin': True,
                     'no_cross_message_scoring_edges': True, 'header_trim_identical_in_nulls_and_baseline': True,
                     'same_permutation_for_all_messages_and_both_orders': True,
                     'ascii_and_finnish_agree_on_all_ascii_codepoints': True,
                     'finnish_alphabet_synthetic_check': True, 'stable_equal_key_ties': True,
                     'source_counts_and_hashes_match_exact_S04_receipt': True,
                     'corpus_weights_match_S04_normalized_models': True},
        'scope_and_limits': [
            'S04 used declaration sliding windows and full-list modulo indices, with headers included; A26 sorts full source lists, selects only 83, and trims headers in actual and baseline.',
            'Sorting clustered key initials may substantially change raw language scores; its own full-menu null is the relevant comparator.',
            'Direct origin 1 is explicitly cyclic within the selected 83 entries; no full-source tail entry or 84-entry shifted window is added.',
            'Repeated authored material/biome records are retained. Perks are unavailable for this first-83 interpretation.',
            'Only id/name-key initials are decoded. No translated names, full words, ciphers or game semantics are inferred.',
            'This is a Tier 1 lead screen, not a family exclusion, held-out validation or solution.',
        ],
        'elapsed_seconds': time.time() - start,
    }
    script_bytes = Path(__file__).read_bytes()
    inputs = {
        'screen': 'A26', 'date': '2026-10-10', 'owned_paths': [SCRIPT, RESULT_DIR + '/**'],
        'read_allowlist': {'root_files': list(ROOT_FILES),
                           'worktree_files': ['data/derived/messages.json', *CORPORA.values()],
                           'archive_path': str(archive_path), 'archive_member_payloads': list(ASSETS)},
        'source_files': [receipt(args.root / p, b) for p, b in rb.items()],
        'message_packet': receipt(packet_path, packet_raw), 'corpora': corpus_receipts,
        'archive': {'path': str(archive_path), 'sha256': sha(archive), 'bytes': len(archive),
                    'entry_count': len(index), 'scope': 'Full hash/header index; only four listed member payloads parsed.'},
        'source_assets': asset_manifest, 'reused_pure_definitions': list(PURE_DEFS),
        'primary_sort_documentation': list(PRIMARY_SOURCES),
        'duplicate_check': {'A26_and_S04_ledger_lines': scope_lines,
                            'conclusion': 'A26 was planned; S04 declaration windows do not test sorted source keys. Finnish/ASCII modern sorting has no distinct variation on this input.'},
        'menu': MENU, 'seed': SEED, 'null_replicates': NULLS,
        'script': receipt(Path(__file__).resolve(), script_bytes),
        'dependencies': ['Python standard library only'], 'generated_manifest': [],
        'regenerate': f'python {SCRIPT} --root "{args.root}"',
        'privacy': 'No private fixture, broad artifact search, run_all.py, game/Lua execution, external post or blind claim.',
    }
    write_json(args.output / 'INPUTS.json', inputs)
    write_json(args.output / 'RESULT.json', result)
    print(json.dumps({'status': result['status'], 'numeric': summary, 'winners': winners,
                      'sorted_columns': len(configs), 'full_columns': 2 * len(configs),
                      'Finnish_distinct_orders': 0, 'elapsed_seconds': result['elapsed_seconds']}, ensure_ascii=True))


if __name__ == '__main__':
    main()
