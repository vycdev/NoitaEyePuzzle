"""A74 Tier1: experimental fixed quinary 3/5/25-leaf straddling board.

python scripts/tier1_straddling.py --nulls 199 --seed 202610100074
Generated native scorer and prepared inputs remain in ignored generated/.
"""
import argparse
import ast
from collections import Counter
from fractions import Fraction
import hashlib
import heapq
import itertools
import json
import math
from pathlib import Path
import random
import shutil
import subprocess
import time
import unicodedata

WORK = Path(__file__).resolve().parents[1]
ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT = WORK / 'results/tier1_straddling_20261010'
ALPHABET = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'
PAD, UNKNOWN, NTOKENS = 30, 31, 32
FRAMINGS = ('full_message', 'full_physical_rows', 'body16_message', 'body16_physical_rows')
CORPORA = {
    'English Kalevala': 'data/reference_texts/kalevala_english_pg5186.txt',
    'Finnish Kalevala': 'data/reference_texts/kalevala_finnish_pg7000.txt',
}
ROOT_INPUTS = ('notes/IDEAS.md', 'data/research-map.json', 'REPORT.md', 'notes/SOURCES.md',
               'scripts/tier1_quinary_huffman.py', 'results/tier1_quinary_huffman_20261010/RESULT.json',
               'scripts/tier1_music.py', 'scripts/tier1_themes.py',
               'data/derived/messages.json', *CORPORA.values())
CODE_SLOTS = [(d,) for d in range(3)] + [(3, d) for d in range(5)] + [(4, d, e) for d in range(5) for e in range(5)]

NATIVE_SOURCE = r'''
#include <algorithm>
#include <array>
#include <bitset>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <vector>
using namespace std;
struct Frame { int message; vector<array<int,2>> slots; };
struct Tree { vector<array<int,5>> rows; };
int main(int argc, char** argv) {
  if (argc != 3) return 2;
  ifstream in(argv[1]); ofstream out(argv[2]);
  if (!in || !out) return 3;
  int nmsg, ntree, ngroup, nset; in >> nmsg >> ntree >> ngroup >> nset;
  array<array<array<double,32>,32>,2> matrix{};
  for (auto& m: matrix) for (auto& row:m) for (double& v:row) in >> v;
  vector<Tree> trees(ntree);
  for (auto& t:trees) {
    int states; in >> states; t.rows.resize(states);
    for (auto& row:t.rows) for (int& v:row) in >> v;
  }
  vector<vector<Frame>> groups(ngroup);
  for (auto& group:groups) {
    int nframe; in >> nframe; group.resize(nframe);
    for (auto& f:group) {
      int length; in >> f.message >> length; f.slots.resize(length);
      for (auto& slot:f.slots) in >> slot[0] >> slot[1];
    }
  }
  if (!in) return 4;
  out << setprecision(17);
  for (int trial=0;trial<nset;++trial) {
    array<array<int,3>,83> digits{};
    for (auto& row:digits) { int label; in >> label; row={label/25,label/5%5,label%5}; }
    if (!in) return 5;
    double best=max(matrix[0][31][31],matrix[1][31][31]);
    int bt=-1,bg=-1,br=-1,bl=-1,eligible=0;
    for (int ti=0;ti<ntree;++ti) for (int gi=0;gi<ngroup;++gi) for (int reverse=0;reverse<2;++reverse) {
      array<array<int,32>,32> edges{};
      vector<int> letters(nmsg,0); bitset<30> distinct;
      long long pairs=0;
      auto add=[&](int previous,int token){ ++edges[previous][token]; ++pairs; };
      for (const auto& f:groups[gi]) {
        int state=0,previous=0;
        for (size_t j=0;j<f.slots.size();++j) {
          auto slot=f.slots[reverse?f.slots.size()-1-j:j];
          int target=trees[ti].rows[state][digits[slot[0]][slot[1]]];
          if (target<0) {
            int symbol=-target-1, token=symbol<30?symbol:30;
            add(previous,token); previous=token; state=0;
            if (token>0 && token<30) { ++letters[f.message]; distinct.set(token); }
          } else state=target;
        }
        if (state || f.slots.empty()) { add(previous,31); previous=31; }
        add(previous,0);
      }
      if (!pairs || distinct.count()<2 || any_of(letters.begin(),letters.end(),[](int n){return n<2;})) continue;
      ++eligible;
      for (int language=0;language<2;++language) {
        long double total=0;
        for (int a=0;a<32;++a) for (int b=0;b<32;++b) if (edges[a][b]) total+=(long double)edges[a][b]*matrix[language][a][b];
        double score=(double)(total/pairs);
        if (bt<0 || score>best) { best=score;bt=ti;bg=gi;br=reverse;bl=language; }
      }
    }
    out << trial << ' ' << best << ' ' << bt << ' ' << bg << ' ' << br << ' ' << bl << ' ' << eligible << '\n';
    if (trial && trial%20==0) { cerr << "null " << trial << '/' << nset-1 << '\n'; }
  }
  return 0;
}
'''


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    result = {'path': str(path.resolve()), 'bytes': len(data), 'sha256': sha(data)}
    try:
        normalized = data.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n').encode('utf-8')
        result['normalized_utf8_lf_sha256'] = sha(normalized)
    except UnicodeDecodeError:
        pass
    return result


def write_json(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def guarded_function(path, name, namespace):
    source = path.read_text('utf-8-sig')
    selected = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(selected) == 1 and not selected[0].decorator_list
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal))
                   for n in ast.walk(selected[0]))
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), namespace)
    segment = ast.get_source_segment(source, selected[0]).replace('\r\n', '\n').replace('\r', '\n')
    return namespace[name], {'path': str(path.resolve()), 'function': name,
                            'normalized_function_source_sha256': sha(segment.encode('utf-8')),
                            'scope': 'Only this FunctionDef; no module imports/main or other experiment execution.'}


def fixed_tree(order):
    assert len(order) == 30 and set(order) == set(ALPHABET)
    symbols = [ALPHABET.index(c) for c in order] + [30, 31, 32]
    codes = dict(zip(symbols, CODE_SLOTS))
    trie = {}
    for symbol, code in codes.items():
        node = trie
        for digit in code[:-1]:
            node = node.setdefault(digit, {})
        assert code[-1] not in node
        node[code[-1]] = symbol
    transitions = []
    def walk(node):
        state = len(transitions)
        transitions.append(None)
        assert set(node) == set(range(5))
        transitions[state] = [walk(node[d]) if isinstance(node[d], dict) else -node[d] - 1 for d in range(5)]
        return state
    assert walk(trie) == 0 and len(transitions) == 8
    return {'order': order, 'codes': codes, 'transitions': transitions}


def prepared_boards(boards):
    return [{'board': name, 'orientation_to_branch': permutation,
             'transitions': [[row[permutation[d]] for d in range(5)] for row in board['transitions']]}
            for name, board in boards.items() for permutation in itertools.permutations(range(5))]


def encode_symbols(symbols, codes, permutation):
    inverse = [permutation.index(d) for d in range(5)]
    return [inverse[d] for symbol in symbols for d in codes[symbol]]


def decode(sequence, transitions):
    state, pending, tokens = 0, 0, []
    counts = Counter(input_cells=len(sequence))
    for digit in sequence:
        target = transitions[state][digit]
        pending += 1
        if target < 0:
            symbol = -target - 1
            token = symbol if symbol < 30 else PAD
            tokens.append(token)
            counts['complete_leaf_cells'] += pending
            counts['complete_leaves'] += 1
            counts['SPACE' if token == 0 else 'LETTER' if token < 30 else 'INVALID_PAD'] += 1
            state, pending = 0, 0
        else:
            state = target
    if state:
        tokens.append(UNKNOWN)
        counts['UNKNOWN_TAIL'] += 1
        counts['unmatched_tail_cells'] += pending
    if not tokens:
        assert not sequence
        tokens.append(UNKNOWN)
        counts['UNKNOWN_EMPTY_FRAME'] += 1
    counts['output_slots'] = len(tokens)
    assert counts['complete_leaf_cells'] + counts['unmatched_tail_cells'] == len(sequence)
    return tokens, counts


def frame_edges(tokens):
    bounded = [0] + tokens + [0]
    return Counter(zip(bounded, bounded[1:]))


def input_plans(messages):
    groups = {name: [] for name in FRAMINGS}
    metadata = []
    for name, message in messages.items():
        for trim, prefix in ((0, 'full'), (16, 'body16')):
            rows = [[None] * len(row) for row in message['rows']]
            canonical = []
            for j, trigram in enumerate(message['trigrams']):
                if j < trim:
                    continue
                for pos, (r, c) in enumerate(trigram['coordinates']):
                    slot = (trigram['value'], pos)
                    assert rows[r][c] is None
                    rows[r][c] = slot
                    canonical.append(slot)
            groups[prefix + '_message'].append({'message': name, 'part': 0, 'row': None, 'slots': canonical})
            physical = []
            for r, row in enumerate(rows):
                current = []
                for slot in row + [None]:
                    if slot is None:
                        if current:
                            physical.append({'message': name, 'part': len(physical), 'row': r, 'slots': current})
                            current = []
                    else:
                        current.append(slot)
            if not physical:
                physical.append({'message': name, 'part': 0, 'row': None, 'slots': []})
            groups[prefix + '_physical_rows'].extend(physical)
            assert sum(len(f['slots']) for f in physical) == len(canonical)
            metadata.append({'message': name, 'trim': trim, 'canonical_cells': len(canonical),
                             'physical_frames': len(physical), 'physical_fragment_lengths': [len(f['slots']) for f in physical]})
    return groups, metadata


def input_frames(plans, permutation):
    assert sorted(permutation) == list(range(83))
    mapped = [(v // 25, v // 5 % 5, v % 5) for v in permutation]
    return {kind: [{**frame, 'sequence': tuple(mapped[v][pos] for v, pos in frame['slots'])} for frame in frames]
            for kind, frames in plans.items()}


def reference_case(frames, decoder, matrices, names, reverse, retain=False):
    edges, counts, by_message, distinct, samples = Counter(), Counter(), {n: Counter() for n in names}, set(), []
    for frame in frames:
        sequence = frame['sequence'][::-1] if reverse else frame['sequence']
        tokens, diagnostic = decode(sequence, decoder['transitions'])
        edges.update(frame_edges(tokens))
        counts.update(diagnostic)
        by_message[frame['message']].update(diagnostic)
        distinct.update(t for t in tokens if 0 < t < 30)
        if retain:
            samples.append({'message': frame['message'], 'part': frame['part'], 'row': frame['row'],
                            'cells': len(sequence), 'slots': len(tokens),
                            'first80_slots': ''.join(ALPHABET[t] if t < 30 else '?' for t in tokens[:80])})
    denominator = sum(edges.values())
    eligible = len(distinct) >= 2 and all(c['LETTER'] >= 2 for c in by_message.values()) and denominator > 0
    scores = [math.fsum(c * matrix[a][b] for (a, b), c in edges.items()) / denominator for matrix in matrices]
    detail = {'diagnostic': dict(counts), 'message_diagnostic': {n: dict(c) for n, c in by_message.items()},
              'score_units_with_virtual_spaces': denominator,
              'invalid_or_tail_floor_units': sum(c for (a, b), c in edges.items() if a >= 30 or b >= 30),
              'floor_score_units_by_model': [sum(c for (a, b), c in edges.items() if matrix[a][b] == matrix[UNKNOWN][UNKNOWN]) for matrix in matrices],
              'distinct_letters': len(distinct), 'samples': samples}
    return eligible, scores, detail


def reference_evaluate(groups, prepared, matrices, names):
    best = {'score': max(m[UNKNOWN][UNKNOWN] for m in matrices), 'tree': -1, 'group': -1, 'reverse': -1, 'language': -1}
    eligible_count = 0
    for tree, decoder in enumerate(prepared):
        for group, frames in enumerate(groups.values()):
            for reverse in (False, True):
                eligible, scores, _ = reference_case(frames, decoder, matrices, names, reverse)
                if not eligible:
                    continue
                eligible_count += 1
                for language, score in enumerate(scores):
                    if best['tree'] < 0 or score > best['score']:
                        best = {'score': score, 'tree': tree, 'group': group, 'reverse': int(reverse), 'language': language}
    best['eligible_readings'] = eligible_count
    return best


def native_input(path, plans, prepared, matrices, names, permutations):
    with path.open('x', encoding='ascii', newline='\n') as handle:
        handle.write(f'{len(names)} {len(prepared)} {len(plans)} {len(permutations)}\n')
        for matrix in matrices:
            for row in matrix:
                handle.write(' '.join(format(v, '.17g') for v in row) + '\n')
        for decoder in prepared:
            handle.write(str(len(decoder['transitions'])) + '\n')
            for row in decoder['transitions']:
                handle.write(' '.join(map(str, row)) + '\n')
        for frames in plans.values():
            handle.write(str(len(frames)) + '\n')
            for frame in frames:
                handle.write(f"{names.index(frame['message'])} {len(frame['slots'])}\n")
                handle.write(' '.join(f'{v} {pos}' for v, pos in frame['slots']) + '\n')
        for permutation in permutations:
            handle.write(' '.join(map(str, permutation)) + '\n')


def read_native(path):
    records = []
    for expected, line in enumerate(path.read_text('ascii').splitlines()):
        trial, score, tree, group, reverse, language, eligible = line.split()
        assert int(trial) == expected
        records.append({'score': float(score), 'tree': int(tree), 'group': int(group),
                        'reverse': int(reverse), 'language': int(language), 'eligible_readings': int(eligible)})
    return records


def verify_packet(packet):
    assert packet['orientation_labels'] == ['center', 'up', 'right', 'down', 'left']
    assert len(packet['messages']) == 9
    for message in packet['messages'].values():
        seen = set()
        for j, trigram in enumerate(message['trigrams']):
            value = trigram['value']
            assert 0 <= value < 83 and message['values'][j] == value and trigram['index'] == j
            digits = [value // 25, value // 5 % 5, value % 5]
            assert trigram['digits'] == digits and len(trigram['coordinates']) == 3
            for (r, c), digit in zip(trigram['coordinates'], digits):
                assert (r, c) not in seen and message['rows'][r][c] == digit
                seen.add((r, c))
        assert len(seen) == sum(map(len, message['rows']))
        assert not any(a == b for a, b in zip(message['values'], message['values'][1:]))


def implementation_checks(boards, prepared, matrices, streams, generated, executable):
    assert Counter(map(len, CODE_SLOTS)) == {1: 3, 2: 5, 3: 25}
    assert sum(Fraction(1, 5 ** len(c)) for c in CODE_SLOTS) == 1
    assert all(not (len(a) <= len(b) and b[:len(a)] == a) for i, a in enumerate(CODE_SLOTS) for j, b in enumerate(CODE_SLOTS) if i != j)
    roundtrips = 0
    for decoder in prepared:
        codes = boards[decoder['board']]['codes']
        sequence = encode_symbols(list(range(30)), codes, decoder['orientation_to_branch'])
        tokens, counts = decode(sequence, decoder['transitions'])
        assert tokens == list(range(30)) and counts['unmatched_tail_cells'] == 0
        for symbol in (30, 31, 32):
            tokens, counts = decode(encode_symbols([symbol], codes, decoder['orientation_to_branch']), decoder['transitions'])
            assert tokens == [PAD] and counts['INVALID_PAD'] == 1
        for symbol in (codes.keys()):
            sequence = encode_symbols([symbol], codes, decoder['orientation_to_branch'])
            for length in range(1, len(sequence)):
                tokens, counts = decode(sequence[:length], decoder['transitions'])
                assert tokens == [UNKNOWN] and counts['unmatched_tail_cells'] == length
        roundtrips += 1
    assert decode((), prepared[0]['transitions'])[0] == [UNKNOWN]
    assert frame_edges([UNKNOWN]) == {(0, UNKNOWN): 1, (UNKNOWN, 0): 1}
    assert frame_edges([PAD]) == {(0, PAD): 1, (PAD, 0): 1}
    assert frame_edges([1, UNKNOWN, 2]) == {(0, 1): 1, (1, UNKNOWN): 1, (UNKNOWN, 2): 1, (2, 0): 1}
    # Synthetic packet only: ragged rows and copied16-label headers.
    messages = {}
    for name, values in (('synthetic_a', list(range(20))),
                         ('synthetic_b', list(range(16)) + [20, 21, 20, 22])):
        flat = [d for v in values for d in (v // 25, v // 5 % 5, v % 5)]
        rows, start = [], 0
        for length in (11, 17, 32):
            rows.append(flat[start:start + length]); start += length
        coords = [(r, c) for r, row in enumerate(rows) for c in range(len(row))]
        trigrams = [{'value': v, 'coordinates': coords[3 * j:3 * j + 3]} for j, v in enumerate(values)]
        messages[name] = {'rows': rows, 'values': values, 'trigrams': trigrams}
    plans, _ = input_plans(messages)
    permutations = [list(range(83)), [(17 * i + 11) % 83 for i in range(83)]]
    names = tuple(messages)
    for permutation in permutations:
        groups = input_frames(plans, permutation)
        for name, message in messages.items():
            canonical = streams({name: message}, permutation)['canonical_digits'][0]
            frame = next(f for f in groups['body16_message'] if f['message'] == name)
            assert canonical == ''.join(map(str, frame['sequence']))
            want_physical = streams({name: message}, permutation)['physical_rows']
            got_physical = [''.join(map(str, f['sequence'])) for f in groups['body16_physical_rows'] if f['message'] == name]
            assert got_physical == want_physical
            for kind, frames in groups.items():
                assert sum(len(f['sequence']) for f in frames if f['message'] == name) == (60 if kind.startswith('full') else 12)
        a, b = [tuple(permutation[v] for v in m['values']) for m in messages.values()]
        assert a[:16] == b[:16] and not any(x == y for seq in (a, b) for x, y in zip(seq, seq[1:]))
        original = messages['synthetic_b']['values']
        assert all((original[i] == original[j]) == (b[i] == b[j]) for i in range(20) for j in range(20))
    # Entire360-decoder menu agrees between independent Python and native fixture evaluators.
    fixture_input, fixture_output = generated / 'FIXTURE_INPUT.txt', generated / 'FIXTURE_OUTPUT.txt'
    native_input(fixture_input, plans, prepared, matrices, names, permutations)
    subprocess.run([str(executable), str(fixture_input), str(fixture_output)], check=True)
    native = read_native(fixture_output)
    for permutation, result in zip(permutations, native):
        reference = reference_evaluate(input_frames(plans, permutation), prepared, matrices, names)
        assert abs(result['score'] - reference['score']) < 1e-10
        assert result['eligible_readings'] == reference['eligible_readings']
    # Short/empty-only fixture remains ineligible; exact floor rather than disappearing.
    short_plans = {'synthetic_short': [{'message': name, 'part': 0, 'row': None, 'slots': []} for name in names]}
    short_input, short_output = generated / 'SHORT_FIXTURE_INPUT.txt', generated / 'SHORT_FIXTURE_OUTPUT.txt'
    native_input(short_input, short_plans, prepared[:1], matrices, names, permutations[:1])
    subprocess.run([str(executable), str(short_input), str(short_output)], check=True)
    short = read_native(short_output)[0]
    assert short['eligible_readings'] == 0 and short['tree'] == -1
    assert short['score'] == max(m[UNKNOWN][UNKNOWN] for m in matrices)
    return {'33_unique_prefix_free_leaves_Kraft_exact_1_and_histogram': {1: 3, 2: 5, 3: 25},
            'all3_boards_x120_global_branch_map_ALPHABET_roundtrips': roundtrips,
            'all3_PAD_leaves_and_all_proper_code_prefix_tails_retained': True,
            'empty_singleton_invalid_virtual_space_floor_and_context_break_fixtures': True,
            'synthetic_full_body16_canonical_physical_music_equivalence_ragged_masks_and_null_invariants': True,
            'native_vs_independent_Python_entire_menu_x2_synthetic_label_controls': 'maximum difference<1e-10; eligibility identical',
            'native_empty_ineligible_fixture': True, 'performed_before_actual_Eye_evaluation': True}


def generated_manifest(generated):
    # Exact owned artifact names only; no recursive inventory.
    names = ('SCORER.cpp', 'SCORER.exe', 'COMPILER.txt', 'FIXTURE_INPUT.txt', 'FIXTURE_OUTPUT.txt',
             'SHORT_FIXTURE_INPUT.txt', 'SHORT_FIXTURE_OUTPUT.txt', 'ACTUAL_INPUT.txt', 'NATIVE_OUTPUT.txt')
    return [receipt(generated / name) for name in names if (generated / name).is_file()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=202610100074)
    args = parser.parse_args()
    assert args.nulls == 199
    assert not any((OUT / name).exists() for name in ('INPUTS.json', 'RESULT.json')), 'Preserve existing receipts'
    started = time.monotonic()
    ns = {'Counter': Counter, 'math': math, 'unicodedata': unicodedata, 'Path': Path,
          'ALPHABET': ALPHABET, 'N_REAL': 30, 'N_TOKENS': 32, 'heapq': heapq, 'Fraction': Fraction}
    old_model, old_model_receipt = guarded_function(ROOT / 'scripts/tier1_quinary_huffman.py', 'model', ns)
    old_tree, old_tree_receipt = guarded_function(ROOT / 'scripts/tier1_quinary_huffman.py', 'huffman_tree', ns)
    source_models = {name: old_model(ROOT / path) for name, path in CORPORA.items()}
    histograms = {name: dict(sorted(Counter(map(len, old_tree([model['unigrams'][c] for c in ALPHABET])['codes'].values())).items()))
                  for name, model in source_models.items()}
    proposed_histogram = {1: 3, 2: 5, 3: 25}
    inputs = {name: receipt(ROOT / name) for name in ROOT_INPUTS if name != 'data/derived/messages.json'}
    duplicates = [name for name, histogram in histograms.items() if histogram == proposed_histogram]
    OUT.mkdir(parents=True, exist_ok=True)
    if duplicates:
        record = {'tier': 1, 'idea': 'A74', 'exact_input_allowlist': inputs, 'A31_histograms': histograms,
                  'proposed_histogram': proposed_histogram, 'duplicate_trees': duplicates,
                  'unused_allowed_packet': str(ROOT / 'data/derived/messages.json'),
                  'source_script': receipt(Path(__file__)), 'generated_manifest': [],
                  'limits': ['Source-only duplicate preflight; no Eye transformation or null execution.']}
        write_json(OUT / 'INPUTS.json', record)
        write_json(OUT / 'RESULT.json', {**record, 'result': 'UNCLEAR', 'Eye_transformations': 0, 'nulls': 0})
        print(json.dumps({'idea': 'A74', 'result': 'UNCLEAR', 'duplicate_trees': duplicates, 'nulls': 0}))
        return
    scorer_ns = {'Counter': Counter, 'math': math, 'unicodedata': unicodedata}
    model, model_receipt = guarded_function(ROOT / 'scripts/tier1_themes.py', 'model', scorer_ns)
    streams, streams_receipt = guarded_function(ROOT / 'scripts/tier1_music.py', 'streams', scorer_ns)
    language_models = {name: model(ROOT / path) for name, path in CORPORA.items()}
    matrices = []
    for name, (scores, floor) in language_models.items():
        matrix = [[scores[a, b] for b in ALPHABET] + [floor, floor] for a in ALPHABET] + [[floor] * NTOKENS for _ in range(2)]
        assert matrix == source_models[name]['matrix']
        matrices.append(matrix)
    orders = {'literal_ALPHABET': ALPHABET}
    for name, source_model in source_models.items():
        orders[name + '_unigram_order'] = ''.join(sorted(ALPHABET, key=lambda c: (-source_model['unigrams'][c], ALPHABET.index(c))))
    assert len(set(orders.values())) == 3
    boards = {name: fixed_tree(order) for name, order in orders.items()}
    prepared = prepared_boards(boards)
    assert len(prepared) == 360
    generated = OUT / 'generated'
    generated.mkdir(exist_ok=True)
    compiler = shutil.which('clang++')
    assert compiler, 'Installed LLVM compiler required; no automatic download/install'
    compiler_text = subprocess.run([compiler, '--version'], check=True, capture_output=True, text=True).stdout
    (generated / 'COMPILER.txt').write_text(compiler_text, encoding='utf-8', newline='\n')
    (generated / 'SCORER.cpp').write_text(NATIVE_SOURCE, encoding='ascii', newline='\n')
    executable = generated / 'SCORER.exe'
    compile_command = [compiler, '-O3', '-std=c++17', str(generated / 'SCORER.cpp'), '-o', str(executable)]
    subprocess.run(compile_command, check=True)
    checks = implementation_checks(boards, prepared, matrices, streams, generated, executable)
    print('source tree, prefix, PAD/tail, geometry and independent native/Python fixtures passed', flush=True)
    inputs['data/derived/messages.json'] = receipt(ROOT / 'data/derived/messages.json')
    menu = {
        'ALPHABET': ALPHABET, 'real_slots': 30, 'unused_PAD_slots': 3,
        'shape': 'Root0,1,2 single leaves; root3 has five leaves30..34; root4 has five internal children each with five leaves400..444.',
        'leaf_length_histogram': proposed_histogram, 'slot_order': [''.join(map(str, code)) for code in CODE_SLOTS],
        'letter_orders': orders, 'frequency_rule': 'Exact pinned corpus normalization/unigrams from guarded A31 model; descending count, ties ALPHABET order. Thirty real symbols assigned shortest slots first, then length2/3 lexicographic, then three unused PAD leaves.',
        'literal_board': 'One distinct board, not duplicated for source model; both fixed language scorers are evaluated.',
        'branch_maps': 'All120 permutations of0..4 eye digits onto branches0..4, same at every internal state and all messages.',
        'frames': list(FRAMINGS), 'directions': ['forward_each_frame', 'reverse_each_frame'],
        'mapping_readings': 3 * 120 * 4 * 2, 'corpus_models': 2, 'maximum_scored_columns': 3 * 120 * 4 * 2 * 2,
        'header': 'Full keeps all trigrams; body16 suppresses exactly first16 canonical trigram coordinates before framing/reversal.',
        'geometry': 'Canonical message frame concatenates retained trigram digits in canonical order. Physical row frame uses each real row split at suppressed header holes, no joins across rows/gaps/messages; no zero padding. Empty original message yields one empty frame.',
        'parse': 'Start at root every frame; emit literal leaf then reset root. PAD emits invalid floor token. Any final nonroot state emits one UNKNOWN with all pending cell counts. Empty frame emits UNKNOWN. No skip, resynchronization or fitted phases.',
        'boundaries': 'Virtual literal space at start/end of every fixed frame, as A31; no virtual spaces in the actual plaintext/sample tokens. UNKNOWN/PAD rows/columns always corpus floor; invalid/unfinished singleton frames retain two floor units.',
        'eligibility': 'At least2 decoded modeled letters (excluding space/PAD/UNKNOWN) in every original message pooled across physical fragments; at least2 distinct valid letters globally; positive denominator.',
        'primary': 'Whole-menu maximum unchanged S07 add-one joint-bigram mean including fixed virtual boundaries; both English/Finnish scorers for every board. Parseability/valid density are diagnostic only.',
        'all_ineligible': 'Actual UNCLEAR; null gets best of the two corpus floor values.',
        'decision': '199 common83-label reconstructions with the same entire menu, add-one p<=.01 SIGNAL; null score>=observed-1e-12 counts as an exceedance for conservative floating ties.',
        'post_evaluation_extensions': 'None; no additional boards/alphabet keys, fitted source weights, per-node/per-message maps, framing/scorer refinements or metric selection.',
    }
    record = {
        'tier': 1, 'idea': 'A74', 'hypothesis': 'A fixed quinary straddling board gives three frequent characters one digit, five two digits, and the remainder three digits.',
        'owned_paths': [str(Path(__file__).resolve()), str(OUT / 'INPUTS.json'), str(OUT / 'RESULT.json'), str(generated)],
        'exact_input_allowlist': inputs, 'guarded_helpers': [old_model_receipt, old_tree_receipt, model_receipt, streams_receipt],
        'duplicate_scope': {'A31_leaf_length_histograms': histograms, 'proposed_leaf_length_histogram': proposed_histogram,
                            'same_histogram_trees': duplicates, 'new_rule': 'Neither exact A31 corpus-trained Huffman tree has the proposed3/5/25 depth shape. A different alphabet guess alone was not used to establish distinction.',
                            'ledger_map_REPORT_SOURCES': 'Exact named files searched before implementation; no matching straddling-board test found.',
                            'A31_payload_limit': 'Only exact A31 script FunctionDefs/model/tree and its RESULT read; no A31 generated CODEBOOKS/NULL or other result payloads accessed.'},
        'menu': menu,
        'board_codewords': {name: [{'symbol': ALPHABET[s] if s < 30 else f'<PAD{s - 30}>', 'code': ''.join(map(str, c))}
                                  for s, c in board['codes'].items()] for name, board in boards.items()},
        'source_frequencies': {name: {c: source_model['unigrams'][c] for c in ALPHABET} for name, source_model in source_models.items()},
        'null': {'count': args.nulls, 'seed': args.seed,
                 'definition': 'Uniform common permutation of labels0..82, shared in all nine messages. Expand relabeled trigram digits at original coordinate ownership; same full/body16 masks, all4 fixed framings/directions,360 decoders and both language models.',
                 'preserves': ['message/physical row lengths and coordinate geometry', 'all label equality/shared header equality',
                               'absence of adjacent label repeats', 'exact header masks/frame resets/unknown-cell rules'],
                 'does_not_preserve': 'Original marginal eye orientations.'},
        'implementation_fixtures': checks,
        'limits': ['All-nine already exposed input; no blind holdout, recovery, independent prediction/review or cipher-family exclusion.',
                   'The3/5/25 shape and letter-slot conventions are supplied experimental choices, not historical or authored Noita source instructions.',
                   'Prefix-tree validity is mostly guaranteed by the board and is not a language lead; PAD/tail penalties remain in the primary score.',
                   'Fixed corpus source orders reuse the same English/Finnish corpora that score language; synthetic roundtrips check implementation, not generalization.',
                   'Full-header readings and physical frame boundaries are included in the corrected menu; common-label controls preserve copied headers.',
                   'The screen distinguishes tree shape and compares label controls; it does not rerun A31 or claim a paired performance improvement over its different menu.',
                   'No unused leaves reassigned after evaluation and no discarded tails, empty frames, PAD leaves or short frames.'],
        'source_script': receipt(Path(__file__)), 'pre_Eye_generated_manifest': generated_manifest(generated),
        'dependencies': 'Python standard library plus installed clang++ LLVM; generated own C++ scorer only, no third-party code execution/download.',
        'native_compile_argv': compile_command, 'compiler_version': compiler_text,
        'regenerate': f'python scripts/tier1_straddling.py --nulls {args.nulls} --seed {args.seed}',
        'regeneration_limit': 'Use a fresh result destination/checkout with no existing owned compact receipts; script preserves prior receipts and never deletes artifacts.',
    }
    write_json(OUT / 'INPUTS.json', record)
    # No actual packet opened until distinct-tree preflight, all source orders and fixtures are complete.
    packet = json.loads((ROOT / 'data/derived/messages.json').read_text('utf-8-sig'))
    verify_packet(packet)
    messages = packet['messages']
    names = tuple(messages)
    plans, metadata = input_plans(messages)
    rng, permutations = random.Random(args.seed), [list(range(83))]
    for _ in range(args.nulls):
        permutation = list(range(83)); rng.shuffle(permutation); permutations.append(permutation)
    actual_input, actual_output = generated / 'ACTUAL_INPUT.txt', generated / 'NATIVE_OUTPUT.txt'
    native_input(actual_input, plans, prepared, matrices, names, permutations)
    subprocess.run([str(executable), str(actual_input), str(actual_output)], check=True)
    native_results = read_native(actual_output)
    assert len(native_results) == args.nulls + 1
    observed, nulls = native_results[0], native_results[1:]
    actual = dict(observed)
    if observed['tree'] >= 0:
        decoder = prepared[observed['tree']]
        framing = list(plans)[observed['group']]
        eligible, scores, detail = reference_case(input_frames(plans, permutations[0])[framing], decoder, matrices, names, bool(observed['reverse']), retain=True)
        assert eligible and abs(scores[observed['language']] - observed['score']) < 1e-10
        actual.update(detail)
        actual['floor_score_units'] = detail['floor_score_units_by_model'][observed['language']]
        actual['setting'] = {'board': decoder['board'], 'orientation_to_branch': list(decoder['orientation_to_branch']),
                             'framing': framing, 'reverse_each_frame': bool(observed['reverse']), 'corpus': list(language_models)[observed['language']]}
        actual['independent_Python_selected_score'] = scores[observed['language']]
    values = [r['score'] for r in nulls]
    exceed = sum(value >= observed['score'] - 1e-12 for value in values)
    p_value = (exceed + 1) / (args.nulls + 1)
    result = {
        'tier': 1, 'idea': 'A74', 'result': 'UNCLEAR' if not observed['eligible_readings'] else 'SIGNAL' if p_value <= .01 else 'NOTHING',
        'best_score': observed['score'], 'exceedances': exceed, 'nulls': args.nulls, 'p_add_one': p_value,
        'seed': args.seed, 'null_min': min(values), 'null_max': max(values), 'null_mean': math.fsum(values) / len(values),
        'all_ineligible_nulls': sum(r['eligible_readings'] == 0 for r in nulls),
        'actual': actual, 'null_menu_maxima': nulls, 'menu': menu, 'framing_metadata': metadata,
        'coverage': {'original_messages': len(messages), 'full_cells': sum(3 * len(m['values']) for m in messages.values()),
                     'body16_cells': sum(3 * (len(m['values']) - 16) for m in messages.values()),
                     'frame_counts': {kind: len(frames) for kind, frames in plans.items()}},
        'duplicate_scope': record['duplicate_scope'], 'null_definition': record['null'],
        'input_receipt_sha256': sha((OUT / 'INPUTS.json').read_bytes()), 'source_script': record['source_script'],
        'implementation_fixtures': checks, 'limits': record['limits'], 'generated_manifest': generated_manifest(generated),
        'dependencies': record['dependencies'], 'native_compile_argv': compile_command,
        'regenerate': record['regenerate'], 'regeneration_limit': record['regeneration_limit'], 'elapsed_seconds': time.monotonic() - started,
    }
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({key: result[key] for key in ('idea', 'result', 'best_score', 'exceedances', 'nulls', 'p_add_one', 'elapsed_seconds')}, ensure_ascii=True), flush=True)


if __name__ == '__main__':
    main()
