from rt1023_common import *
from rt1023_run import *
import itertools, random

def oracle(d):
    n,a=d['n'],d['a'];ans=set();rs=readers(n,a)
    for x,k in itertools.product(d['domains'][0],d['domains'][1]):
        dest=[]
        for l in range(a):
            p=action(n,a,x,k,l);dest.append([p.index(i) for i in range(n)])
        for q in itertools.permutations(range(n)):
            if any(v>=0 and q[g]!=v for g,v in enumerate(d.get('q',[-1]*n))):continue
            good=True
            for j,body in enumerate(d['ct']):
                pos=list(q)
                for i,g in enumerate(body):
                    site=pos[g]
                    if site not in rs:good=False;break
                    l=rs.index(site)
                    if i<len(d['cr'][j]) and d['cr'][j][i]!=l:good=False;break
                    pos=[dest[l][v] for v in pos]
                if not good:break
            if good:ans.add((x,k,q))
    return ans

checkpoint('stage1_controls_start')
comparisons=[];first=None
for i in range(12):
    rng=random.Random(1023100000+i);q=list(range(7));rng.shuffle(q);w=[rng.randrange(2),rng.randrange(2),0,0]
    pt=[[rng.randrange(2) for _ in range(8)] for _ in range(2)]
    ct=physical(7,2,w,q,text=pt)[1]
    d={'n':7,'a':2,'ct':ct,'cr':[b[:i%3] for b in pt],'domains':[[0,1],[0,1],[0],[0]]}
    expected=oracle(d)
    name=f'tiny_{i:02}'
    if (GEN/f'SEAL_{name}.json').exists():
        rec=read(GEN/f'SEAL_{name}.json');assert sha(rec['output']['path'])==rec['output']['sha256'];rows=[json.loads(z) for z in Path(rec['output']['path']).read_text().splitlines()]
    else:rows,rec=run(name,d,cap=30,limit=0,enum=True)
    got={(r['keyword'][0],r['keyword'][1],tuple(r['q'])) for r in rows if r['type']=='witness'}
    assert rec['status']=='COMPLETE' and got==expected,('FAILED_CONTROL',i,len(got),len(expected))
    comparisons.append({'seed':1023100000+i,'keys':len(got),'nodes':rec['nodes'],'agrees':True})
    if first is None and expected:first=(d,expected)
write(OUT/'REDUCED_CONTROLS1023.json',{'status':'PASS','comparisons':comparisons,'nominal_keys':sum(r['keys'] for r in comparisons)})

# Every original emitted witness, including reduced unused-site permutations.
witnesses=[];input_pins=[];output_pins=[]
for line in (HIST/'generated/CALLS1019.jsonl').open():
    call=json.loads(line)
    if not call.get('keys'):continue
    inp=HIST/'generated/inputs'/f"{call['name']}.in";out=HIST/'generated/outputs'/f"{call['name']}.jsonl"
    d=parse_old(inp);input_pins.append(pin(inp));output_pins.append(pin(out))
    for row in map(json.loads,out.read_text().splitlines()):
        if row.get('type')!='witness':continue
        pt,enc=physical(d['n'],d['a'],row['keyword'],row['q'],ct=d['ct'])
        assert enc==d['ct'] and all(p[:len(c)]==c for p,c in zip(pt,d['cr']))
        assert physical(d['n'],d['a'],row['keyword'],row['q'],text=pt)[1]==d['ct']
        witnesses.append({'call':call['name'],'characters':sum(map(len,pt)),'reencrypts':True})
assert len(witnesses)==35
write(OUT/'WITNESS_REPLAY1023.json',{'status':'PASS','witnesses':witnesses,'total_characters':sum(r['characters'] for r in witnesses),'input_pins':input_pins,'output_pins':output_pins})

# Full action-byte audit, independent construction rather than imported tables.
action_checks=[]
for a in [2,27,30]:
    n=7 if a==2 else 83;p=LMROOT/f'generated/A{a}_N{n}.actions'
    b=bytes(v for x in range(a) for k in range(a) for l in range(a) for v in action(n,a,x,k,l))
    assert b==p.read_bytes()
    action_checks.append({'A':a,'bytes':len(b),'matches':True,'sha256':hashlib.sha256(b).hexdigest()})

# Three faults, with an actual omitted-keyword search.
d,expected=first;x=next(iter(expected))[0];fault={**d,'domains':[[v for v in [0,1] if v!=x],[0,1],[0],[0]]}
if (GEN/'SEAL_fault_dropped_keyword.json').exists():
    rec=read(GEN/'SEAL_fault_dropped_keyword.json');assert sha(rec['output']['path'])==rec['output']['sha256'];rows=[json.loads(z) for z in Path(rec['output']['path']).read_text().splitlines()]
else:rows,rec=run('fault_dropped_keyword',fault,cap=30,limit=0,enum=True)
got={(r['keyword'][0],r['keyword'][1],tuple(r['q'])) for r in rows if r['type']=='witness'}
assert got=={r for r in expected if r[0]!=x} and got!=expected
sample=read(HIST/'generated/inputs/gate_A27_p0_plant.json');answer=read(HIST/'generated/answers/gate_A27_p0.json')
q=answer['q'][:];q[0]=q[1]
try:physical(83,27,answer['w'],q,ct=sample['ct']);raise AssertionError('fault missed')
except ValueError:pass
try:bad=physical(83,27,answer['w'],answer['q'],text=answer['text'],reset=False)[1];assert bad!=sample['ct']
except ValueError:pass

# Construct an equivalent leading-symbol key using identical post-emission card positions.
certs=[]
for a in [27,30]:
    i=0 if a==27 else 1
    d=read(HIST/f'generated/inputs/gate_A{a}_p{i}_plant.json');ans=read(HIST/f'generated/answers/gate_A{a}_p{i}.json')
    exact=grade(83,a,d['ct'],ans['w'],ans['q'],ans);assert exact['owner_pass'] and exact['correct']==1027
    lead=ans['text'][0][0];assert all(t[0]==lead for t in ans['text'])
    rs=readers(83,a);old=action(83,a,*ans['w'][:2],lead);after=old.index(rs[lead]);alt=None
    for b in range(a):
        p=action(83,a,*ans['w'][:2],b)
        if b!=lead and p.index(rs[b])==after:alt=(b,p);break
    assert alt is not None
    b,p=alt;q=[p[old.index(s)] for s in ans['q']]
    cert=grade(83,a,d['ct'],ans['w'],q,ans)
    assert cert['owner_pass'] and cert['correct']==1018 and cert['leading_only']
    certs.append({'A':a,'exact':exact,'equivalent':cert,'leading_before':lead,'leading_after':b,'same_post_first_positions':True})
write(OUT/'CONTROLS1023.json',{'status':'PASS','reduced':12,'faults_caught':3,'historical_witnesses':35,'action_checks':action_checks,'owner_grader':certs,'faults':['dropped_keyword_actual_search','nonbijective_naming','omitted_reset']})
checkpoint('stage1_complete',reduced=12,faults=3,witnesses=35)
