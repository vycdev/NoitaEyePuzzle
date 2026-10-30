"""Preservation/seal audit, compact bulk manifest and lane1 handoff fold."""
import argparse
import json
from fractions import Fraction as Q
import common476 as c
c.install();c.history()


def read(path):return json.loads((c.ROOT/path).read_text())


def fold():
    before=c.clock('ledger_fold_before')
    ledger=c.REPO/'notes/IDEAS.md'
    text=ledger.read_text()
    receipt=read('LEDGER_FOLD.json') if (c.ROOT/'LEDGER_FOLD.json').exists() else dict(rows=[])
    rows=receipt['rows']
    for path in sorted((c.REPO/'notes/pending').glob('*_IDEAS_ROWS.md')):
        digest=c.digest(path);marker=f'<!-- step476 fold sha256:{digest} path:{path.relative_to(c.REPO)} -->'
        already=marker in text
        if not already:
            text+='\n\n'+marker+'\n\n## Step476 received administrative handoff: '+path.name+'\n\n'+path.read_text().rstrip()+'\n'
        rows.append(dict(path=str(path.relative_to(c.REPO)),sha256=digest,bytes=path.stat().st_size,
            already_folded=already,scope='Verbatim administrative integration only; original scientific, exposure and stop qualifications preserved'))
        ledger.write_text(text)
        path.unlink()
    c.save('LEDGER_FOLD.json',dict(rows=rows,files=len(rows),remaining_pending=len(list((c.REPO/'notes/pending').glob('*_IDEAS_ROWS.md'))),
        checkpoint=c.clock('ledger_fold_checkpoint')))


def audit():
    before=c.clock('final_audit_before')
    frozen=read('FREEZE.json');pins=[]
    for rel,want in frozen['pins'].items():
        pins.append(dict(path=rel,match=c.digest(c.ROOT/rel)==want))
    for row in read('SOURCE_MANIFEST.json')['rows']:
        pins.append(dict(path=row['path'],match=c.digest(__import__('pathlib').Path(row['path']))==row['expected']))
    prior=c.REPO/'results/ciphertext_only_n11_v5_pruning_20261030'
    for rel,want in json.loads((prior/'FREEZE.json').read_text())['pins'].items():
        pins.append(dict(path=str(prior/rel),match=c.digest(prior/rel)==want))
    assert all(p['match'] for p in pins)
    packets=[]
    from solver270 import physical,legal
    for row in read('REGRESSION.json')['packets']:
        tag=row['tag'];path=c.ROOT/f'generated/solver/packet{tag}.input.json'
        assert c.digest(path)==row['sha256']
        packet=json.loads(path.read_text());answer=read(f'generated/evaluator/packet{tag}.answer.json')
        assert legal(answer['key']) and physical(answer['key'],answer['plaintext'])==packet['ciphertext']
        assert c.history().old.encode(answer['key'],answer['plaintext'])==packet['ciphertext']
        packets.append(dict(tag=tag,input_hash_match=True,planted_independent_reencryption=True))
    seal=read('PILOT_OUTPUT_SEAL.json')['files']
    assert all(c.digest(c.ROOT/path)==want for path,want in seal.items())
    witnesses=0
    for row in read('TINY_CONTROLS.json')['rows']:
        out=read(f'generated/solver/tiny{row["tag"]}.output.json')
        assert c.digest(c.ROOT/f'generated/solver/tiny{row["tag"]}.output.json')==row['output_sha256']
        assert out['complete'] and out['calls'][-1]['status']=='INFEASIBLE'
        witnesses+=len(out['classes'])
    for row in read('STALL.json')['rows']:
        if row['witness_sha256']:
            path=f'generated/solver/stall_{row["group"]}.witness.json'
            assert c.digest(c.ROOT/path)==row['witness_sha256']
            witness=read(path);packet=read('generated/solver/packet425200002.input.json')
            text=c.history().split(witness['plaintext'],packet['params']['lengths'])
            assert legal(witness['key']) and physical(witness['key'],text)==packet['ciphertext']
    assert read('PILOT.json')['status']=='NO_DISCOVERY_GAIN'
    assert read('DEVELOPMENT.json')['status']==read('RUNG.json')['status']=='NOT RUN'
    c.save('AUDIT.json',dict(status='PASS',pins=pins,input_packets=packets,pilot_output_seals=len(seal),
        tiny_class_witnesses=witnesses,tiny_effective_key_fibre_witnesses=sum(x['effective_keys'] for r in read('TINY_CONTROLS.json')['rows'] for x in r['exact_fibres']),
        diagnostic_witnesses=sum(bool(r['witness_sha256']) for r in read('STALL.json')['rows']),
        frozen_historical_files_unchanged=True,synthetic_only=True,Eye_access=False,
        private_fixture_access=False,other_clone_writes=False,owner_gate_credit=0,
        checkpoint=c.clock('final_audit_checkpoint')))
    manifest=[]
    for path in sorted((c.ROOT/'generated').rglob('*')):
        if path.is_file():manifest.append(dict(path=str(path.relative_to(c.ROOT)),bytes=path.stat().st_size,sha256=c.digest(path)))
    c.save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(r['bytes'] for r in manifest)))


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=['audit','fold']);args=ap.parse_args()
    (audit if args.action=='audit' else fold)()
