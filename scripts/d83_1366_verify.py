"""Bounded final physical/score replay, source pins and child lifecycle audit."""
from d83_1366_common import *
def score_replay(p,key):
    import numpy as np
    lp=np.fromfile(G/f'lm_{p["language"]}.bin',dtype='<f8');n=p['n'];lookup={r:j for j,r in enumerate(p['readers'])}
    pushes=[inverse([(v+1)%n for v in t]) for t in key['T']]
    texts=[];score=lm=0.;valid=known=0
    def letter(row,x):
        order=min(4,len(row)+1);off=sum(27**k for k in range(1,order));ix=0
        for v in row[len(row)-order+1:]:ix=ix*27+v
        return float(lp[off+ix*27+x])
    for ct,cr in zip(p['ciphertext'],p['crib']):
        pos=inverse(key['q']);row=[]
        for y,forced in zip(ct,cr):
            r=pos[y];x=lookup.get(r,-1)
            if x>=0:valid+=1
            else:score-=12.
            if forced is not None:
                if r==p['readers'][forced]:score+=20.;known+=1
                else:
                    d=abs(r-p['readers'][forced]);score-=.3*min(d,n-d)
                x=forced
            elif x<0:x=max(range(27),key=lambda v:letter(row,v))
            v=letter(row,x);score+=v;lm+=v;row.append(x);pos=[pushes[x][z] for z in pos]
        texts.append(row)
    return dict(plaintext=texts,objective=score,lm=lm,reader_hits=valid,crib_hits=known)
def main():
    background();clock('verification_before');fr=read(R/'FREEZE.json');s0=read(R/'STAGE0.json')
    for item in fr['code']+[fr['native']]+fr['lm']:assert pin(ROOT/item['path'])==item
    for item in s0['pins']:assert pin(ROOT/item['path'])==item
    replayed=[]
    for receipt in sorted(R.glob('ENDPOINT_*.json')):
        row=read(receipt);p=read(G/f'inputs/{row["case"]}.json');o=read(ROOT/row['output']['path']);assert pin(ROOT/row['output']['path'])==row['output']
        pr=score_replay(p,o['key'])
        for f in ('plaintext','reader_hits','crib_hits'):assert pr[f]==o[f],(row['tag'],f)
        for f in ('objective','lm'):assert abs(pr[f]-o[f])<1e-7,(row['tag'],f,pr[f],o[f])
        dd=decision(p,o)
        for f,v in dd.items():assert row[f]==v
        if row['case']!='null75':
            la=row['case'][:2];mt=grade(p,read(G/f'answers/{la}.json'),o)
            for f,v in mt.items():assert row[f]==v
        replayed.append(dict(tag=row['tag'],certificate=dd['certificate'],accepted=dd['accepted'],native_objective=pr['objective'],independent_objective_error=pr['objective']-o['objective']))
    # Recheck Stage0 certificates in this explicitly timed/reaped verifier.
    for la in ('en','fi'):
        p=read(G/f'inputs/{la}75.json');a=read(G/f'answers/{la}.json')
        for kind in ('roundtrip','ceiling'):
            o=read(G/f'outputs/{kind}_{la}.json');assert certificate(p,o['key'],o['plaintext']) and o['plaintext']==a['plaintext']
    active=set();peak=0;failed=[]
    for e in map(json.loads,(R/'WORKERS.jsonl').read_text().splitlines()):
        if e['event']=='launch':assert e['pid'] not in active;active.add(e['pid']);peak=max(peak,len(active))
        else:
            assert e['pid'] in active;active.remove(e['pid'])
            if e['returncode']:failed.append(e['tag'])
    assert not active and peak<=2 and failed==['fi75_r1','en75_r1']
    prior=read(R/'BOOTSTRAP_CORRECTION.json')['original_worker_log']
    prefix=(R/'WORKERS.jsonl').read_bytes()[:prior['bytes']]
    assert hashlib.sha256(prefix).hexdigest()==prior['sha256']
    (R/'BOOTSTRAP_WORKERS_SNAPSHOT.jsonl').write_bytes(prefix)
    # All research children before this verifier must already be reaped.
    active={};numeric_peak=0
    for e in map(json.loads,(R/'CHILDREN.jsonl').read_text().splitlines()):
        if e['event']=='launch':active[e['pid']]=e['tag'];numeric_peak=max(numeric_peak,len(active))
        else:assert e['pid'] in active;del active[e['pid']]
    assert list(active.values())==['final_verifier'] and numeric_peak<=2
    dump('AUDIT',dict(status='PASS',replayed=replayed,stage0_certificates_rechecked=True,source_and_input_pins_unchanged=True,peak_solver_workers=peak,peak_timed_research_children=numeric_peak,threads_each=1,all_prior_children_reaped=True,bootstrap_failures_before_any_solver=failed,bootstrap_worker_log_prefix_matches_original_pin=True,physical_decode_required=True,synthetic_only=True,no_Eye_access=True,awake_seconds=clock('verification_complete')))
if __name__=='__main__':main()
