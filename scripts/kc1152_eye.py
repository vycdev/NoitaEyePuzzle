"""Single frozen public puzzle import; exact finite-model legality or gated decode."""
from kc1152_campaign import *
def random_packet(seed,conditioned):
    rng=random.Random(seed)
    if not conditioned:return [[rng.randrange(83) for _ in range(n)] for n in L]
    out=[[None]*n for n in L]
    def grow(node,start,previous=None,exclude=()):
        if isinstance(node,int):ids,end,children=[node],L[node],[]
        else:ids,end,children=node
        text=[]
        for j in range(end-start):
            forbidden=set(exclude if j==0 else ())
            if j:forbidden.add(text[-1])
            elif previous is not None:forbidden.add(previous)
            text.append(rng.choice([v for v in range(83) if v not in forbidden]))
        for b in ids:out[b][start:end]=text
        firsts=[]
        for child in children:firsts.append(grow(child,end,text[-1],firsts))
        return text[0]
    grow(TOPO,0);framing(out)
    assert all(x!=y for row in out for x,y in zip(row,row[1:]))
    return out
def freeze():
    remaining=clock('stage5_freeze_before');assert remaining>500,'INSUFFICIENT_CLOSEOUT_RESERVE'
    f=check_freeze();pilot=read(R/'PILOT1152.json');gate=read(R/'OWNER_GATE1152.json') if (R/'OWNER_GATE1152.json').exists() else dict(status='NOT_RUN',plants_called=0,nulls_called=0)
    mode='GATED_DECODE' if gate['status']=='PASS' else 'EXACT_LEGALITY_ONLY'
    write(R/'FREEZE1152.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),route=f['route'],mode=mode,decoder=pin(R/'DECODER_FREEZE1152.json'),pilot=pin(R/'PILOT1152.json'),gate=gate['status'],implementation=[pin(ROOT/'scripts/kc1152_eye.py')],input='data/derived/messages.json, exactlyone original read. Names east1,west1,east2,west2,east3,west3,east4,west4,east5. Drop originalc0, each body reset at local0, lengths98,102,117,101,136,123,118,119,113.',raw_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',prior='All published83labels, noadjacentdoubles, openingtree and copy facts are known. Numeric label blocks are a strong declared hypothesis, not a fitted relabelling.',unexamined='Whether any legal A4keyword and BLOCK3naming exists for the1027Eye glyphs; whether a gated selection is readable. No previous1152Eye read/hash/fit.',random=dict(iid_seeds=list(range(1152220000,1152220064)),conditioned_seeds=list(range(1152230000,1152230064)),iid='Independent uniform83glyphs,1027cells, same9body lengths.',conditioned='Uniform no-adjacent-equal glyph paths on the fixed shared-opening trie, distinct sibling fork glyphs. No Eye numeric cells fixed and no copied body passages imposed.',samples_each=64,call_cap_seconds=2),Eye_null_seeds=list(range(1152300000,1152300004)),Eye_cap_seconds=60,Eye_null_cap_seconds=30,total_stage_cap_seconds=1500,stop='Stop at a readable full exact-reencrypting Eye witness; report exact selected text. Capped calls stay UNKNOWN. Any ungated SAT is only a finite-model lead; no owner credit.',readability='A27v3report only if a complete witness exists, never used to branch or select a key. No invalid text projection.'))
    clock('stage5_freeze_checkpoint',mode=mode)
def score(pt):
    # Report-only exact existing scorer. No legacy runtime modules are imported.
    import numpy as np
    old=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')
    import shutil
    for row in old['training']:
        meta=row['pin'];p=Path(meta['path'])
        if not p.exists():p=ROOT/meta['path']
        assert p.exists(), ('PUBLIC_TRAIN_NORMALIZATION_REBUILD_REQUIRED',row['book'],meta)
        assert hashlib.sha256(p.read_bytes()).hexdigest()==meta['sha256']
        shutil.copyfile(p,G/f'books/TRAIN{row["book"]}.txt')
    ns=dict(globals(),np=np,_MODEL=None)
    defs('scripts/fs1076_readability.py',['model'],ns)
    defs('scripts/m74g_1014_v3.py',['features','independent_features'],ns)
    x=ns['features'](pt);y=ns['independent_features'](pt)
    assert all(abs(x[k]-y[k])<1e-7 for k in x)
    assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    return x
def run():
    clock('stage5_before');f=read(R/'FREEZE1152.json');check_freeze()
    assert pin(ROOT/'scripts/kc1152_eye.py')==f['implementation'][0]
    assert not (R/'EYE_IMPORT1152.json').exists(),'ONE_IMPORT_ONLY'
    start=time.monotonic();route=f['route']
    # Random calibration has no access to the target and uses frozen settings.
    rates=[]
    for conditioned,key in [(False,'iid_seeds'),(True,'conditioned_seeds')]:
        rows=[]
        for seed in f['random'][key]:
            ct=random_packet(seed,conditioned);s=solve(ct,route['words'],route['model'],route['naming'],cap=f['random']['call_cap_seconds'])
            rows.append(dict(seed=seed,status=s['status'],nodes=s['nodes'],sat_calls=s['sat_calls'],seconds=s['seconds'],witnesses=len(s['keys'])))
        rates.append(dict(kind='opening_conditioned' if conditioned else 'iid',sat=sum(r['status']=='SAT' for r in rows),unsat=sum(r['status']=='UNSAT' for r in rows),unknown=sum(r['status']=='UNKNOWN' for r in rows),denominator=64,rows=rows))
    write(R/'RANDOM_RATES1152.json',dict(rows=rates,before_Eye_import=True,cap_seconds=f['random']['call_cap_seconds']))
    clock('stage5_random_checkpoint',rates=[(r['kind'],r['sat'],r['unsat'],r['unknown']) for r in rates])
    write(R/'EYE_IMPORT1152.json',dict(status='STARTED_ONE_READ',utc=dt.datetime.now(dt.timezone.utc).isoformat(),source=f['input'],freeze=pin(R/'FREEZE1152.json')))
    raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==f['raw_sha256']
    data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[name]['values'][1:] for name in names]
    framing(ct);assert len(set(sum(ct,[])))==83 and all(x!=y for row in ct for x,y in zip(row,row[1:]))
    write(G/'inputs/Eye.json',dict(ciphertext=ct))
    # Literal target call once; exact names/keyword domains are unchanged.
    result=solve(ct,route['words'],route['model'],route['naming'],cap=f['Eye_cap_seconds'])
    write(G/'outputs/Eye.json',result)
    write(R/'EYE_OUTPUT_SEAL1152.json',dict(output=pin(G/'outputs/Eye.json'),status=result['status'],nodes=result['nodes'],sat_calls=result['sat_calls'],seconds=result['seconds'],witnesses=len(result['keys']),before_readability=True))
    readable=False;features=None
    if result['keys']:
        selected=result['keys'][0];assert physical(selected['plaintext'],selected['word'],selected['q'])==ct
        features=score(selected['plaintext']);readable=bool(features['accepted_v3'])
        if readable:
            text=[''.join(ABC[x] for x in row) for row in selected['plaintext']]
            write(R/'READABLE1152.json',dict(text=text,selected=selected,features=features,mode=f['mode']))
            print('READABLE_EYE_TEXT',json.dumps(text),flush=True)
    nulls=[]
    if not readable:
        na=null_api()
        for i,seed in enumerate(f['Eye_null_seeds']):
            assert time.monotonic()-start<f['total_stage_cap_seconds']
            child,cert=na['null904'](ct,seed);assert child is not None,cert
            s=solve(child,route['words'],route['model'],route['naming'],cap=f['Eye_null_cap_seconds'])
            write(G/f'inputs/Eye_null{i}.json',dict(ciphertext=child));write(G/f'outputs/Eye_null{i}.json',s);write(G/f'outputs/Eye_null{i}_cert.json',cert)
            nulls.append(dict(seed=seed,status=s['status'],nodes=s['nodes'],seconds=s['seconds'],output=pin(G/f'outputs/Eye_null{i}.json'),certificate=pin(G/f'outputs/Eye_null{i}_cert.json')))
    write(R/'EYE_VERDICT1152.json',dict(mode=f['mode'],status=result['status'],seconds=result['seconds'],nodes=result['nodes'],sat_calls=result['sat_calls'],witnesses=len(result['keys']),readable=readable,A27_v3=features,nulls=nulls,original_Eye_imports=1,exact_legal_domain='All729A4words and all6^27*2 BLOCK3namings; no arbitrary glyph relabelling.',scope='UNSAT excludes only this declared numeric naming and A4model. UNKNOWN excludes nothing. Pattern capabilities and counting are not evidence of Eye-specific rarity.',stage_seconds=time.monotonic()-start))
    clock('stage5_checkpoint',status=result['status'],readable=readable)
if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze()
    elif sys.argv[1]=='run':run()
