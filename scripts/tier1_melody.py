"""A10 cheap five-pitch melody screen; static source, exposed messages, stdlib.

The two metrics and complete menu are declared below. No listening, game/Lua
execution, source-language fitting, cadence/tonic selection or song-count repeat.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import importlib.util
from itertools import permutations
import json
import math
from pathlib import Path
import random
import re
import statistics
import sys
import time

ROOT_DEFAULT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
SEED = 2026101010
HEADER = 16
MEMBER = 'data/scripts/magic/kantele.lua'
PITCHES = {'a': 9, 'd': 2, 'dis': 3, 'e': 4, 'g': 7}
FRAMINGS = ('physical_rows', 'canonical_digits')
METRICS = ('smoothness_unequal', 'repeated_directed_interval_distinct')
SOURCES = [
    {'title': 'LilyPond Music Glossary 2.24.4, Pitch names',
     'url': 'https://lilypond.org/doc/v2.24/Documentation/music-glossary/pitch-names',
     'accessed': '2026-10-10',
     'supports': 'German/Finnish dis is D-sharp; natural a,d,e,g names.'},
    {'title': 'LilyPond Music Glossary 2.24.4, Chromatic scale',
     'url': 'https://lilypond.org/doc/v2.24/Documentation/music-glossary/chromatic-scale',
     'accessed': '2026-10-10', 'supports': 'Chromatic scale consists of twelve semitones.'},
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def metadata(path, raw):
    text = raw.decode('utf8').replace('\r\n', '\n').replace('\r', '\n')
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha(raw),
            'normalized_utf8_lf_sha256': sha(text.encode('utf8'))}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def message_streams(message, relabel):
    """Exact A02 framing, grouped by message for equal message weighting."""
    rows = [[None] * len(row) for row in message['rows']]
    flat = []
    for j, trigram in enumerate(message['trigrams']):
        value = relabel[trigram['value']]
        digits = (value // 25, (value // 5) % 5, value % 5)
        if j >= HEADER:
            flat.extend(digits)
            for (r, c), digit in zip(trigram['coordinates'], digits):
                rows[r][c] = digit
    physical = []
    for row in rows:
        # Header holes split streams rather than introducing a new adjacency.
        current = []
        for digit in row + [None]:
            if digit is None:
                if current:
                    physical.append(current)
                    current = []
            else:
                current.append(digit)
    return {'physical_rows': physical, 'canonical_digits': [flat]}


def counts(sequences):
    pairs, triples = Counter(), Counter()
    all_pairs, all_triples = 0, 0
    for seq in sequences:
        all_pairs += max(0, len(seq)-1)
        all_triples += max(0, len(seq)-2)
        pairs.update((a, b) for a, b in zip(seq, seq[1:]) if a != b)
        triples.update((a, b, c) for a, b, c in zip(seq, seq[1:], seq[2:])
                       if len({a, b, c}) == 3)
    if not pairs or not triples:
        raise ValueError('missing eligible edges/triples; no silent short-body omission')
    return pairs, triples, {'cells': sum(map(len, sequences)), 'frames': len(sequences),
                            'all_edges': all_pairs, 'eligible_unequal_edges': sum(pairs.values()),
                            'all_triples': all_triples,
                            'eligible_three_distinct_triples': sum(triples.values())}


def circular(a, b):
    delta = abs(a-b)
    return min(delta, 12-delta)


def mapped_metrics(pair, triple, pitch):
    smooth = sum(n*circular(pitch[a], pitch[b]) for (a, b), n in pair.items()) / sum(pair.values())
    repeated = sum(n for (a, b, c), n in triple.items()
                   if (pitch[b]-pitch[a]) % 12 == (pitch[c]-pitch[b]) % 12) / sum(triple.values())
    return smooth, repeated


def evaluate(messages, relabel, maps):
    """One score per metric x frame x map; same map shared by all nine bodies."""
    by_frame = {f: [] for f in FRAMINGS}
    stats = {f: [] for f in FRAMINGS}
    for name, message in messages.items():
        for framing, seqs in message_streams(message, relabel).items():
            pairs, triples, stat = counts(seqs)
            by_frame[framing].append((pairs, triples))
            stats[framing].append(dict(name=name, **stat))
    scores = []
    details = []
    for metric in METRICS:
        index = METRICS.index(metric)
        for framing in FRAMINGS:
            for names in maps:
                pitch = tuple(PITCHES[n] for n in names)
                raw = [mapped_metrics(p, t, pitch)[index] for p, t in by_frame[framing]]
                average = statistics.fmean(raw)
                # Both columns point in the same high-is-interesting direction.
                scores.append(-average if index == 0 else average)
                details.append({'metric': metric, 'framing': framing,
                                'orientation_to_note': dict(enumerate(names)),
                                'orientation_to_pitch_class': dict(enumerate(pitch)),
                                'raw_mean': average, 'per_message_raw': raw})
    return scores, details, stats


def max_bank(panel, column_indices):
    """Exchangeable symmetric standardization; same operation for every row.

    Each column uses population mean/SD across actual+199 controls. This is a
    units conversion for the predeclared bank, not a normal-tail probability.
    Empirical max-row tail handles all 480 selected metric/frame/map columns.
    """
    size = len(panel)
    means = {j: statistics.fmean(row[j] for row in panel) for j in column_indices}
    deviations = {j: math.sqrt(statistics.fmean((row[j]-means[j])**2 for row in panel))
                  for j in column_indices}
    maxima, winners = [], []
    for row in panel:
        z = [(0.0 if deviations[j] == 0 else (row[j]-means[j])/deviations[j], j)
             for j in column_indices]
        value, index = max(z, key=lambda x: x[0])
        maxima.append(value)
        winners.append(index)
    exceed = sum(v >= maxima[0] for v in maxima[1:])
    return {'actual_max_standardized': maxima[0], 'winning_column': winners[0],
            'null_maxima': maxima[1:], 'null_exceedances': exceed,
            'p_add_one': (1+exceed)/size,
            'null_maximum': max(maxima[1:]), 'null_mean': statistics.fmean(maxima[1:]),
            'normalization': 'per-column mean and population SD of all actual+null rows; '
                             'exchangeable transformation; empirical tail, no Gaussian assumption'}


def sanity(a02, messages):
    synthetic = [
        ([2, 3, 4], 1.0, 1.0),
        ([2, 4, 3], 1.5, 0.0),
        ([9, 2, 7], 5.0, 1.0),
    ]
    for pitch, expected_smooth, expected_repeat in synthetic:
        smooth = statistics.fmean(circular(a, b) for a, b in zip(pitch, pitch[1:]))
        repeat = float((pitch[1]-pitch[0]) % 12 == (pitch[2]-pitch[1]) % 12)
        assert (smooth, repeat) == (expected_smooth, expected_repeat)
    # Return/backtrack D-sharp,A,D-sharp is excluded, including the 6,6 case.
    assert len({3, 9, 3}) != 3
    baseline_pitches = tuple(PITCHES.values())
    expected_distance = statistics.fmean(circular(a, b) for a, b in permutations(baseline_pitches, 2))
    expected_repeat = statistics.fmean(float((b-a) % 12 == (c-b) % 12)
                                      for a, b, c in permutations(baseline_pitches, 3))
    assert abs(expected_distance-3.4) < 1e-12 and abs(expected_repeat-0.1) < 1e-12
    # Pure existing framing function only: no A02 score/main is called.
    for perm in (list(range(83)), list(reversed(range(83)))):
        prior = a02.streams(messages, perm)
        own = {f: [''.join(map(str, seq)) for message in messages.values()
                   for seq in message_streams(message, perm)[f]] for f in FRAMINGS}
        assert own == prior
    seq = [0, 2, 1, 3, 4, 1, 2, 0, 4, 2]
    for names in permutations(sorted(PITCHES)):
        pitch = tuple(PITCHES[n] for n in names)
        p, t, _ = counts([seq])
        pr, tr, _ = counts([seq[::-1]])
        assert mapped_metrics(p, t, pitch) == mapped_metrics(pr, tr, pitch)
    return {'synthetic_pitch_sequences': [{'pitch_classes': x, 'smoothness': s,
                                           'repeat_fraction': r} for x, s, r in synthetic],
            'backtrack_tritone_excluded': True,
            'uniform_note_map_expected_unequal_distance': expected_distance,
            'uniform_note_map_expected_distinct_triple_repeat': expected_repeat,
            'A02_framing_identity_and_reverse_label_controls': 'passed',
            'all_120_maps_synthetic_reverse_invariance': 'passed',
            'scope': 'deterministic parser/metric sanity checks, no planted recovery or independent validation'}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run', action='store_true')
    ap.add_argument('--nulls', type=int, default=199)
    ap.add_argument('--seed', type=int, default=SEED)
    ap.add_argument('--context-root', type=Path, default=ROOT_DEFAULT)
    args = ap.parse_args()
    if not args.run:
        ap.error('screen execution requires --run')
    if args.nulls != 199:
        ap.error('this bounded starter uses exactly 199 common-label nulls')
    started = time.monotonic()
    work = Path(__file__).resolve().parents[1]
    root = args.context_root
    paths = {
        'messages': work/'data/derived/messages.json',
        'research_map': root/'data/research-map.json',
        'ideas': root/'notes/IDEAS.md',
        'A02_definitions': root/'scripts/tier1_music.py',
        'A02_receipt': root/'results/tier1_music_20261010/RESULT.json',
        'archive_parser_definitions': root/'scripts/tier1_game_codebooks.py',
    }
    source_bytes = {key: path.read_bytes() for key, path in paths.items()}
    inputs = {key: metadata(paths[key], raw) for key, raw in source_bytes.items()}
    packet = json.loads(source_bytes['messages'])
    messages = packet['messages']
    if len(messages) != 9 or set(v for m in messages.values() for v in m['values']) != set(range(83)):
        raise ValueError('unexpected message/support packet')
    for message in messages.values():
        assert len(message['values']) == len(message['trigrams'])
        assert message['values'] == [t['value'] for t in message['trigrams']]
        for t in message['trigrams']:
            v = t['value']
            assert [message['rows'][r][c] for r, c in t['coordinates']] == [v//25, (v//5)%5, v%5]
    parser = load_module('tier1_game_codebooks', paths['archive_parser_definitions'])
    a02 = load_module('a02_definitions_only', paths['A02_definitions'])
    archive = Path(parser.DEFAULT_WAK)
    wak = archive.read_bytes()
    assert sha(wak) == parser.WAK_SHA
    index = parser.wak_index(wak)
    offset, size = index[MEMBER]
    lua = wak[offset:offset+size]
    songs = {}
    text = lua.decode('utf8')
    for name in ('portal', 'bomb', 'worm'):
        match = re.search(r'\b'+name+r'\s*=\s*\{([^}]+)\}', text)
        songs[name] = re.findall(r'"([a-z0-9]+)"', match.group(1))
    notes = sorted({n for song in songs.values() for n in song})
    assert notes == sorted(PITCHES)
    prior = json.loads(source_bytes['A02_receipt'])
    assert prior['songs'] == songs and prior['inputs']['asset_sha256'] == sha(lua)
    maps = list(permutations(notes))
    sanity_checks = sanity(a02, messages)
    actual, columns, stats = evaluate(messages, list(range(83)), maps)
    panel = [actual]
    rng = random.Random(args.seed)
    permutation_hash = hashlib.sha256()
    for j in range(args.nulls):
        relabel = list(range(83))
        rng.shuffle(relabel)
        permutation_hash.update(bytes(relabel))
        score, _, _ = evaluate(messages, relabel, maps)
        panel.append(score)
        if (j+1) % 50 == 0:
            print(f'null {j+1}/{args.nulls}', flush=True)
    full = max_bank(panel, list(range(len(columns))))
    full['winning_setting'] = columns[full.pop('winning_column')]
    metrics = {}
    for metric in METRICS:
        selected = [j for j, c in enumerate(columns) if c['metric'] == metric]
        diag = max_bank(panel, selected)
        diag['winning_setting'] = columns[diag.pop('winning_column')]
        # Direct raw extrema are useful; these two metric banks are diagnostic.
        row_extrema = [max(row[j] for j in selected) for row in panel]
        raw_exceed = sum(n >= row_extrema[0] for n in row_extrema[1:])
        direct_index = max(selected, key=lambda j: actual[j])
        diag['direct_raw_best_setting'] = columns[direct_index]
        diag['direct_menu_p_add_one'] = (1+raw_exceed)/(1+args.nulls)
        diag['direct_menu_null_exceedances'] = raw_exceed
        diag['direct_raw_null_extrema'] = [-n if metric == METRICS[0] else n for n in row_extrema[1:]]
        metrics[metric] = diag
    decision = 'SIGNAL' if full['p_add_one'] <= 0.01 else 'NOTHING'
    body_symbols = sum(len(m['values'])-HEADER for m in messages.values())
    menu = {'pitch_classes_C_zero': PITCHES, 'note_assignments': 120,
            'framing': list(FRAMINGS), 'metrics': list(METRICS), 'score_columns': len(columns),
            'header_canonical_labels_removed_per_message': HEADER,
            'aggregation': 'metric computed per message across within-frame eligible events; '
                           'arithmetic mean of nine message rates; one note map shared across all bodies',
            'smoothness_unequal': 'negative mean min(abs(p_i-p_j),12-abs(p_i-p_j)); only unequal '
                                  'adjacent orientations; removes mapping-invariant zero intervals',
            'repeated_directed_interval_distinct': 'fraction of three-distinct-orientation triples '
                                                  'with successive directed mod-12 differences equal',
            'reversal': 'not an extra menu: both metrics exactly invariant when reversing each frame',
            'pitch_model': 'twelve-tone pitch classes; no measured audio frequency/octave/rhythm/tuning claim',
            'no_tonic_or_cadence_selection': 'source does not nominate an Eye-message tonic or phrase ending'}
    read_map = json.loads(source_bytes['research_map'])
    nodes = read_map['nodes']
    nodes = list(nodes.values()) if isinstance(nodes, dict) else nodes
    hits = [n for n in nodes if any(s in json.dumps(n).lower() for s in ('kantele','melody','music','musical'))]
    inputs.update({
        'script': metadata(Path(__file__), Path(__file__).read_bytes()),
        'archive': {'path': str(archive), 'bytes': len(wak), 'sha256': sha(wak),
                    'member_only': MEMBER, 'index_entries': len(index)},
        'member': {'name': MEMBER, 'offset': offset, 'bytes': size, 'sha256': sha(lua),
                   'source_note_union': notes, 'selection': 'union of portal/bomb/worm literal note identifiers; '
                                                             'same five notes as A02; alchemy not interpreted'},
        'primary_music_docs': SOURCES,
        'owned_paths': ['scripts/tier1_melody.py', 'results/tier1_melody_20261010/INPUTS.json',
                        'results/tier1_melody_20261010/RESULT.json'],
        'allowlist': [str(p) for p in paths.values()]+[str(archive)+'::'+MEMBER,
                                                          str(Path(__file__))],
        'seed': args.seed, 'nulls': args.nulls,
        'null_permutations_concatenated_bytes_sha256': permutation_hash.hexdigest(),
        'null': 'Uniform common permutation of canonical labels0..82, reconstructed into the exact '
                'physical trigram coordinates/digit order; reused across all nine messages, settings '
                'and both metrics. Preserves canonical equality/no-adjacent-repeat, alphabet range, '
                'message lengths, shared-header relationships; header16 stripped identically.',
        'decision': 'Tier1 SIGNAL only if empirical full 480-column bank p<=.01, otherwise NOTHING '
                    'for this finite pitch-model/metric menu; no musical-family exclusion',
        'menu': menu, 'dependency': 'Python standard library only', 'generated_manifest': [],
        'regenerate': f'python scripts/tier1_melody.py --run --nulls 199 --seed {args.seed}',
    })
    result = {'tier': 1, 'date': '2026-10-10', 'idea': 'A10', 'status': decision,
              'full_metric_bank': full, 'metric_diagnostics': metrics, 'menu': menu,
              'sanity_checks': sanity_checks, 'body_symbols': body_symbols, 'body_cells': 3*body_symbols,
              'actual_framing_counts_per_message': stats,
              'duplicate_check': {'root_map_music_matches': len(hits),
                                  'A02_scope': 'Three literal authored song motifs counted over120 maps '
                                               'x2 directions x2 frames; not interval grammar.',
                                  'A02_motif_count': prior['actual']['score'],
                                  'A02_p_add_one': prior['p_add_one'],
                                  'A10_distinction': 'No literal song occurrences scored; smoothness and '
                                                     'directed-interval equality of source-fixed pitch set.'},
              'elapsed_seconds': time.monotonic()-started,
              'limitations': [
                  'All nine messages exposed; exploratory screen, no holdout/blind/new-message claim.',
                  'Names are interpreted using conventional pitches; source identifiers verified, '
                  'audio assets and frequencies not inspected. No octave, tuning, duration or rhythm recovered.',
                  'The source set includes D,D-sharp,E and is not asserted to be a conventional pentatonic scale.',
                  'Canonical labels0..82 impose digit-position imbalance: leading digits only0..3. '
                  'Period-three preferences/range geometry and row-boundary effects can mimic structure; '
                  'every matched null uses the same range, encoding, body trim, joins and frames.',
                  'Raw glyph orientation repeats/entropy and return patterns are mapping-invariant; '
                  'zero intervals and backtracks are excluded from the respective pitch metrics.',
                  'Repeated directed intervals can also be large leaps; metric is regularity, not pleasant music.',
                  'Scores test only two finite metric choices; cadence/phrase/tonic assumptions lack a source.',
                  'Both individual metric banks are descriptive diagnostics; only full-bank empirical p '
                  'controls the Tier1 decision. Symmetric z scores are units, not Gaussian significance.',
                  'A02 motif counts are historical context, not combined evidence or a new repeated scan.',
              ]}
    out = work/'results/tier1_melody_20261010'
    out.mkdir(parents=True, exist_ok=True)
    for name, data in [('INPUTS.json', inputs), ('RESULT.json', result)]:
        (out/name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    print(json.dumps({'idea':'A10', 'status':decision, 'columns':len(columns),
                      'actual_max_standardized': full['actual_max_standardized'],
                      'exceedances':full['null_exceedances'], 'p_add_one':full['p_add_one'],
                      'elapsed_seconds':result['elapsed_seconds']}), flush=True)


if __name__ == '__main__':
    main()
