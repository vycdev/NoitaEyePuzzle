"""Literal Cessation calendar-key transfer; no unknown-key fitting.

Reuses the repository's eye_streams traversal implementation, loaded by AST
without its historical main/imports. A small sourced skip decoder supplies the
one new operation; no modular reduction, padding or invalid-position repair.
"""
import ast
import csv
from collections import Counter
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/developer_prior_puzzles_20261025'
GEN = OUT / 'generated'
DEADLINE = datetime.fromisoformat('2026-10-25T13:51:59+00:00')
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'


def clock(stage):
    now = datetime.now(timezone.utc)
    assert now < DEADLINE, 'Hard deadline; stop research'
    print(json.dumps({'stage': stage, 'utc': now.isoformat()}), flush=True)


def save(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def pin(p):
    b = p.read_bytes()
    return {'path': str(p.relative_to(ROOT)), 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def walk(seq, key, minimal=True):
    p = -1; bits = []; replay = []; positions = []
    for i, distance in enumerate(seq):
        if distance == 0:
            p = -1; replay.append(0); continue
        if not 1 <= distance <= 5:
            return bits, {'at': i, 'reason': 'NOT_A_SOURCE_GLYPH', 'value': distance}, replay, positions
        q = p + distance
        if q >= len(key):
            return bits, {'at': i, 'reason': 'KEY_END', 'value': distance}, replay, positions
        bit = key[q]
        if minimal and bit in key[p+1:q]:
            return bits, {'at': i, 'reason': 'NOT_MINIMUM_SKIP', 'value': distance}, replay, positions
        nearest = next(j for j in range(p+1, q+1) if key[j] == bit)
        replay.append(nearest - p)
        bits.append(bit); positions.append(q); p = q
    return bits, None, replay, positions


def encode_runs(bit_runs, key):
    out = []
    for i, bits in enumerate(bit_runs):
        if i: out.append(0)
        p = -1
        for bit in bits:
            q = next(j for j in range(p+1, len(key)) if key[j] == bit)
            out.append(q-p); p = q
    return out


def controls():
    clock('published Cessation and independent tiny controls before Eye input')
    source = (GEN / 'cessation_original.txt').read_text(encoding='utf-8')
    printed = source.split('* key=')[1].splitlines()[0].strip()
    assert printed == '1100111101001111001010010101101' and len(printed) == 31
    key = tuple(map(int, printed[:30]))
    raw = source.split('Full (Merged messages + pillar message)')[-1].split('Split Runs')[0].strip()
    assert len(raw) == 482 and set(raw) == set('012345')
    seq = list(map(int, raw)); seq[0] = 3  # Explicit correction in original solution.
    bits, stop, replay, pos = walk(seq, key)
    assert stop is None and replay == seq and max(pos) == 29 and len(bits) == 456
    data = bytes(int(''.join(map(str, bits[i:i+8])), 2) for i in range(0, len(bits), 8))
    assert data.decode() == 'SEEKING TRUTH, THE WISE FIND INSTEAD ITS PROFOUND ABSENCE'
    bit_runs = []; p = -1; run = []
    for x in seq:
        if x == 0:
            bit_runs.append(run); run = []; p = -1
        else:
            p += x; run.append(key[p])
    bit_runs.append(run)
    assert encode_runs(bit_runs, key) == seq
    # Exhaust all binary keys of length 3..8 and all bit subsequences of each:
    # encoder picks the nearest matching bit, decoder must return the same bits.
    checks = 0
    for n in range(3, 9):
        for k in itertools.product((0, 1), repeat=n):
            words = {tuple(k[j] for j in range(n) if mask >> j & 1) for mask in range(1, 1 << n)}
            for word in words:
                encoded = encode_runs([word], k)
                if max(encoded) > 5: continue  # Beyond the source's five jump glyphs.
                got, failure, again, _ = walk(encoded, k)
                assert failure is None and tuple(got) == word and again == encoded
                checks += 1
    assert walk([3], (0, 0, 0))[1]['reason'] == 'NOT_MINIMUM_SKIP'
    assert walk([5, 5], key)[1] is not None
    assert walk([6], key)[1]['reason'] == 'NOT_A_SOURCE_GLYPH'
    assert walk([1] * 31, key)[1]['reason'] == 'KEY_END'
    assert walk([1, 0, 1], key)[0] == [1, 1]
    save('CONTROLS.json', {'status': 'PASS', 'utc': datetime.now(timezone.utc).isoformat(),
      'source': pin(GEN / 'cessation_original.html'), 'printed_key_bits': 31,
      'effective_key': printed[:30], 'effective_key_bits': 30,
      'published_events': len(seq), 'published_bits': len(bits), 'max_zero_based_key_index': max(pos),
      'published_text_exact': True, 'published_numeric_reencryption_exact': True,
      'published_first_glyph_correction': '2 -> 3, as specified by original solution',
      'tiny_exhaustive_roundtrips': checks, 'boundary_negative_checks': 5,
      'limit': 'Public solved example, not a blind recovery control or original-key gate credit.'})
    return key


def main():
    key = controls()
    prior = ROOT / 'scripts/cipher_models.py'
    tree = ast.parse(prior.read_text(encoding='utf-8'))
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'eye_streams']
    assert len(nodes) == 1
    scope = {}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(prior) + ' [eye_streams only]', 'exec'), scope)
    save('LITERAL_SCOPE.json', {
      'utc': datetime.now(timezone.utc).isoformat(), 'source': pin(Path(__file__)),
      'prior_implementation': pin(prior), 'key': ''.join(map(str, key)),
      'routes': ['rows/full', 'snake_rows/full', 'columns/full', 'triangle_digits/full',
                 'triangle_digits/c1', 'triangle_digits/body16'],
      'direction': ['forward', 'reverse'], 'orientation_maps': 'all 120 permutations of 1..5, and all 120 of 0..4',
      'direct_integer_views': 'full/c1/body16, forward/reverse; literal values only, no reduction',
      'grammar': '0 resets key cursor to -1 without emitting a bit; 1..5 move forward and emit the reached bit; minimum skip required; no wrap at key end.',
      'bytes': 'ASCII, MSB first, 8-bit, phase zero. Incomplete trailing bits and stopped suffixes remain explicit UNKNOWN; no deletion/padding.',
      'selection': 'Read all all-nine complete printable candidates if any; also top twelve diagnostics per map kind ranked by shortest consumed prefix, then total prefix, then setting ID.',
      'success': 'Coherent Finnish or English across several complete messages, exact re-encryption; ASCII/printability alone is not language.',
      'eye_allowlist': ['data/derived/messages.json'], 'already_exposed_all_nine': True,
      'unknown_key_fitting': False, 'gate_credit': 0, 'per_screen_cap_seconds': 3600})
    clock('literal finite key transfer; opening exact allowed public Eye packet')
    eye = ROOT / 'data/derived/messages.json'
    raw = eye.read_bytes(); assert hashlib.sha256(raw).hexdigest() == EYE_SHA
    messages = json.loads(raw)['messages']
    prepared = {}
    for name in NAMES:
        streams = scope['eye_streams'](messages[name])
        for route, seq in streams.items(): prepared[(name, route + '/full')] = seq
        for start, label in ((1, 'c1'), (16, 'body16')):
            prepared[(name, 'triangle_digits/' + label)] = streams['triangle_digits'][3*start:]
    routes = list(dict.fromkeys(route for _, route in prepared))
    rows = []; diagnostics = []; counts = Counter(); selected = {}
    trials = GEN / 'LITERAL_TRIALS.jsonl'
    with trials.open('w', encoding='utf-8') as f:
        configurations = []
        for kind, numbers in (('jumps1to5', range(1, 6)), ('reset0to4', range(5))):
            for mapping in itertools.permutations(numbers):
                for route in routes:
                    for reverse in (False, True): configurations.append((kind, mapping, route, reverse))
        for start, label in ((0, 'full'), (1, 'c1'), (16, 'body16')):
            for reverse in (False, True): configurations.append(('direct_integers', None, 'integers/' + label, reverse))
        for ident, (kind, mapping, route, reverse) in enumerate(configurations):
            if ident % 240 == 0: clock('literal batch ' + str(ident))
            decoded = []; consumes = []; complete = 0; printable = 0
            for name in NAMES:
                if kind == 'direct_integers':
                    start = {'full': 0, 'c1': 1, 'body16': 16}[route.split('/')[1]]
                    seq = messages[name]['values'][start:]
                else: seq = [mapping[x] for x in prepared[(name, route)]]
                if reverse: seq = seq[::-1]
                bits, stop, reencryption, _ = walk(seq, key)
                consumed = len(seq) if stop is None else stop['at']
                assert reencryption == seq[:consumed]
                payload = bytes(int(''.join(map(str, bits[i:i+8])), 2) for i in range(0, len(bits)-7, 8))
                tail = ''.join(map(str, bits[len(payload)*8:]))
                full = stop is None and not tail
                isprint = full and len(payload) > 0 and all(32 <= x < 127 or x in (9, 10, 13) for x in payload)
                complete += full; printable += isprint; consumes.append(consumed)
                counts['message_trials'] += 1; counts['complete_byte_messages'] += full
                counts['printable_complete_messages'] += isprint
                counts['prefix_reencryptions'] += 1
                counts['stop_' + (stop['reason'] if stop else 'NONE')] += 1
                decoded.append({'name': name, 'input_events': len(seq), 'consumed_events': consumed,
                  'bits': len(bits), 'tail_bits_UNKNOWN': tail, 'stop': stop,
                  'escaped_bytes': ascii(payload), 'complete': full, 'printable': isprint})
            record = {'setting': ident, 'kind': kind, 'map': mapping, 'route': route, 'reverse': reverse,
                      'complete_messages': complete, 'printable_messages': printable, 'messages': decoded}
            f.write(json.dumps(record) + '\n')
            counts['settings'] += 1; counts['all_nine_complete'] += complete == 9
            counts['all_nine_printable'] += printable == 9
            rows.append({'setting': ident, 'kind': kind, 'map': ''.join(map(str, mapping)) if mapping else '',
                         'route': route, 'reverse': reverse, 'complete': complete, 'printable': printable,
                         'shortest_consumed': min(consumes), 'total_consumed': sum(consumes)})
            candidates = selected.setdefault(kind, [])
            candidates.append((min(consumes), sum(consumes), -ident, record))
            candidates.sort(key=lambda r: r[:3], reverse=True); del candidates[12:]
            if printable == 9: diagnostics.append(record)
    for kind in selected: diagnostics.extend(x[3] for x in selected[kind])
    save('LITERAL_DIAGNOSTICS.json', diagnostics)
    with (OUT / 'LITERAL_TRIALS.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0]); writer.writeheader(); writer.writerows(rows)
    save('LITERAL_RESULT.json', {'tier': 1, 'status': 'NUMERIC_COMPLETE_READING_PENDING',
      'utc': datetime.now(timezone.utc).isoformat(), 'counts': dict(counts), 'input': pin(eye),
      'diagnostic_records': len(diagnostics), 'diagnostic_message_displays': len(diagnostics)*9,
      'source': pin(Path(__file__)), 'bulk': pin(trials), 'unknown_key_fits': 0, 'gate_credit': 0,
      'limit': 'Literal finite key/route transfer only; all-nine absence not a family exclusion.'})
    print(json.dumps(dict(counts)))


if __name__ == '__main__': main()
