#!/usr/bin/env python3
"""Step 459: deterministic synthetic preflight, one-read recount, sealed rebuild."""
import argparse, datetime, hashlib, json, math, os, random, shutil, time
from pathlib import Path
import recount as r

HERE=Path(__file__).resolve().parent
GEN=HERE/'generated'
PRIOR=Path('results/eye_leave_one_message_out_20261029')
TARGET=Path('data/derived/messages.json')
PINS={'MASKS.json':'44046f81ba5291c5c505eb277430a740a99356686367fce977dbc8362fd8e0f6','PASSAGES.json':'443c80514bbf1dffd6b904c630d95fc7e4b4e190215cc56df778a3a7bf2c7a5e'}

def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(r.dump(obj))
def clock(stage):
    with (HERE/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'utc':utc(),'monotonic':time.monotonic(),'stage':stage})+'\n')
def envelope(obj):return {'sha256':r.digest(r.dump(obj)),'payload':obj}
def identity(records):
    assert isinstance(records,list) and len(records)==9
    assert [x['id'] for x in records]==r.NAMES
    bodies=[x['values'] for x in records];r.check_bodies(bodies);return bodies

def assemble(records, passages):
    b=identity(records); rows=r.compute(b,passages); rep=r.report(rows)
    fullruns=[x for x in rows[0]['pairs']['runs'] if x[4]-x[3]+1==13]
    rep['runs13']=fullruns
    rep['runs13_removed']={r.NAMES[i]:all(x[:2]!=y[:2] or x[2:]!=y[2:] for x in fullruns for y in rows[i+1]['pairs']['runs']) for i in range(9)} if fullruns else {}
    rep['prose']+=f" Full set has {len(fullruns)} runs of length 13; deleting E1 removes them: {rep['runs13_removed'].get('E1')}; deleting W1 removes them: {rep['runs13_removed'].get('W1')}."
    return {'rows':rows,'report':rep}

def persist(out,records,p):
    out.mkdir(parents=True,exist_ok=False)
    artifact=assemble(records,p)
    write(out/'projection.json',records);write(out/'passages.json',p)
    write(out/'product.json',envelope(artifact))
    (out/'report.txt').write_text(artifact['report']['prose']+'\n')
    return artifact

def rebuild(out,records,p):
    return persist(out,json.loads(r.dump(records)),json.loads(r.dump(p)))

def audit(out):
    rec=json.loads((out/'projection.json').read_bytes());p=json.loads((out/'passages.json').read_bytes())
    product=json.loads((out/'product.json').read_bytes());assert product['sha256']==r.digest(r.dump(product['payload']))
    assert product['payload']==assemble(rec,p)
    assert (out/'report.txt').read_text()==product['payload']['report']['prose']+'\n'

def witness(b,p,prefix):
    assert len(p)==18
    endpoints=[]
    for w in p:
        i,j,s,t,L=w['i'],w['j'],w['start'],w['other_start'],w['length']
        assert 0<=i<j<9 and L>=24 and s>=prefix[str(i)] and t>=prefix[str(j)]
        assert w['end']==s+L and w['other_end']==t+L and t-s==w['offset']
        assert s+L<=len(b[i]) and t+L<=len(b[j])
        pairs=list(zip(b[i][s:s+L],b[j][t:t+L]));forward={};reverse={}
        for a,z in pairs:
            assert (a not in forward or forward[a]==z) and (z not in reverse or reverse[z]==a)
            forward[a]=z;reverse[z]=a
        assert sorted([list(x) for x in forward.items()])==w['arrows']
        eq=sum(a==z for a,z in pairs)
        assert eq==w['literal_equalities'] and eq*4<=L and len(forward)==w['distinct'] and L-len(forward)>=3
        def extend(a,z):return (a not in forward or forward[a]==z) and (z not in reverse or reverse[z]==a)
        if s>prefix[str(i)] and t>prefix[str(j)]:assert not extend(b[i][s-1],b[j][t-1])
        if s+L<len(b[i]) and t+L<len(b[j]):assert not extend(b[i][s+L],b[j][t+L])
        endpoints.append([i,j,s,t,L])
    return endpoints

def synthetic():
    clock('synthetic start');start=time.monotonic(); rng=random.Random(459000001)
    bodies=[[rng.randrange(83) for _ in range(120)] for _ in range(9)]
    bodies[0]=[1,2]+[3]*13+[4]*104+[5];bodies[1]=[1,7]+[3]*13+[8]*104+[9]
    records=[{'id':n,'values':b} for n,b in zip(r.NAMES,bodies)];p=[[0,1,30,30,25]]
    seq=list(range(22))+[0,1,2]; mapped=[x+25 for x in seq]
    wb=[[70]*120 for _ in range(9)];wb[0][30:55]=seq;wb[1][30:55]=mapped
    wb[0][29]=0;wb[1][29]=26;wb[0][55]=1;wb[1][55]=25
    w={'i':0,'j':1,'start':30,'end':55,'other_start':30,'other_end':55,'length':25,'offset':0,'arrows':[[x,x+25] for x in range(22)],'literal_equalities':0,'distinct':22}
    assert len(witness(wb,[w]*18,{str(i):0 for i in range(9)}))==18
    broken=dict(w,distinct=21)
    try:witness(wb,[broken]*18,{str(i):0 for i in range(9)})
    except AssertionError:pass
    else:raise AssertionError('bad witness accepted')
    raw_fixture={'messages':[{'id':n,'values':[42]+b} for n,b in reversed(list(zip(r.NAMES,bodies)))]}
    assert extract(r.dump(raw_fixture))==records
    trial=GEN/'pilot';other=GEN/'pilot_rebuild'
    for d in (trial,other):
        if d.exists():shutil.rmtree(d)
    art=persist(trial,json.loads(r.dump(records)),p);audit(trial)
    rebuild(other,records,p);audit(other)
    assert (trial/'product.json').read_bytes()==(other/'product.json').read_bytes()
    assert (trial/'report.txt').read_bytes()==(other/'report.txt').read_bytes()
    assert art['report']['runs13_removed']['E1'] and art['report']['runs13_removed']['W1']
    assert '13' in art['report']['prose'] and art['report']['deltas']['S2'][:2]==[[-13,1],[-13,1]]
    assert art['report']['deltas']['b'][0]!=[0,1] and 'Largest absolute b change' in art['report']['prose']
    assert all(k in art['rows'][1]['mask']['1'] for k in range(30,55))
    for lag in [4,5,8,9,32,33,64]:
        x=[0,1]+[2]*65;y=[0,3]+[4]*65;y[1+lag]=2
        aa=r.pairs_a([x,y],[0,1]);assert aa==r.pairs_b([x,y],[0,1]) and aa['C'][lag-1]==1
    for x,y in [([1]*80,[1]*80),([0]*80,[1]*80),([0,1,2,2],[0,3,4,4])]:
        a=r.pairs_a([x,y],[0,1]);assert a==r.pairs_b([x,y],[0,1]) and not sum(a['C'])
    a=r.pairs_a([[0,1]+[2]*70,[0,3]+[2]*70],[0,1]);assert a==r.pairs_b([[0,1]+[2]*70,[0,3]+[2]*70],[0,1]) and a['runs']==[[0,1,1,1,64]]
    a=r.pairs_a([[0,1,2,2],[0,3,2,2]],[0,1]);assert a['runs']==[[0,1,1,1,2]] and sum(a['O'])==2
    for bad in [records[:-1], records+[records[0]], records[:1]+records[:1]+records[2:]]:
        try:identity(bad)
        except (AssertionError,KeyError):pass
        else:raise AssertionError('bad identities accepted')
    for path in [('rows',0,'b','N'),('rows',0,'mask','0'),('rows',0,'pairs','S2'),('report','rankings','b'),('report','prose')]:
        z=json.loads(r.dump(art));q=z
        for k in path[:-1]:q=q[k]
        q[path[-1]]='corrupted';write(trial/'product.json',envelope(z))
        try:audit(trial)
        except AssertionError:pass
        else:raise AssertionError('rehashed corruption accepted')
    # A valid-looking subset-only/stale endpoint is rejected even after envelope rehash.
    z=json.loads(r.dump(art));z['rows'][1]['mask']['1']=[v for v in z['rows'][1]['mask']['1'] if v not in range(30,55)];write(trial/'product.json',envelope(z))
    try:audit(trial)
    except AssertionError:pass
    else:raise AssertionError('stale mask accepted')
    write(trial/'product.json',envelope(art));(trial/'report.txt').write_text('corrupted\n')
    try:audit(trial)
    except AssertionError:pass
    else:raise AssertionError('report corruption accepted')
    (trial/'report.txt').write_text(art['report']['prose']+'\n');audit(trial)
    elapsed=time.monotonic()-start
    # Includes projection serialization, two complete counts, audits, reporting and rebuild.
    elapsed_total=time.monotonic()-START_MONO
    assert 2*elapsed+1200+elapsed_total<10800
    out={'utc':utc(),'seed':459000001,'elapsed_seconds':elapsed,'forecast_twice_seconds':2*elapsed,'elapsed_since_start_seconds':elapsed_total,'reserve_seconds':1200,'cap_seconds':10800,'passed':True,'product_sha256':r.digest((trial/'product.json').read_bytes()),'report':art['report'],'controls':['serialized nine-body all ten sets and two reducers','full empty-directory rebuild and deterministic report','lags 4,5,8,9,32,33,64; clipped run and window endpoints','no returns, all equal, no LCP','13-run incident deletion and scalar effect in prose','fixed surviving endpoint and stale/subset mask rejection','missing and duplicate identifiers','rehashed scalar, mask, counter, ranking, report corruptions']}
    write(HERE/'PREFLIGHT.json',out);clock('synthetic passed');print('PREFLIGHT PASS',elapsed)

def extract(raw):
    obj=json.loads(raw);found=[]
    def visit(x,path):
        if isinstance(x,dict):
            if isinstance(x.get('values'),list) and all(type(a)==int for a in x['values']):found.append((path,x))
            else:
                for k,v in x.items():visit(v,path+[str(k)])
        elif isinstance(x,list):
            for k,v in enumerate(x):visit(v,path+[str(k)])
    visit(obj,[])
    assert len(found)==9, f'expected nine value-bearing records, found {len(found)}'
    # Use explicit names if present; otherwise declared canonical file order.
    mapping={}
    for path,item in found:
        possible=[item.get(k) for k in ('id','name','message','label')]+path
        candidates=[v.upper().replace(' ','') for v in possible if isinstance(v,str) and v.upper().replace(' ','') in r.NAMES]
        if candidates:
            assert len(set(candidates))==1 and candidates[0] not in mapping
            mapping[candidates[0]]=item
    if mapping:
        assert set(mapping)==set(r.NAMES)
        ordered=[mapping[n] for n in r.NAMES]
    else:ordered=[item for _,item in found]
    records=[{'id':n,'values':item['values'][1:]} for n,item in zip(r.NAMES,ordered)]
    identity(records);return records

def target():
    assert json.loads((HERE/'PREFLIGHT.json').read_bytes())['passed']
    assert json.loads((HERE/'FREEZE.json').read_bytes())['code']==code_pins()
    assert time.monotonic()-START_MONO+1200<10800
    clock('target marker')
    marker=GEN/'target_read_once.marker'
    with marker.open('x') as f:f.write(utc()+'\n')
    write(HERE/'PARTIAL.json',{'status':'marker created before target read','utc':utc()})
    raw=TARGET.read_bytes() # exactly one target open, no retries
    auth={'sha256':r.digest(raw),'bytes':len(raw),'utc':utc()};write(HERE/'INPUT_AUTH.json',auth)
    assert auth['sha256']=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08', 'published input authentication mismatch'
    records=extract(raw); del raw
    write(GEN/'projection.json',records)
    write(HERE/'PARTIAL.json',{'status':'target read and projection cached','utc':utc(),'auth':auth})
    frozen={}
    for name,sha in PINS.items():
        data=(PRIOR/name).read_bytes();assert r.digest(data)==sha
        frozen[name]=json.loads(data)
    bodies=identity(records);prefix={}
    for i in range(9):
        lengths=[]
        for j in range(i):
            d=0
            while d<min(len(bodies[i]),len(bodies[j])) and bodies[i][d]==bodies[j][d]:d+=1
            lengths.append(d)
        prefix[str(i)]=max(lengths,default=0)
    assert prefix==frozen['MASKS.json'][0]['prefix_cuts']
    p=witness(bodies,frozen['PASSAGES.json'],prefix)
    out=GEN/'target_sealed';art=persist(out,records,p);audit(out)
    masks=[x['primary_mask'] for x in frozen['MASKS.json']]
    assert all(row['mask']==mask for row,mask in zip(art['rows'],masks))
    b=float(r.F(*art['rows'][0]['b']['flat']));bc=float(r.F(*art['rows'][0]['bc']['flat']));c6=float(r.F(*art['rows'][0]['b']['cross']));s2=art['rows'][0]['pairs']['S2']
    assert abs(b-110.9041095890411)<1e-10 and abs(bc-92.26900584795321)<1e-10 and abs(c6-32.50913242009129)<1e-10 and s2==66 and sum(art['rows'][0]['pairs']['O'][:32])==1152,(b,bc,c6,s2)
    seal={'utc':utc(),'product_sha256':r.digest((out/'product.json').read_bytes()),'report_sha256':r.digest((out/'report.txt').read_bytes()),'projection_sha256':r.digest((GEN/'projection.json').read_bytes()),'witnesses':18,'baseline':{'b':b,'bc':bc,'C6':c6,'S2':s2},'mask_match':True}
    write(HERE/'SEAL.json',seal);clock('target sealed');print('TARGET SEALED',seal)

def code_pins():
    return {n:r.digest((HERE/n).read_bytes()) for n in ['recount.py','runner459.py','PREACCESS.md']}

def freeze():
    assert json.loads((HERE/'PREFLIGHT.json').read_bytes())['passed']
    write(HERE/'FREEZE.json',{'utc':utc(),'code':code_pins(),'witness_pins':PINS,'marker':'generated/target_read_once.marker','baseline_rounding':'b/bc/C6 tolerance 1e-10 against canonical unrounded published values','settings':'one worker; unchanged fixed selectors, masks, exact rational statistics; no fit'})
    clock('freeze')

def rebuild_target():
    clock('empty rebuild start');seal=json.loads((HERE/'SEAL.json').read_bytes());records=json.loads((GEN/'projection.json').read_bytes());assert seal['projection_sha256']==r.digest((GEN/'projection.json').read_bytes())
    p=json.loads((GEN/'target_sealed'/'passages.json').read_bytes());out=GEN/'empty_rebuild';assert not out.exists()
    rebuild(out,records,p);audit(out)
    for name in ['product.json','report.txt','projection.json','passages.json']:
        assert (out/name).read_bytes()==(GEN/'target_sealed'/name).read_bytes()
    write(HERE/'REBUILD.json',{'utc':utc(),'status':'identical','product_sha256':r.digest((out/'product.json').read_bytes()),'files':['projection.json','passages.json','product.json','report.txt']});clock('empty rebuild passed')

# macOS does not sleep in this environment. Frozen measured cap starts at 03:36:55 UTC.
START_MONO=time.monotonic()-(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T03:36:55+00:00')).total_seconds()
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['synthetic','freeze','target','rebuild']);args=ap.parse_args()
    {'synthetic':synthetic,'freeze':freeze,'target':target,'rebuild':rebuild_target}[args.stage]()
