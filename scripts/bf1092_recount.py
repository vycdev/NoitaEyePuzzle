"""Independent step1092 receipt census and forward card-deck certification."""
import os,sys,json,hashlib,random,itertools,collections,datetime
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/bankfirst_1092_20261106';G=ROOT/'generated/bf1092'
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
    actions=[]
    for row in sw:
        perm=list(range(83))
        for x,y in row:perm[x]=y;perm[y]=x
        actions.append([(perm[p]+1)%83 for p in range(83)])
    return dict(N=83,A=27,S=[(p+1)%83 for p in range(83)],read=rr,D=D,X=X,Y=Y,swaps=sw,U=actions,delay=3)
def main():
    frozen=rd(R/'BANKFIRST1092.json')
    for z in frozen['files']+[frozen['binary'],frozen['build'],frozen['pins'],frozen['reservations']]+frozen['controls']:pincheck(z)
    for z in rd(R/'PINS1092.json')['files']+rd(R/'PINS1092.json')['packets']:pincheck(z)
    ledger=[json.loads(s) for s in (R/'CALLS1092.jsonl').read_text().splitlines()]
    names=set();byname={};sat_characters=0;sat_witnesses=0;counts=collections.Counter();caps=[]
    for row in ledger:
        assert row['name'] not in names;names.add(row['name']);byname[row['name']]=row
        p=rd(pincheck(row['input']));z=rd(pincheck(row['output']));counts[(row['kind'],z['status'])]+=1
        seal=G/row['kind']/(row['name']+'.seal.json');assert rd(seal)==row
        if z['status']=='SAT':sat_characters+=verify(p,z);sat_witnesses+=1
        if z['status']=='UNKNOWN':caps.append(dict(name=row['name'],seconds=row['seconds'],cap=row['cap_seconds']))
    pilot=rd(R/'PILOT1092.json');assert len(pilot['rows'])==3
    outcome_rows=list(pilot['rows'])
    for name in ('FULLTEXT1092','LADDER1092'):
        if (R/(name+'.json')).exists():outcome_rows+=rd(R/(name+'.json'))['rows']
    for row in outcome_rows:
        assert row['call']==byname[row['name']]
        z=rd(ROOT/row['call']['output']['path'])
        assert (row['status'] in ('RECOVERED','SAT_ALTERNATE','WRONG_ORIGIN_SAT','WRONG_CRIB_VALID_KEY'))==(z['status']=='SAT')
        if z['status']=='SAT':assert row['reencryption']
        if row['status']=='RECOVERED':
            if row['name'].startswith('pilot_'):
                i=int(row['name'][-1]);ap=ROOT/f'results/joint_long_964_20261103/generated/answers/plant{i}.json'
            else:ap=G/'fresh_answers'/f'plant{row["plant"]}.json'
            true=rd(ap)['source']['pt'];correct=sum(x==y for x,y in zip(sum(true,[]),sum(z['plaintext'],[])))
            assert row['correct']==correct and correct>=.98*1027
    if (R/'FULLTEXT1092.json').exists():
        full=rd(R/'FULLTEXT1092.json');tr=[z for z in full['rows'] if z['arm']=='KL' and not z['wrong_origin']];wrongs=[z for z in full['rows'] if z['wrong_origin']]
        assert len(full['rows'])==12 and len(tr)==len(wrongs)==4
        assert full['passed']==(sum(z['status']=='RECOVERED' for z in tr)>=3 and sum(z['status']=='UNSAT' for z in wrongs)>=3)
        assert full['recovered_plants']==[z['plant'] for z in tr if z['status']=='RECOVERED']
    if (R/'LADDER1092.json').exists():
        ladder=rd(R/'LADDER1092.json');previous=None
        for rung in ladder['reached']:
            if previous is not None:assert ladder['recoveries'][previous]>0
            reached=[z for z in ladder['rows'] if z['rung']==rung]
            assert sum(z['wrong_crib'] for z in reached)==1
            assert ladder['recoveries'][rung]==sum(not z['wrong_crib'] and z['status']=='RECOVERED' for z in reached)
            assert all(z['status']!='WRONG_CRIB_VALID_KEY' for z in reached)
            previous=rung
    expected=sum(z['role']=='failing' and z['status']=='RECOVERED' for z in pilot['rows'])>=1 and all(z['status']=='RECOVERED' for z in pilot['rows'] if z['role']=='regression')
    assert expected==pilot['passed']
    assert len(ledger)==6+len(outcome_rows),('CALL_RECOUNT_MISMATCH',len(ledger),len(outcome_rows))
    packet_checks=[]
    for i in range(2):
        p=rd(ROOT/f'results/joint_long_964_20261103/generated/inputs/plant{i}.json');t=rd(ROOT/f'results/joint_long_964_20261103/generated/answers/plant{i}.json')
        assert encode(t['key'],t['source']['pt'])==p['cipher'];rebuilt=keyseed(t['source']['seed']+100000)
        assert rebuilt['read']==t['key']['read'] and rebuilt['swaps']==t['key']['swaps'];packet_checks.append(dict(id=f'plant{i}',characters=1027,source_seed=t['source']['seed'],key_seed_replay=True,physical=True))
    fresh=[]
    if (R/'FRESH_PLANTS1092.json').exists():
        for row in rd(R/'FRESH_PLANTS1092.json')['plants']:
            p=rd(pincheck(row['input']));t=rd(pincheck(row['answer']));assert encode(t['key'],t['source']['pt'])==p['cipher']
            assert p['crib']==t['source']['pt'];k=keyseed(t['seeds']['key_seeds']);rng=random.Random(t['seeds']['naming_seeds']);aa=rng.randrange(1,83);bb=rng.randrange(83);k['D']=[(aa*q+bb)%83 for q in range(83)];assert k==t['key']
            fresh.append(dict(plant=row['plant'],book=row['book'],characters=1027,key_naming_seed_replay=True))
    oracle=rd(R/'ORACLES1092.json');bankctl=rd(R/'BANK_PARTITION_CONTROLS1092.json')
    assert oracle['passed'] and bankctl['passed']
    oracle_calls=sum(z[arm]['solver_calls'] for z in oracle['reduced_deck']['cases'] for arm in ('baseline','transport'))
    result=dict(reduced_class_cases=len(oracle['reduced_deck']['cases']),CP_SAT_solver_calls=oracle_calls,matching_unit_cases=oracle['matching']['cases'],bank_partition_unit_cases=bankctl['cases'],passed=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),calls=len(ledger),controlled_calls=6,benchmark_calls=len(outcome_rows),counts={f'{k[0]}/{k[1]}':v for k,v in counts.items()},caps=caps,sat_witnesses=sat_witnesses,sat_characters=sat_characters,independent_forward_reencryption=True,pilot_pass=expected,historical_packets=packet_checks,fresh_packets=fresh,owner_gate_credit=0,readable_unknown_text=False,eye_access=False)
    wr(R/'RECOUNT1092.json',result);print(canonical(result))
if __name__=='__main__':main()
