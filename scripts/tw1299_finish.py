"""Replay every TCWALL selection and retain compact, restorable receipts."""
from tw1299_run import *

def finish():
    clock('closeout_audit_before');rows=[];selections=[]
    for path in sorted(R.glob('GRADE_*.json')):
        data=read(path)
        if 'row' in data:rows.append(data['row'])
        elif 'rows' in data:rows.extend(data['rows'])
    seen=set();checked=[]
    for row in rows:
        tag=row['tag']
        if tag in seen:continue
        seen.add(tag);p=read(G/'inputs'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'));key=out['key'];e=projection(p,key)
        for k in ('objective','lm'):assert abs(e[k]-out[k])<1e-7,(tag,k)
        for k in ('plaintext','reader_hits','crib_hits'):assert e[k]==out[k],(tag,k)
        assert legal(key,p['n']) and certificate(p,key,e['plaintext'])==row['certified']
        assert row['success']==row['certified']
        seal=read(R/(row['seal']+'.json'));s=next(s for s in seal['rows'] if s['tag']==tag);assert pin(G/'outputs'/(tag+'.json'))==s['output']
        selections.append(dict(tag=tag,output=s['output'],record={k:v for k,v in out.items() if k!='plaintext'}));checked.append(tag)
    # Input regeneration is independent of solver selection and includes all
    # known-name/known-move arms. Historical answers are limited to1292 EN59.
    inputs=[]
    for rec in map(json.loads,(R/'INPUTS.jsonl').read_text().splitlines()):
        p=read(ROOT/rec['input']['path']);ans=read(ROOT/rec['answer']['path']);b=next(b for b in read(R/'RESERVATIONS.json')['books'] if b['id']==ans['book'])
        pt,draws=source((ROOT/b['body']['path']).read_text(),ans['seed'],ans['kind']=='shuffled');key,tries=keygen(ans['seed']+10**13,p['n'])
        assert pt==ans['plaintext'] and key==ans['key'] and draws==ans['draw_offsets'] and tries==ans['rejection_attempts'];assert certificate(p,key,pt)
        assert pin(ROOT/rec['input']['path'])==rec['input'] and pin(ROOT/rec['answer']['path'])==rec['answer'];inputs.append(rec['tag'])
    children=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launched=collections.Counter(x['pid'] for x in children if x['event'] in ('launch','native_launch'))
    reaped=collections.Counter(x['pid'] for x in children if x['event'] in ('reap','native_reap'))
    assert launched==reaped,(launched-reaped,reaped-launched)
    clocks=[json.loads(x) for x in (R/'CLOCK.jsonl').read_text().splitlines()]
    dump('SELECTIONS',dict(rows=selections,scope='Selected keys and metadata only; projected plaintext is regenerated, never evidence of recovery without a certificate.'))
    import scipy
    dump('AUDIT',dict(status='PASS',utc=utc(),independent_score_and_physical_replays=checked,character_checks=1027*len(checked),seed_inputs_regenerated=inputs,monitored_children_launched=sum(launched.values()),monitored_children_reaped=sum(reaped.values()),baseline_A_native_children='Inherited solve() waits on every native child and kills/waits in finally; wrapper launch/reap recorded.',minimum_free_bytes=min(x['free_bytes'] for x in clocks),numerical_workers=2,python=sys.version,numpy=np.__version__,scipy=scipy.__version__,thread_environment={k:os.environ[k] for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS')},scope='Synthetic supplied-whole-text component and puzzle-key recovery only; no Eye read/hash/fit, no owner gate credit.'))
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name!='.gitignore' and not(p.parent==G and p.suffix=='.log')]
    dump('BULK_MANIFEST',dict(utc=utc(),files=files,total_bytes=sum(p['bytes'] for p in files),ignored_by='generated/tw1299/.gitignore contains *',commands=[PY+' -B scripts/tw1299_run.py setup',PY+' -B scripts/tw1299_sources.py',PY+' -B scripts/tw1299_run.py freeze',PY+' -B scripts/tw1299_run.py stage1',PY+' -B scripts/tw1299_stage2.py (only if authorized by STAGE1 and frozen PROTOCOL stage2)',PY+' -B scripts/tw1299_finish.py'],restoration='Public bodies: SOURCES/RESERVATIONS exact URLs and body hashes. Source and key seeds: INPUTS. Arm packets add fixed_q/fixed_T only. SELECTIONS retains every output field except plaintext, reconstructed by projection(input,key). Native binary rebuild: clang++ -O3 -std=c++17 scripts/tq1283_search.cpp -o generated/tw1299/search_A; clang++ -O3 -std=c++17 scripts/tw1299_search.cpp -o generated/tw1299/search_BC. Timing traces/intermediate soft tables are preserved hashes, not claimed deterministic across machines.',dependencies=dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__)))
    clock('closeout_audit_after');checkpoint('audit');dump('CLOSE',dict(utc=utc(),charged_awake_seconds=clock('closeout_record'),start_utc=START.isoformat(),limit_seconds=LIMIT))
    print('AUDIT PASS',len(checked),'selections',1027*len(checked),'characters',flush=True)

if __name__=='__main__':finish()
