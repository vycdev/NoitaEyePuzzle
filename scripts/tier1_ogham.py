"""A43 Tier1: source-fixed Ogham groups selected by directional run lengths.

This finite Eye carrier is experimental, not ancient Irish orthography. Only
guarded framing/scoring definitions run; no game code or fitted transliteration.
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
import time
import unicodedata

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
SCRIPT = 'scripts/tier1_ogham.py'
OUTPUT = 'results/tier1_ogham_20261010'
EXPOSED_TEMPLATE_PATH = Path(r'C:\Users\Vycto\.codex\worktrees\tier1-geometry-oct10\NoitaEyePuzzle\scripts\tier1_binary_runs.py')
SEED = 2026101043
NULLS = 199
ROOT_FILES = ('notes/IDEAS.md', 'data/research-map.json',
              'scripts/tier1_music.py', 'scripts/tier1_themes.py')
CORPORA = {'english': 'data/reference_texts/kalevala_english_pg5186.txt',
           'finnish': 'data/reference_texts/kalevala_finnish_pg7000.txt'}
GROUPS = (('B', 'L', 'F', 'S', 'N'), ('H', 'D', 'T', 'C', 'Q'),
          ('M', 'G', 'NG', 'Z', 'R'), ('A', 'O', 'U', 'E', 'I'))
UNICODE_NAMES = ('BEITH', 'LUIS', 'FEARN', 'SAIL', 'NION',
                 'UATH', 'DAIR', 'TINNE', 'COLL', 'CEIRT',
                 'MUIN', 'GORT', 'NGEADAL', 'STRAIF', 'RUIS',
                 'AILM', 'ONN', 'UR', 'EADHADH', 'IODHADH')
FRAMINGS = ('physical_rows', 'canonical_digits')
DIRECTIONS = ('forward', 'reverse')
CENTRES = ('boundary', 'word_space')
D4 = tuple((rotation, sign) for rotation in range(4) for sign in (1, -1))
PRIMARY_SOURCES = [
    {'institution': 'Unicode Consortium', 'title': 'Unicode18.0 Ogham chart',
     'url': 'https://www.unicode.org/Public/18.0.0/charts/PDF/U1680.pdf',
     'page': 2, 'accessed_UTC_date': '2026-10-10',
     'verified': 'Extracted official chart names U+1681..U+1694 supply the20 traditional letters in four consecutive five-letter groups. U+1695..U+169A forfeda excluded.',
     'content_hash': None},
    {'institution': 'National Museum of Ireland', 'title': 'Ogham Code',
     'url': 'https://www.museum.ie/getmedia/20be02ca-d1b9-4bf1-9d77-fe203c05eada/Ogham-Code_EDIT-(003).pdf',
     'page': 3, 'accessed_UTC_date': '2026-10-10',
     'verified': 'Official educational table shows the requested basic groups, with V rather than F for Fearn. Its printed groups read R Z NG G M / Q C T D H / N S V L B / I E U O A; reversing each group gives the fixed count1..5 order.',
     'content_hash': None},
    {'institution': 'University College Cork / Irish Tree Explorers Network',
     'title': 'The Tree Ogham Alphabet',
     'url': 'https://www.ucc.ie/en/media/research/iten/TheTreeOghamAlphabetInitialsRevisedJune2024.pdf',
     'page': 1, 'accessed_UTC_date': '2026-10-10',
     'verified': 'The official academic table explicitly lists F/V for Fearn, H for Huath, Ng for nGetal, Z or SS for Straif, and C/K for Coll. This supports the declared F,H,NG,Z,C transcription while documenting alternatives.',
     'content_hash': None},
]
MENU = {
    'groups_count1_to5': GROUPS,
    'unicode_names_U1681_to1694': UNICODE_NAMES,
    'transcription': 'Literal fixed F,H,C,NG,Z. NG expands to two scored characters N,G; no V,K,SS variant is tested. Ancient phonetic values of Uath/Straif are not asserted.',
    'D4': {'base': {'up': 0, 'right': 1, 'down': 2, 'left': 3},
           'formula': 'group_index = (rotation + sign*(orientation_digit-1)) %4',
           'rotations': [0, 1, 2, 3], 'signs': [1, -1],
           'scope': 'Eight symmetries of the declared cyclic compass order, not all24 group permutations. Compass assignment is experimental, not historical stem-line geometry.'},
    'framings': FRAMINGS, 'directions': DIRECTIONS, 'centres': CENTRES,
    'headers': 'Suppress first16 canonical labels and their48 physical cells per message before framing.',
    'physical': 'Music.streams original row fragments, split at suppressed gaps. No cross-row/gap joining.',
    'canonical': 'One body per message in canonical trigram-digit order, including leading zeros.',
    'direction': 'Reverse each declared frame before run parsing when reverse is selected.',
    'run_rule': 'Maximal consecutive same-direction noncentre run. A different direction or centre closes it. Length1..5 selects the respective group letter; greater lengths emit INVALID, never chunks/modulo.',
    'tail_rule': 'A pending noncentre run at EOF emits one UNKNOWN slot, irrespective of its measured length. Centre is an explicit terminator; EOF is not.',
    'centre_boundary': 'Centre closes a pending run and emits no character; decoded letters remain adjacent across centres.',
    'centre_word_space': 'Each maximal centre run emits one literal space, including leading/trailing spaces. No additional output whitespace normalization.',
    'mask_rule': 'Unknown masked cells do not become centres; physical gaps reset frames and pending runs become UNKNOWN.',
    'mapping_cases': len(D4) * len(FRAMINGS) * len(DIRECTIONS) * len(CENTRES),
    'corpus_cases': 2,
    'primary': 'Whole-menu maximum mean themes.model joint-bigram log probability, pooled within-fragment edges after literal NG expansion, over both fixed corpora.',
    'unknown_invalid': 'Each contributes one None character slot. Every adjacent edge containing one retains corpus floor and denominator. No joining across an invalid run or frame boundary.',
    'scorer': 'Unchanged NFC-uppercase space+A-Z+ÅÄÖ add-one JOINT bigram model; corpus whitespace collapsed, candidate output whitespace left literal. Internal NG edges are scored identically in actual and controls.',
    'eligibility': 'At least two character slots per message and at least one scored edge pooled; same actual/null rule.',
    'validity_diagnostic': 'Maximum valid closed-letter-run fraction over full menu. Denominator includes INVALID and UNKNOWN runs, excludes centre spaces. Separately menu-calibrated; never a SIGNAL gate.',
    'decision': 'SIGNAL only if the sole primary language whole-menu p <=.01.',
    'null': '199 uniform common permutations of labels0..82, shared across all nine messages; reconstruct physical digits, apply identical header suppression, rerun entire menu and both corpora.',
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def receipt(path, b):
    normalized = b.decode('utf8').replace('\r\n', '\n').replace('\r', '\n').encode('utf8')
    return {'path': str(path), 'bytes': len(b), 'sha256': sha(b),
            'normalized_utf8_lf_sha256': sha(normalized)}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


def guarded_function(source, name, namespace):
    definitions = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(definitions) == 1
    exec(compile(ast.Module(body=definitions, type_ignores=[]), 'guarded ' + name, 'exec'), namespace)
    return namespace[name]


def verify_packet(packet):
    assert packet['orientation_labels'] == ['center', 'up', 'right', 'down', 'left']
    assert len(packet['messages']) == 9
    for message in packet['messages'].values():
        expected = {(r, c) for r, row in enumerate(message['rows']) for c in range(len(row))}
        seen = set()
        for j, t in enumerate(message['trigrams']):
            assert t['index'] == j and t['value'] == message['values'][j]
            v = t['value']; digits = [v // 25, v // 5 % 5, v % 5]
            assert 0 <= v < 83 and t['digits'] == digits
            assert [message['rows'][r][c] for r, c in t['coordinates']] == digits
            for coordinate in t['coordinates']:
                coordinate = tuple(coordinate)
                assert coordinate in expected and coordinate not in seen
                seen.add(coordinate)
        assert seen == expected


def framed_messages(messages, permutation, streams):
    out = {framing: [] for framing in FRAMINGS}
    for name, message in messages.items():
        framed = streams({name: message}, permutation)
        for framing in FRAMINGS:
            assert sum(map(len, framed[framing])) == (len(message['values']) - 16) * 3
            out[framing].extend((name, j, tuple(int(c) for c in seq))
                                for j, seq in enumerate(framed[framing]))
    return out


def run_events(seq, centre_policy):
    events = []
    previous, length = None, 0
    for d in seq:
        if d == previous:
            length += 1
            continue
        if previous not in (None, 0):
            events.append((previous, length, 'LETTER' if length <= 5 else 'INVALID'))
        if d == 0 and centre_policy == 'word_space':
            events.append((0, 0, 'SPACE'))
        previous, length = d, 1
    if previous not in (None, 0):
        events.append((previous, length, 'UNKNOWN'))
    return events


def event_text(event, rotation, sign):
    d, length, status = event
    if status == 'SPACE':
        return ' '
    if status != 'LETTER':
        return None
    group = (rotation + sign * (d - 1)) % 4
    return GROUPS[group][length - 1]


def setting(rotation, sign, framing, direction, centre, corpus=None):
    return {'rotation': rotation, 'sign': sign,
            'orientation_to_group': {name: (rotation + sign * j) % 4
                                     for j, name in enumerate(('up', 'right', 'down', 'left'))},
            'framing': framing, 'direction': direction, 'centre_policy': centre,
            'corpus': corpus}


def statistics(decoded, rotation, sign, retain=False):
    edges, counts, per_message, chars_by_message = Counter(), Counter(), {}, Counter()
    previews = []
    for name, number, events in decoded:
        chars = []
        local = per_message.setdefault(name, Counter())
        for event in events:
            text = event_text(event, rotation, sign)
            counts[event[2]] += 1
            local[event[2]] += 1
            emitted = list(text) if text is not None else [None]
            chars.extend(emitted)
            local['character_slots'] += len(emitted)
            local['NG_expansions'] += text == 'NG'
        edges.update(zip(chars, chars[1:]))
        chars_by_message[name] += len(chars)
        if retain and len(previews) < 10:
            previews.append({'message': name, 'fragment': number,
                             'first100_character_slots': ''.join(c if c is not None else '?' for c in chars[:100])})
    pairs = sum(edges.values())
    eligible = len(chars_by_message) == 9 and min(chars_by_message.values()) >= 2 and pairs > 0
    run_slots = counts['LETTER'] + counts['INVALID'] + counts['UNKNOWN']
    details = {'event_counts': dict(counts), 'run_slots': run_slots, 'within_fragment_pairs': pairs,
               'character_slots': sum(chars_by_message.values()),
               'per_message': {name: dict(value) for name, value in per_message.items()},
               'previews': previews,
               'complete_all_nine_literal_decodings': counts['INVALID'] == counts['UNKNOWN'] == 0}
    return edges, pairs, eligible, counts['LETTER'], run_slots, details


def evaluate(framed, models, retain=False):
    best, validity, eligible_cases = None, None, 0
    for framing in FRAMINGS:
        for direction in DIRECTIONS:
            for centre in CENTRES:
                decoded = [(name, number, run_events(seq if direction == 'forward' else seq[::-1], centre))
                           for name, number, seq in framed[framing]]
                for rotation, sign in D4:
                    edges, pairs, eligible, letters, run_slots, detail = statistics(decoded, rotation, sign, retain)
                    if not eligible:
                        continue
                    eligible_cases += 1
                    candidate = setting(rotation, sign, framing, direction, centre)
                    if validity is None or letters * validity[1] > validity[0] * run_slots:
                        validity = (letters, run_slots, candidate, detail)
                    for corpus, (scores, floor) in models.items():
                        score = math.fsum(count * scores.get(edge, floor) for edge, count in edges.items()) / pairs
                        if best is None or score > best[0]:
                            best = (score, candidate | {'corpus': corpus}, detail)
    assert best is not None and validity is not None
    result = {'language_max': best[0], 'valid_letter_count': validity[0],
              'valid_run_denominator': validity[1], 'validity_fraction_max': validity[0] / validity[1],
              'eligible_mapping_cases': eligible_cases, 'eligible_language_cases': eligible_cases * len(models)}
    if retain:
        result.update(language_winner=best[1], language_details=best[2],
                      validity_winner=validity[2], validity_details=validity[3])
    return result


def definition_checks():
    assert run_events((1, 0), 'boundary') == [(1, 1, 'LETTER')]
    assert run_events((1,) * 5 + (0,), 'boundary') == [(1, 5, 'LETTER')]
    assert run_events((1,) * 6 + (0,), 'boundary') == [(1, 6, 'INVALID')]
    assert run_events((1,) * 6, 'boundary') == [(1, 6, 'UNKNOWN')]
    assert run_events((1, 2, 2), 'boundary') == [(1, 1, 'LETTER'), (2, 2, 'UNKNOWN')]
    assert run_events((0, 0, 1, 0, 0), 'word_space') == [(0, 0, 'SPACE'), (1, 1, 'LETTER'), (0, 0, 'SPACE')]
    assert run_events((1, 0, 1, 0), 'boundary') == [(1, 1, 'LETTER'), (1, 1, 'LETTER')]
    assert event_text((3, 3, 'LETTER'), 0, 1) == 'NG'
    assert list(event_text((3, 3, 'LETTER'), 0, 1)) == ['N', 'G']
    assert event_text((1, 6, 'INVALID'), 0, 1) is None
    assert len({tuple((r + s * i) % 4 for i in range(4)) for r, s in D4}) == 8
    assert MENU['mapping_cases'] == 64
    return {'literal_count1_to5': True, 'overlong_closed_run_invalid': True,
            'EOF_pending_run_unknown': True, 'direction_change_terminates': True,
            'one_space_per_centre_run': True, 'NG_expands_two_characters': True,
            'eight_distinct_D4_assignments': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, default=WORK / OUTPUT)
    args = parser.parse_args()
    start = time.time()
    files = {name: (args.root / name).read_bytes() for name in ROOT_FILES}
    ledger = files['notes/IDEAS.md'].decode('utf8')
    assert '| A43 |' in ledger, 'Parent must register A43 in ledger before evaluation.'
    relevant_nodes = [{k: n[k] for k in ('id', 'title', 'rule', 'observed', 'limits') if k in n}
                      for n in json.loads(files['data/research-map.json'])['nodes']
                      if n.get('id') == 'historical-scripts' or 'ogham' in json.dumps(n).lower()]
    namespace = dict(Counter=Counter, math=math, unicodedata=unicodedata)
    streams = guarded_function(files['scripts/tier1_music.py'].decode('utf8'), 'streams', namespace)
    model = guarded_function(files['scripts/tier1_themes.py'].decode('utf8'), 'model', namespace)
    checks = definition_checks()
    packet_path = WORK / 'data/derived/messages.json'
    packet_bytes = packet_path.read_bytes()
    packet = json.loads(packet_bytes)
    verify_packet(packet)
    models, corpus_receipts = {}, {}
    for language, relative in CORPORA.items():
        path = WORK / relative
        corpus_receipts[language] = receipt(path, path.read_bytes())
        models[language] = model(path)
    actual_frames = framed_messages(packet['messages'], list(range(83)), streams)
    assert all(sum(len(seq) for _, _, seq in frames) == 2676 for frames in actual_frames.values())
    observed = evaluate(actual_frames, models, True)
    rng, null, permutations = random.Random(SEED), [], []
    for trial in range(NULLS):
        permutation = list(range(83)); rng.shuffle(permutation)
        permutations.append(permutation)
        null.append(evaluate(framed_messages(packet['messages'], permutation, streams), models))
        if (trial + 1) % 25 == 0:
            print('A43 nulls', trial + 1, flush=True)
    language_ge = sum(r['language_max'] >= observed['language_max'] - 1e-12 for r in null)
    validity_ge = sum(r['valid_letter_count'] * observed['valid_run_denominator'] >= observed['valid_letter_count'] * r['valid_run_denominator'] for r in null)
    p = (1 + language_ge) / (1 + NULLS)
    status = 'SIGNAL' if p <= .01 else 'NOTHING'
    result = {
        'screen': 'A43', 'tier': 1, 'date': '2026-10-10', 'status': status,
        'hypothesis': 'Four direction groups and same-direction closed run lengths1..5 produce a source-fixed twenty-letter Ogham-like transcription.',
        'primary_sources': PRIMARY_SOURCES, 'menu': MENU, 'observed': observed,
        'primary': {'metric': 'sole primary whole-menu language maximum', 'actual': observed['language_max'],
                    'null_ge': language_ge, 'null_replicates': NULLS, 'p': p,
                    'null_mean': sum(r['language_max'] for r in null) / NULLS,
                    'null_min': min(r['language_max'] for r in null),
                    'null_max': max(r['language_max'] for r in null)},
        'validity_diagnostic': {'actual': observed['validity_fraction_max'],
                               'count': observed['valid_letter_count'], 'denominator': observed['valid_run_denominator'],
                               'null_ge': validity_ge, 'null_replicates': NULLS,
                               'p': (1 + validity_ge) / (1 + NULLS),
                               'selection_rule': 'Descriptive full-menu validity only, not a SIGNAL gate.'},
        'framing_metadata': {framing: {'frames': len(frames), 'body_cells': sum(len(s) for _, _, s in frames),
                                       'frames_per_message': dict(Counter(name for name, _, _ in frames))}
                             for framing, frames in actual_frames.items()},
        'null': {'seed': SEED, 'replicates': NULLS,
                 'permutation_array_sha256': sha(json.dumps(permutations, separators=(',', ':')).encode()),
                 'maxima': null,
                 'preserves': 'All canonical label equality, shared starts, frequency multiset and no adjacent same labels; original physical coordinates/header masks. Same permutation for all messages.',
                 'varies': 'Orientation marginals, directional run lengths, centres/spaces, invalid/tail events and NG expansions. All menus rescored.',
                 'ties': 'Language >= actual minus1e-12; validity exact integer cross-products.'},
        'definition_checks': checks | {'physical_cells_match_trigrams': True, 'guarded_helpers_only': True,
                                       'both_framings_cover2676_body_cells': True},
        'corpus_models': {language: {'alphabet_size': 30, 'floor': floor,
                                     'joint_bigram_weights_sha256': sha(json.dumps([[a, b, v] for (a, b), v in sorted(scores.items())], separators=(',', ':'), ensure_ascii=False).encode('utf8'))}
                          for language, (scores, floor) in models.items()},
        'duplicate_check': {'ledger_lines_before_run': [line for line in ledger.splitlines() if '| A43 |' in line or 'ogham' in line.lower()],
                            'relevant_map_nodes': relevant_nodes,
                            'new_rule': 'Historical-scripts node mentioned an unspecified Ogham analogy. This screen states a literal directional group/run-count carrier. It does not reuse Bacon validity or generic binary alternating-run length bytes.'},
        'limitations': [
            'Finite64 mappings and two modern language corpora, not an Ogham/script/cipher family exclusion or ancient Irish language test.',
            'Compass cyclic base and run termination/reset rules are explicit experimental assumptions; primary tables define letters, not an Eye key.',
            'Museum transcribes Fearn as V; UCC explicitly gives F/V. Fixed F was requested before evaluation. Uath H and Straif Z are conventional display transcriptions with historic phonetic ambiguity; C/K and Z/SS alternatives were not fitted/tested.',
            'The basic20 letters omit J,P,V,W,X,Y and ÅÄÖ as individual symbols; NG is literal two-character output. This restrictive inventory is held fixed in the controls.',
            'EOF runs stay UNKNOWN and closed runs longer than5 stay INVALID, even if fragments look readable. No chunking, modulo, edited spaces, source editions or dictionary fitting.',
            'Primary PDFs were verified through official extracted chart/table text. No claim of pixel-level PDF inspection; no downloaded copy/hash was retained. Unicode version URL is pinned18.0; museum/UCC URLs are unpinned.',
            'Joint-bigram Kalevala model is a crude proxy, reused unchanged. Alphabetic output and valid short runs are automatic by construction, never independent evidence.',
            'All nine previously known messages reused; no blind/held-out/message9 claim. Per-screen full-menu correction does not adjust the entire creative-search program.',
            'Preparation read of the prior A24 implementation preceded its subsequent explicit code-template authorization. Exact original path/hash and pre-evaluation timing bound are in INPUTS implementation_exposure_outside_experimental_allowlist. No hidden/truth input was accessed and no blinding claim exists.',
        ],
        'elapsed_seconds': time.time() - start,
    }
    inputs = {
        'screen': 'A43', 'date': '2026-10-10', 'owned_paths': [SCRIPT, OUTPUT + '/**'],
        'exact_read_allowlist': {'root_files': list(ROOT_FILES),
                                 'worktree_files': ['data/derived/messages.json', *CORPORA.values()],
                                 'subsequently_authorized_code_template': str(WORK / 'scripts/tier1_binary_runs.py'),
                                 'public_primary_documents': [s['url'] for s in PRIMARY_SOURCES]},
        'root_files': [receipt(args.root / name, b) for name, b in files.items()],
        'messages': receipt(packet_path, packet_bytes), 'corpora': corpus_receipts,
        'implementation_exposure_outside_experimental_allowlist': {
            'path': str(EXPOSED_TEMPLATE_PATH),
            'bytes': 23661,
            'sha256': '725b9dbb78df38b3bf83f1e4191f518685aa2e6499d97109a882387de82beddb',
            'normalized_utf8_lf_sha256': '725b9dbb78df38b3bf83f1e4191f518685aa2e6499d97109a882387de82beddb',
            'timing': 'Preparation read before A43 implementation and evaluation; before2026-10-10 12:48:21 UTC clock receipt. Exact access instant was not captured. File last-write2026-10-10T12:37:07.825186+00:00 and unchanged source hash recorded at12:48:21 UTC.',
            'scope': 'Read my own prior A24 implementation as a programming template during preparation while outside the initial list. No prior RESULT/INPUTS output or hidden/truth input was opened for A43; no code imported from it. Parent informed before evaluation.',
            'later_authorization': 'Parent subsequently explicitly allowed the committed scripts/tier1_binary_runs.py implementation as a code template for A43. This does not retroactively label the earlier read as originally allowlisted.',
            'impact': 'No blinding or new-input novelty claimed; experimental input/scorer/table/menu remain the declared A43 ones.'},
        'primary_sources': PRIMARY_SOURCES,
        'guarded_definitions': ['tier1_music.streams', 'tier1_themes.model'],
        'menu': MENU, 'seed': SEED, 'null_replicates': NULLS,
        'script': receipt(Path(__file__).resolve(), Path(__file__).read_bytes()),
        'dependencies': ['Python standard library only'], 'generated_manifest': [],
        'regenerate': f'python {SCRIPT} --root "{args.root}"',
        'safeguards': 'No private fixture, broad artifact search, run_all.py, game/Lua execution, external posting, new peer/helper agents, freeze, review, map edit or commit.',
    }
    write_json(args.output / 'INPUTS.json', inputs)
    write_json(args.output / 'RESULT.json', result)
    print(json.dumps({'status': status, 'primary': result['primary'],
                      'validity_diagnostic': result['validity_diagnostic'],
                      'winner': observed['language_winner'],
                      'winner_counts': observed['language_details']['event_counts'],
                      'cases': observed['eligible_mapping_cases'], 'elapsed_seconds': result['elapsed_seconds']}, ensure_ascii=True))


if __name__ == '__main__':
    main()
