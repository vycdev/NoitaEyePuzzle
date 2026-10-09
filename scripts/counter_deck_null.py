"""Frozen synthetic conditional comparison for first-return trie framing."""
import argparse
import hashlib
import json
import math
import random
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / 'results/counter_deck_null_v1'
HEADER = (11, 14, 14, 10, 7, 4, 17, 4)


def encode_ring(plaintext, key):
    # Equivalent to swap(82,p) followed by pulling positions0..80 left by1.
    ring = list(key[:81])
    spare, held, offset = key[81], key[82], 0
    output = []
    for a in plaintext:
        if a == 26:
            c, spare = spare, held
        else:
            j = (offset+a) % 81
            c, ring[j] = ring[j], held
        held = c
        offset = (offset+1) % 81
        output.append(c)
    return output


def draw_records(seed, encoder=encode_ring):
    key = list(range(83))
    random.Random(seed).shuffle(key)
    source = random.Random(seed+1000000)
    records = []
    for _ in range(9):
        n = source.randrange(80,141)
        plain = list(HEADER)+[source.randrange(27) for _ in range(n-len(HEADER))]
        records.append(encoder(plain,key))
    return records


def trie_rows(records):
    children = [{}]
    total = 0
    rows = []
    for record in records:
        node = 0
        for c in record:
            nxt = children[node].get(c)
            if nxt is None:
                nxt = len(children)
                children[node][c] = nxt
                children.append({})
                total += c
            node = nxt
        rows.append([len(children)-1,total % 101])
    # No stopping or suppression of records, even after an earlier zero.
    assert len(rows) == 9
    return rows


def controls(seeds):
    from counter_deck_framing import encode_record
    from counter_deck_prefix_prediction import residues
    events = 0
    for seed in seeds:
        fast = draw_records(seed)
        slow = draw_records(seed,encode_record)
        assert fast == slow
        assert all(all(a != b for a,b in zip(r,r[1:])) for r in fast)
        got = trie_rows(fast)
        expected = residues([(str(i),r) for i,r in enumerate(slow)])
        assert got == [[r['trie_edges'],r['residue']] for r in expected]
        events += sum(map(len,fast))
    # Artificial earlier return: the no-counter collector still returns9 rows.
    assert [x[1] for x in trie_rows([[1,100]]+[[2]]*8)] == [0]+[2]*8
    return {'seeds':len(seeds),'records':len(seeds)*9,'events':events,
            'exact_reference_encoder_and_prefix_set_agree':True,
            'continues_after_earlier_zero':True}


def wilson(successes, count):
    if not count:
        return None
    z = 1.959963984540054
    phat = successes/count
    divisor = 1+z*z/count
    centre = (phat+z*z/(2*count))/divisor
    half = z*math.sqrt(phat*(1-phat)/count+z*z/(4*count*count))/divisor
    return [max(0.0,centre-half),min(1.0,centre+half)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    protocol_bytes = (DIRECTORY/'PROTOCOL.json').read_bytes()
    protocol = json.loads(protocol_bytes)
    for name, digest in protocol['frozen_files'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    if args.output.exists():
        raise FileExistsError(args.output)
    started = time.monotonic()
    checked = controls(protocol['control_seeds'])
    completed = terminal = first_return = 0
    first_zero_histogram = [0]*9
    endpoint_rows = []
    digest = hashlib.sha256()
    for index in range(protocol['trials']):
        rows = trie_rows(draw_records(protocol['base_seed']+index))
        digest.update((json.dumps(rows,separators=(',',':'))+'\n').encode())
        completed += 1
        values = [r[1] for r in rows]
        if values[-1] == 0:
            terminal += 1
            first_zero = next(i for i,v in enumerate(values) if v==0)
            first_zero_histogram[first_zero] += 1
            passed = all(v != 0 for v in values[:-1])
            first_return += int(passed)
            endpoint_rows.append([index]+values)
        if time.monotonic()-started > protocol['budget_seconds']:
            break
    interval = wilson(first_return,terminal)
    precision_ok = completed==protocol['trials'] and terminal>=protocol['minimum_conditioned_cases']
    rate = first_return/terminal if terminal else None
    ratio = 1/rate if rate else None
    inverse_interval = [1/interval[1],1/interval[0]] if interval and interval[0]>0 else None
    verdict = 'UNKNOWN_PRECISION'
    if precision_ok:
        verdict = ('WEAK_WITHIN_FROZEN_SYNTHETIC_LAW'
                   if inverse_interval and inverse_interval[1] < 2
                   else 'WEAKNESS_NOT_ESTABLISHED_BY_FROZEN_THRESHOLD')
    result = {'status':verdict,'protocol_sha256':hashlib.sha256(protocol_bytes).hexdigest(),
              'controls':checked,'trials_requested':protocol['trials'],
              'trials_completed':completed,'endpoint_zero_cases':terminal,
              'no_earlier_zero_cases':first_return,
              'earlier_zero_cases':terminal-first_return,
              'conditional_pass_rate':rate,'wilson95_conditional_pass_interval':interval,
              'conditional_event_likelihood_ratio':ratio,
              'wilson95_reciprocal_interval':inverse_interval,
              'first_zero_position_histogram_among_endpoint_zero':first_zero_histogram,
              'all_trial_rows_sha256':digest.hexdigest(),
              'endpoint_zero_rows_index_then_nine_residues':endpoint_rows,
              'eye_input_reads':0,
              'scope':'Synthetic conditional comparison under the frozen fixture law; not an actual-Eye Bayes factor, global discovery p-value, or decoder validation.'}
    with args.output.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k!='endpoint_zero_rows_index_then_nine_residues'},sort_keys=True))


if __name__=='__main__':
    main()
