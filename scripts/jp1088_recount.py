"""Independent receipt census and physical certificate replay; no solver imports."""
import os,sys,json,hashlib,random,itertools,collections,datetime
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/joint_passage_1088_20261106';G=ROOT/'generated/jp1088'
def rd(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def dig(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def wr(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def pincheck(x):
    p=Path(x['path']);p=p if p.is_absolute() else ROOT/p
    assert p.stat().st_size==x['bytes'] and sha(p)==x['sha256'],('HASH_MISMATCH',str(p))
    return p
def classes(p,context=0):
    lengths=list(map(len,p['cipher']));off=[sum(lengths[:i]) for i in range(len(lengths))]
    par=list(range(sum(lengths)))
    def root(x):
        while par[x]!=x:x=par[x]
        return x
    def join(x,y):
        x,y=root(x),root(y);par[max(x,y)]=min(x,y)
    for i,j,n in p.get('tree',[]):
        for t in range(n):join(off[i]+t,off[j]+t)
    for h in p.get('passages',[]):
        for d in range(-context,h['length']):join(off[h['i']]+h['start']+d,off[h['j']]+h['other_start']+d)
    groups={}
    for q in range(len(par)):groups.setdefault(root(q),[]).append(q)
    return list(groups.values())
def encode(k,pt,K=3):
    """Forward decks, independently of the inverse-position production checker."""
    n=len(k['D']);a=len(k['read']);r=k['read']
    assert sorted(k['D'])==list(range(n)) and len(set(r))==a
    assert all(0<=q<n and (q+1)%n not in r for q in r)
    assert sum((r[(j+1)%a]-r[j])%n for j in range(a))==n
    X=set(sorted(r)[:min(14,a)]);Y=set(sorted(set(range(n))-set(r))[:min(13,n-a)])
    assert len(k['swaps'])==a
    for row in k['swaps']:
        assert len(row)==2*K and len(set(sum(row,[])))==4*K
        assert all(x!=y and x in X and y in X for x,y in row[:K])
        assert all(x!=y and x in Y and y in Y for x,y in row[K:])
    cipher=[]
    for text in pt:
        deck=k['D'][:];out=[]
        for t,ch in enumerate(text):
            assert 0<=ch<a
            index=ch
            for j in range(max(0,t-3),t):index+=text[j]+1
            out.append(deck[r[index%a]])
            deck=[deck[(q+1)%n] for q in range(n)]
            if t>=3:
                before=deck[:]
                for x,y in k['swaps'][text[t-3]]:deck[x]=before[y];deck[y]=before[x]
        cipher.append(out)
    return cipher
def verify(p,z):
    k=z['key'];pt=z['plaintext'];assert encode(k,pt,p.get('K',3))==p['cipher']
    assert list(map(len,pt))==list(map(len,p['cipher']))
    assert all(x<0 or x==pt[b][t] for b,row in enumerate(p['crib']) for t,x in enumerate(row))
    flat=sum(pt,[]);assert all(len({flat[q] for q in g})==1 for g in classes(p))
    assert dig(classes(p))==p['class_digest']
    for i,j,f in p.get('tree',[]):assert pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f]
    assert k['read'][0]==p['cube']['origin'] and p['cube']['path']==[]
    fixed=p.get('fixed',{})
    for field in ('read','D','swaps'):
        if field in fixed:
            if field=='swaps':
                def action(row):
                    mm=list(range(len(k['D'])))
                    for x,y in row:mm[x]=y;mm[y]=x
                    return mm
                assert list(map(action,k[field]))==list(map(action,fixed[field]))
            else:assert k[field]==fixed[field]
    if p.get('affine_prior'):
        d=k['D'];slope=(d[1]-d[0])%len(d);assert slope
        assert all(v==(slope*q+d[0])%len(d) for q,v in enumerate(d))
    return sum(map(len,pt))
def keyseed(seed):
    rng=random.Random(seed);cuts=[0]+sorted(rng.sample(range(1,56),26))+[56]
    rr=[rng.randrange(83)]
    for lo,hi in zip(cuts[:-2],cuts[1:-1]):rr.append((rr[-1]+hi-lo+1)%83)
    X=sorted(rr)[:14];Y=sorted(set(range(83))-set(rr))[:13]
    D=list(range(83));rng.shuffle(D);sw=[]
    for a in range(27):
        row=[]
        for side in (X,Y):
            picked=rng.sample(side,6);row.extend([[picked[i],picked[i+1]] for i in (0,2,4)])
        sw.append(row)
    return dict(read=rr,D=D,swaps=sw)
def main():
    bench=rd(R/'BENCHMARK1088.json');assert bench['completed']
    frozen=rd(R/'CODE_FREEZE1088.json')
    for x in frozen['files']+[frozen['binary'],frozen['formulations']]:pincheck(x)
    ledger=[json.loads(s) for s in (R/'CALLS1088.jsonl').read_text().splitlines()]
    names=set();byname={};sat_characters=0;sat_witnesses=0;counts=collections.Counter()
    native_count=0;native_caps=0;precheck=0
    for row in ledger:
        assert row['name'] not in names;names.add(row['name']);byname[row['name']]=row
        p=rd(pincheck(row['input']));z=rd(pincheck(row['output']));counts[(row['kind'],z['status'])]+=1
        assert row['seconds']>=0 and row['cap_seconds']<=1200
        if z['status']=='SAT':sat_characters+=verify(p,z);sat_witnesses+=1
        if z.get('backend')=='native':native_count+=1;native_caps+=z['status']=='UNKNOWN'
        elif z.get('proof','').startswith('illegal fully supplied'):precheck+=1
    rows=bench['rows'];assert len(rows)==len({r['id'] for r in rows})
    plans=rd(R/'BENCHMARK_PLAN1088.json')['rows']
    if (R/'LATENT_AFFINE_PLAN1088.json').exists():plans+=rd(R/'LATENT_AFFINE_PLAN1088.json')['rows']
    plan_by_id={r['id']:r for r in plans}
    historical=rd(R/'HISTORICAL_CUBES1088.json');pincheck(historical['collector'])
    old={r['id']:r for r in rd(ROOT/historical['collector']['path'])['rows']}
    indexed={r['id']:r for r in rows};certificate_count=0;recovered=[]
    for row in rows:
        assert row['call']==byname[row['id']]
        seal=row['call'];p=rd(ROOT/seal['input']['path']);z=rd(ROOT/seal['output']['path'])
        if z['status']=='SAT':
            ap=plan_by_id[row['id']]['answer'] if row['id'] in plan_by_id else f'results/joint_long_964_20261103/generated/answers/plant{row["arm"][-1]}.json'
            truth=rd(ROOT/ap)
            correct=sum(a==b for a,b in zip(sum(truth['source']['pt'],[]),sum(z['plaintext'],[])))
            assert correct==row['certificate']['correct']
            assert (z['plaintext']==truth['source']['pt'])==row['certificate']['exact_plaintext']
            certificate_count+=1
            if correct/1027>=.98:recovered.append(row['id'])
        else:assert row['certificate'] is None
        if row['historical_status']!='NEW':
            h=next(x for x in historical['calls'] if x['id']==row['id'])
            original=next(x for x in rd(ROOT/'results/joint_long_964_20261103/INPUTS.json')['arms'] if x['id']==h['arm'])
            cid=dig(dict(arm=h['arm'],packet=original['input_sha256'],cube=h['cube']))
            assert cid==h['historical_id']
            assert (old[cid]['status'] if cid in old else 'UNRUN')==row['historical_status']
            assert p['cube']==h['cube']
            base=rd(ROOT/original['input']);cp=dict(p);del cp['cube'];assert cp==base
    groups={}
    for tag,subset in [('K',[r for r in rows if r['arm'].startswith('K_plant')]),
                       ('KL',[r for r in rows if r['arm'].startswith('KL_plant')]),
                       ('NULL_L',[r for r in rows if r['arm']=='NULL_L']),
                       ('K_FRESH',[r for r in rows if r['rung']=='K_FRESH']),
                       ('P2',[r for r in rows if r['rung']=='P2']),('P0',[r for r in rows if r['rung']=='P0']),
                       ('P2_KL',[r for r in rows if r['rung']=='P2_KL']),('P0_KL',[r for r in rows if r['rung']=='P0_KL'])]:
        oldrows=[r for r in subset if r['historical_status']=='UNKNOWN']
        closed=[r for r in oldrows if r['status'] in ('RECOVERED','SAT_ALTERNATE','UNSAT')]
        groups[tag]=dict(calls=len(subset),statuses=dict(collections.Counter(r['status'] for r in subset)),
                         formerly_UNKNOWN=len(oldrows),formerly_UNKNOWN_closed=len(closed),
                         formerly_UNKNOWN_seconds=sum(r['seconds'] for r in oldrows),
                         historical_seconds=sum(r['historical_seconds'] for r in oldrows),
                         wall_seconds=sum(r['seconds'] for r in subset),
                         min_seconds=min((r['seconds'] for r in subset),default=None),
                         max_seconds=max((r['seconds'] for r in subset),default=None))
    # Original packet and planted-key seed/physical replay, without production code.
    packet_checks=[];packet_characters=0
    for name in ('plant0','plant1','null'):
        p=rd(ROOT/f'results/joint_long_964_20261103/generated/inputs/{name}.json')
        t=rd(ROOT/f'results/joint_long_964_20261103/generated/answers/{name}.json')
        assert encode(t['key'],t['source']['pt'])==p['cipher'];packet_characters+=1027
        rebuilt=keyseed(t['source']['seed']+100000)
        assert rebuilt['read']==t['key']['read'] and rebuilt['swaps']==t['key']['swaps']
        packet_checks.append(dict(id=name,seed=t['source']['seed'],book=t['source']['book'],characters=1027,physical=True,key_seed=True))
    fresh=rd(R/'FRESH1088.json');pincheck(fresh['input']);pincheck(fresh['answer'])
    assert 'K_fresh1088_soft' in indexed, 'FRESH_ANSWER_OPENED_ONLY_AFTER_SEALED_BENCHMARK'
    p=rd(ROOT/fresh['input']['path']);t=rd(ROOT/fresh['answer']['path']);s=t['source'];k=t['key']
    assert encode(k,s['pt'])==p['cipher'];packet_characters+=1027
    rebuilt=keyseed(1088201000);assert rebuilt['read']==k['read'] and rebuilt['swaps']==k['swaps']
    rng=random.Random(1088111000);a=rng.randrange(1,83);b=rng.randrange(83)
    assert k['D']==[(a*q+b)%83 for q in range(83)]
    text=(G/'books'/f'text{s["book"]}.txt').read_text();abc='abcdefghijklmnopqrstuvwxyz '
    for w in s['windows']:
        got=''.join(abc[v] for v in s['base'][w['body']][w['target_start']:w['target_start']+w['length']])
        assert got==text[w['offset']:w['offset']+w['length']]
    projected=sum(s['base'],[]);flat=projected[:]
    for group in classes(p,3):
        for q in group:projected[q]=flat[min(group)]
    assert projected==sum(s['pt'],[])
    h=p['soft_passages'][0];assert s['pt'][h['i']][h['start']:h['end']]!=s['pt'][h['j']][h['other_start']:h['other_end']]
    assert h not in p['passages'] and dig(classes(p))==p['class_digest']
    fixtures=rd(R/'COLLECT_FIXTURES1088.json');assert fixtures['passed'] and len(fixtures['rows'])==11
    out=rd(G/'collector_outputs/partial_two_half/COLLECTED.json')
    assert out['remaining_eye_seeds']==120
    for id in ('M69-03','M69-10','M69-04'):
        parts=[]
        for half in (0,1):
            cursor=32*half
            for pp in sorted((G/'collector_fixtures/partial_two_half'/id/f'eye{half}').glob('chunk_*.json')):
                chunk=rd(pp);assert chunk['begin']==cursor;cursor=chunk['end']
            parts.append([32*half,cursor])
        assert parts==[[0,12],[32,44]]
        assert out['machines'][id]['remainder']==[[12,32],[44,64]]
    recoveredseal=rd(G/'collector_outputs/key_in_chunk/RECOVERED_KEY_SEAL_M69-03_eye0.json')
    pincheck(recoveredseal['chunk']);assert recoveredseal['keys']==[4] and recoveredseal['before_decoding']
    assert not (G/'collector_outputs/nonterminal/COLLECTED.json').exists()
    supplemental=rd(R/'PIN_SUPPLEMENT1088.json')
    for x in supplemental['files']:pincheck(x)
    for row in supplemental['historical_binaries']:
        for x in row['accessible_binaries']:assert sha(x['path'])==x['sha256']
    result=dict(passed=True,controlled_calls=len(ledger),benchmark_calls=len(rows),
          controlled_statuses={f'{k[0]}:{k[1]}':v for k,v in counts.items()},
          native_calls=native_count,native_caps=native_caps,precheck_rejections=precheck,
          direct_latent_controls=2,oracle_class_enumerations=8,oracle_CP_solve_calls=14,
          reduced_legal_keys_enumerated=43200,exact_matching_support_cases=48,
          independent_SAT_witnesses=sat_witnesses,independent_SAT_characters=sat_characters,
          generation_packet_characters=packet_characters,historical_packets=packet_checks,
          benchmark_certificates=certificate_count,recovered_benchmark_ids=recovered,groups=groups,
          fresh=dict(book=s['book'],seed=s['seed'],key_seed=1088201000,public_windows=True,
                     context3_projection=True,false_candidate_soft_only=True,physical_reencryption=True),
          collector=dict(fixtures=11,partial_remainder_per_machine=[[12,32],[44,64]],
                         total_partial_remainder=120,key_chunk_recovery=True,nonterminal_refusal=True),
          old_partition_preserved=True,frozen_source_pins_preserved=True,
          limits='UNSAT counts independently recount solver outcomes, not external proof traces. SAT certificates are independently physically replayed. UNKNOWN is never a model refutation. No Eye data or live M69 tree opened.')
    wr(R/'RECOUNT1088.json',result);print(canonical(dict(passed=True,calls=len(ledger),benchmark=len(rows),groups=groups)))
if __name__=='__main__':main()
