"""Independent saved-witness, rank-span and canonical-LZW checks; no raw input."""
from collections import Counter, deque
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def read(rel):
    return json.loads((ROOT / rel).read_bytes())


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rank_span_controls():
    cases = states = 0
    for n in range(2, 6):
        for k in range(n):
            for mask in range(1, 1 << n):
                selected = [i for i in range(n) if mask >> i & 1]
                start = tuple(range(n))
                visited, queue, emitted = {start}, deque([start]), set()
                while queue:
                    deck = queue.popleft()
                    for r in selected:
                        nxt = list(deck)
                        c = nxt.pop(r)
                        emitted.add(c)
                        nxt.insert(k, c)
                        nxt = tuple(nxt)
                        if nxt not in visited:
                            visited.add(nxt)
                            queue.append(nxt)
                envelope = set(range(min(selected + [k]), max(selected + [k]) + 1))
                assert emitted == envelope
                cases += 1
                states += len(visited)
    return {'cases': cases, 'reachable_states': states,
            'theorem': 'Positions outside the interval spanning k and every selectable rank never move or emit. Repeatedly selecting an extreme rank cycles its interval with k, so every initial card inside the interval is reachable. Common reset preserves the same unreachable labels.',
            'consequence': 'For an interior insertion depth and all N labels observed under one reset deck, the selectable rank set must contain 0 and N-1. This does not imply either rank appears at a repeated-output event.'}


def encode(text):
    table = {'0': 0, '1': 1}
    result, pending = [], ''
    for ch in text:
        if pending + ch in table:
            pending += ch
        else:
            result.append(table[pending])
            table[pending + ch] = len(table)
            pending = ch
    if pending:
        result.append(table[pending])
    return result


def decode_and_novel(codes):
    table, words, novel = ['0', '1'], [], True
    previous = ''
    for code in codes:
        if code < len(table):
            current = table[code]
        else:
            assert code == len(table) and previous
            current = previous + previous[0]
        if previous:
            extension = previous + current[0]
            novel = novel and extension not in table
            table.append(extension)
        words.append(current)
        previous = current
    return ''.join(words), novel


def canonical_controls():
    total = valid = 0
    for length in range(1, 7):
        for codes in itertools.product(*(range(t + 2) for t in range(length))):
            text, novel = decode_and_novel(codes)
            same = encode(text) == list(codes)
            assert same == novel
            total += 1
            valid += int(same)
    assert total == 5912 and valid == 1510
    text, novel = decode_and_novel([0, 1, 0, 3])
    assert text == '01010' and not novel and encode(text) == [0, 1, 2, 0]
    return {'available_streams': total, 'novel_and_canonical': valid, 'agreements': total}


def color_certificates():
    graphs = read('results/fixed_insertion_rank_graph_v3/controls.json')
    certs = read('results/insertion_joint_gate_v1/RESULT.json')['controls']
    colors, edges = [], 0
    for graph, cert in zip(graphs, certs):
        assert graph['seed'] == cert['seed']
        assignment = cert['coloring_certificate']
        assert len(assignment) == len(graph['vertices'])
        for edge in graph['edge_certificates']:
            assert assignment[edge['u']] != assignment[edge['v']]
            edges += 1
        count = len(set(assignment))
        assert count == cert['dsatur_color_count'] <= 13
        colors.append(count)
    assert len(colors) == 12 and edges == 53624
    return {'color_counts': colors, 'edges_checked': edges, 'scope': 'Every saved graph admits at most13 colors; not a physical-side assignment.'}


def selected_rank_audit(folder, control_name):
    controls = read(folder + '/' + control_name)
    records = []
    for index, c in enumerate(controls):
        chosen = read(folder + f'/case_{index:02d}_search.json')
        bits = chosen['side_bits']
        assert len(bits) == 82 and sum(bits) == 41 and set(bits) <= {0, 1}
        assert len(c['ciphers']) == 8 and sum(map(len, c['ciphers'])) == 914
        pivot = c['ciphers'][0][0]
        assert all(seq[0] == pivot for seq in c['ciphers'])
        labels = [x for x in range(83) if x != pivot]
        post = [x for x, b in zip(labels, bits) if b] + [pivot] + [x for x, b in zip(labels, bits) if not b]
        literal_events = []
        correct = mirrored = 0
        positive = c['kind'] == 'positive'
        for bi, seq in enumerate(c['ciphers']):
            deck = post[:]
            seen = {seq[0]}
            for t in range(1, len(seq)):
                label = seq[t]
                r = deck.index(label)
                if label in seen:
                    literal_events.append(r)
                    if positive:
                        truth = c['key'][c['bodies'][bi][t]]
                        correct += int(r == truth)
                        mirrored += int(82 - r == truth)
                deck.pop(r)
                deck.insert(41, label)
                seen.add(label)
        raw = (ROOT / folder / f'case_{index:02d}.txt').read_text().splitlines()
        n, k, row_count = map(int, raw[0].split())
        assert (n, k) == (83, 41) and row_count == len(raw) - 1
        values = []
        for line in raw[1:]:
            row = list(map(int, line.split()))
            assert len(row) == 82
            dot = sum(a * (2 * b - 1) for a, b in zip(row, bits))
            assert dot % 2 == 0 and -82 <= dot <= 82
            values.append((82 + dot) // 2)
        assert set(values) == set(literal_events)
        assert len(set(values)) == chosen['best_support']
        count = Counter(values)
        outside = len(values) - sum(sorted(count.values(), reverse=True)[:c['m']])
        coverage = len(set(v for seq in c['ciphers'] for v in seq))
        record = {'index': index, 'kind': c['kind'], 'inventory': c['m'], 'observed_labels': coverage,
                  'support': len(count), 'uncovered_deduplicated_rows': outside, 'eligible_events': len(literal_events)}
        if positive:
            for seq, plain in zip(c['ciphers'], c['bodies']):
                deck = c['deck'][:]
                for observed, ch in zip(seq, plain):
                    r = c['key'][ch]
                    assert deck[r] == observed
                    deck.insert(41, deck.pop(r))
            ranks = list(c['key'].values())
            assert coverage <= max(ranks + [41]) - min(ranks + [41]) + 1
            exact = max(correct, mirrored) == len(literal_events)
            record.update({'correct_event_ranks_up_to_global_mirror': max(correct, mirrored),
                           'exact_event_ranks': exact, 'key_min': min(ranks), 'key_max': max(ranks)})
        records.append(record)
    return records


def main():
    inputs = ['results/fixed_insertion_rank_graph_v3/controls.json', 'results/insertion_joint_gate_v1/RESULT.json',
              'results/insertion_prospective_side_v1/MENU.json', 'results/insertion_prospective_side_v1/SELECTIONS.json',
              'results/insertion_fullcoverage_side_v1/CONTROLS.json', 'results/insertion_fullcoverage_side_v1/SELECTIONS.json']
    for folder, count in [('insertion_prospective_side_v1', 12), ('insertion_fullcoverage_side_v1', 6)]:
        for i in range(count):
            inputs += [f'results/{folder}/case_{i:02d}.txt', f'results/{folder}/case_{i:02d}_search.json']
    pins = {p: sha(ROOT / p) for p in inputs}
    pins['verifier_source'] = sha(Path(__file__))
    save('STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(), 'pins': pins,
        'scope': 'Saved synthetic inputs only. Exact rank-span reachability N2..5, all5912 small available LZW streams, graph color certificates, and scalar repeated-rank witness replay. No raw or actual input.'})
    save('EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat(), 'pins': pins})
    result = {'status': 'PASS', 'rank_span': rank_span_controls(), 'canonical_lzw': canonical_controls(),
              'graph_coloring': color_certificates(),
              'prospective_side': selected_rank_audit('results/insertion_prospective_side_v1', 'MENU.json'),
              'endpoint_key_side': selected_rank_audit('results/insertion_fullcoverage_side_v1', 'CONTROLS.json')}
    save('VERIFICATION.json', result)
    print(json.dumps({'status': 'PASS', 'span_cases': result['rank_span']['cases'],
                      'lzw_cases': result['canonical_lzw']['agreements'],
                      'graph_edges': result['graph_coloring']['edges_checked'],
                      'prospective_exact': sum(r.get('exact_event_ranks', False) for r in result['prospective_side']),
                      'endpoint_exact': sum(r.get('exact_event_ranks', False) for r in result['endpoint_key_side'])}))


if __name__ == '__main__':
    main()
