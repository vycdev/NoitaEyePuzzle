"""Apply the predeclared first-return falsifier; no key search or ninth read."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / 'results/counter_deck_framing_v1'


def residues(records):
    # An edge is identified by its whole output prefix, not merely its label.
    seen = set()
    total = 0
    rows = []
    for name, symbols in records:
        before = len(seen)
        for end in range(1, len(symbols)+1):
            edge = tuple(symbols[:end])
            if edge not in seen:
                seen.add(edge)
                total += symbols[end-1]
        rows.append({'record': name, 'trie_edges': len(seen),
                     'novel_edges': len(seen)-before,
                     'trie_sum': total, 'residue': total % 101})
    return rows


def controls():
    cases = [
        ([('a',[1,100])], [0]),
        ([('a',[1]),('b',[1,100])], [1,0]),
        ([('a',[1]),('b',[1])], [1,1]),
        ([('a',[1,2]),('b',[1,3])], [3,6]),
        ([('a',[0]),('b',[0,4])], [0,4]),
    ]
    for records, expected in cases:
        assert [r['residue'] for r in residues(records)] == expected
    return len(cases)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    freeze_bytes = (DIRECTORY/'PREDICTION_FREEZE.json').read_bytes()
    freeze = json.loads(freeze_bytes)
    for name, digest in freeze['frozen_files'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name
    if args.output.exists():
        raise FileExistsError(args.output)
    checked = controls()
    protocol = json.loads((DIRECTORY/'PROTOCOL.json').read_bytes())
    prediction = protocol['prediction']
    packet = (ROOT/prediction['prospective_input']).read_bytes()
    assert hashlib.sha256(packet).hexdigest() == prediction['expected_input_sha256']
    records = json.loads(packet)['body_rows']
    assert [name for name, _ in records] == prediction['order'][:8]
    assert [len(c) for _, c in records] == [98,102,117,101,136,123,118,119]
    assert all(0 <= c < 83 for _, row in records for c in row)
    rows = residues(records)
    zeros = [i+1 for i,r in enumerate(rows) if r['residue']==0]
    result = {'status':'REJECT_FIRST_RETURN_RULE' if zeros else 'NOT_FALSIFIED',
              'claim':'Only the frozen canonical-order batch stopping rule',
              'freeze_sha256':hashlib.sha256(freeze_bytes).hexdigest(),
              'input_sha256':hashlib.sha256(packet).hexdigest(),
              'synthetic_controls':checked,'packet_reads':1,'raw_ninth_reads':0,
              'rows':rows,'earlier_zero_record_boundaries':zeros,
              'interpretation':'A pass is weak necessary-condition agreement, not blind validation, a decoder, or a quantified likelihood advantage.'}
    with args.output.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(result,f,indent=2,sort_keys=True); f.write('\n')
    print(json.dumps(result,sort_keys=True))


if __name__ == '__main__':
    main()
