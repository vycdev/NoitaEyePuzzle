"""Read-only scientific audit, stall receipts, bulk manifest and lane1 fold."""
import argparse,json
from pathlib import Path
from fractions import Fraction as Q
import common517 as c
c.install();c.history()

def read(n):return json.loads((c.ROOT/n).read_text())
def fold():
    c.clock('ledger_fold_before');ledger=c.REPO/'notes/IDEAS.md';text=ledger.read_text()
    rows=read('LEDGER_FOLD.json')['rows'] if (c.ROOT/'LEDGER_FOLD.json').exists() else []
    for p in sorted((c.REPO/'notes/pending').glob('*_IDEAS_ROWS.md')):
        body=p.read_text();digest=c.digest(p)
        marker=f'<!-- step517 fold sha256:{digest} path:{p.relative_to(c.REPO)} -->'
        already=marker in text
        if not already:
            text+='\n\n'+marker+'\n\n## Step517 received administrative handoff: '+p.name+'\n\n'+body
            if not body.endswith('\n'):text+='\n'
        assert body in text
        rows.append(dict(path=str(p.relative_to(c.REPO)),sha256=digest,bytes=p.stat().st_size,
            already_folded=already,verbatim_body_present=True,scope='Administrative fold only; all original exposure, defect and stop qualifications retained.'))
        ledger.write_text(text);p.unlink()
    c.save('LEDGER_FOLD.json',dict(rows=rows,files=len(rows),checkpoint=c.clock('ledger_fold_checkpoint')))

def stall():
    pilot=read('PILOT.json');prior=json.loads((c.PRIOR/'PILOT.json').read_text());rows=[]
    for r in pilot['rows']:
        out=read(f'generated/solver/pilot{r["tag"]}.output.json')
        rows.append(dict(tag=r['tag'],initial=out['initial_size'],final=out['final_size'],
            calls=len(out['calls']),refinements=len(out['refinements']),accepted_classes=len(out['classes']),
            violated_reads_added=sum(len(x['added']) for x in out['refinements']),
            stats=out['stats'],native_call_rows=[dict(status=x['status'],seconds=x['seconds'],variables=x['size']['variables'],constraints=x['size']['constraints']) for x in out['calls']],
            seconds=out['seconds'],overhead_seconds=out['overhead_seconds']))
    c.save('STALL.json',dict(status=pilot['status'],rows=rows,
        prior476=dict(variables=13684,constraints=14896,element_constraints=13026,rows=prior['rows']),
        anatomy='Model is a partial inverse-card relaxation with repeated CP-SAT solves. Distinguish candidate relaxation solutions from accepted full physical classes. Refined reads eliminate invalid candidates; all presolve, conflicts and propagations are charged. Timed UNKNOWN is not a model exclusion.',
        historical_subset='476 seven-base same-effective-action subset is not exhaustive (488); no proposal-mass estimate is used by517.',
        checkpoint=c.clock('stall_checkpoint')))

def audit():
    before=c.clock('final_audit_before');pins=[]
    f=read('FREEZE.json')
    for rel,want in f['pins'].items():pins.append(dict(path=rel,match=c.digest(c.ROOT/rel)==want))
    for name,field in [('SOURCE_MANIFEST.json','source_manifest_sha256'),('TINY_CONTROLS.json','tiny_controls_sha256'),('REPORT_REHEARSAL.json','report_rehearsal_sha256')]:
        pins.append(dict(path=name,match=c.digest(c.ROOT/name)==f[field]))
    for row in read('SOURCE_MANIFEST.json')['rows']:
        pins.append(dict(path=row['path'],match=c.digest(Path(row['path']))==row['expected']))
    assert all(r['match'] for r in pins)
    from solver270 import physical,legal
    from source_probability import probability
    packets=[];witnesses=0;prior=json.loads((c.PRIOR/'TINY_CONTROLS.json').read_text())
    for row in read('REGRESSION.json')['packets']:
        tag=row['tag'];p=c.ROOT/f'generated/solver/packet{tag}.input.json'
        assert c.digest(p)==row['sha256'];packets.append(dict(tag=tag,hash_match=True))
        packet=json.loads(p.read_text());answer=read(f'generated/evaluator/packet{tag}.answer.json')
        assert legal(answer['key']) and physical(answer['key'],answer['plaintext'])==packet['ciphertext']
    for i,row in enumerate(read('TINY_CONTROLS.json')['rows']):
        tag=row['tag'];packet=read(f'generated/solver/packet{tag}.input.json')
        path=c.ROOT/f'generated/solver/tiny{tag}.output.json';assert c.digest(path)==row['output_sha256']
        pathdist=c.ROOT/f'generated/solver/tiny{tag}.distribution.json';assert c.digest(pathdist)==row['distribution_sha256']
        assert c.digest(c.PRIOR/f'generated/solver/tiny{tag}.output.json')==prior['rows'][i]['output_sha256']
        out=json.loads(path.read_text());assert out['complete'] and out['calls'][-1]['status']=='INFEASIBLE'
        for r in out['classes']:
            text=c.history().split(r['plaintext'],packet['params']['lengths'])
            assert legal(r['key']) and physical(r['key'],text)==packet['ciphertext']
            assert c.history().old.encode(r['key'],text)==packet['ciphertext']
            assert Q(r['source'])==probability(packet['params'],text)>0
            witnesses+=1
    seals=[];pilot_witnesses=0
    for name in ['PILOT_OUTPUT_SEAL.json','PROBE_OUTPUT_SEAL.json','DEVELOPMENT_OUTPUT_SEAL.json','RUNG_OUTPUT_SEAL.json']:
        if not (c.ROOT/name).exists():continue
        for rel,want in read(name)['files'].items():
            assert c.digest(c.ROOT/rel)==want
            out=read(rel);packet=read(f'generated/solver/packet{out["tag"]}.input.json')
            for r in out['classes']:
                text=c.history().split(r['plaintext'],packet['params']['lengths'])
                assert legal(r['key']) and physical(r['key'],text)==packet['ciphertext']
                assert c.history().old.encode(r['key'],text)==packet['ciphertext']
                assert probability(packet['params'],text)==Q(r['source'])>0
                pilot_witnesses+=1
            seals.append(dict(seal=name,path=rel,match=True))
    if read('PILOT.json')['status']=='NO_DISCOVERY_GAIN':
        assert read('DEVELOPMENT.json')['status']==read('RUNG.json')['status']=='NOT RUN'
        assert not any((c.ROOT/f'generated/solver/packet{tag}.input.json').exists() for tag in range(517000000,517000006))
    end=c.clock('final_audit_checkpoint')
    c.save('AUDIT.json',dict(status='PASS',pins=pins,packets=packets,seals=seals,tiny_class_witnesses=witnesses,
        tiny_fibre_key_witnesses=sum(f['effective_keys'] for r in read('TINY_CONTROLS.json')['rows'] for f in r['exact_fibres']),
        pilot_probe_cohort_witnesses=pilot_witnesses,Eye_access=False,private_fixture_access=False,
        independent507_path_access=False,other_clone_writes=False,owner_gate_credit=0,checkpoint=end))
    manifest=[]
    for p in sorted((c.ROOT/'generated').rglob('*')):
        if p.is_file():manifest.append(dict(path=str(p.relative_to(c.ROOT)),bytes=p.stat().st_size,sha256=c.digest(p)))
    c.save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest)))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=['fold','stall','audit']);a=ap.parse_args()
    dict(fold=fold,stall=stall,audit=audit)[a.action]()
