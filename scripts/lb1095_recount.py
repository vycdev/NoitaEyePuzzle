"""Independent step1092 receipt census and forward card-deck certification."""
import os,sys,json,hashlib,random,itertools,collections,datetime
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/latentbank_1095_20261106';G=ROOT/'generated/lb1095'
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
def reduced_census(p):
    n=5;a=2;result=set();key_count=0
    for r in itertools.permutations(range(n),a):
        if any((q+1)%n in r for q in r):continue
        X=sorted(r);Y=sorted(set(range(n))-set(r))
        for yp in itertools.product(list(itertools.combinations(Y,2)),repeat=a):
            swaps=[[[X[0],X[1]],list(pair)] for pair in yp]
            for deck0 in itertools.permutations(range(n)):
                decoded=[];valid=True
                for tape in p['cipher']:
                    deck=list(deck0);text=[]
                    for t,face in enumerate(tape):
                        position=deck.index(face)
                        if position not in r:valid=False;break
                        text.append((r.index(position)-sum(text[max(0,t-3):t])-min(t,3))%a)
                        deck=deck[1:]+deck[:1]
                        if t>=3:
                            for x,y in swaps[text[t-3]]:deck[x],deck[y]=deck[y],deck[x]
                    if not valid:break
                    decoded.append(text)
                if not valid:continue
                if any(v>=0 and v!=decoded[b][t] for b,row in enumerate(p['crib']) for t,v in enumerate(row)):continue
                flat=sum(decoded,[])
                if any(len({flat[q] for q in g})!=1 for g in classes(p)):continue
                key_count+=1;result.add(tuple(flat))
    return result,key_count

def main():
    from lb1095_common import clock,pin,write
    clock('stage5_before')
    ledger=[json.loads(s) for s in (R/'CALLS1095.jsonl').read_text().splitlines()]
    names=set();counts=collections.Counter();sat=0;chars=0;byname={};rows=[]
    for row in ledger:
        assert row['name'] not in names;names.add(row['name']);byname[row['name']]=row
        p=rd(pincheck(row['input']));z=rd(pincheck(row['output']));counts[z['status']]+=1
        assert rd(G/row['kind']/(row['name']+'.seal.json'))==row
        if z['status']=='SAT':sat+=1;chars+=verify(p,z)
        rows.append(dict(name=row['name'],status=z['status'],seconds=row['seconds'],max_depth=z.get('max_depth'),open_latent=z.get('deepest_open_latent_classes')))
    reduced=[]
    for rep in range(4):
        combined=set()
        for origin in range(5):
            seal=byname[f'reduced{rep}_origin{origin}_r1'];p=rd(ROOT/seal['input']['path']);z=rd(ROOT/seal['output']['path']);assert z['status']=='ENUMERATED'
            combined.update(tuple(v) for v in z['class_set'])
        expected,key_count=reduced_census(p);assert combined==expected
        source=rd(R/'REDUCED_CONTROLS1095.json')['cases'][rep];assert source['class_set_sha256']==dig(sorted(expected))
        reduced.append(dict(case=rep,class_count=len(expected),legal_keys=key_count,class_set_sha256=dig(sorted(expected))))
    glyph=rd(ROOT/byname['fault_glyph']['output']['path']);plant=rd(ROOT/'generated/bf1092/fresh_answers/plant0.json')['source']['pt']
    differences=[dict(body=b,position=t,planted=plant[b][t],returned=v) for b,row in enumerate(glyph['plaintext']) for t,v in enumerate(row) if v!=plant[b][t]]
    assert len(differences)==1 and differences[0]['body']==0 and differences[0]['position']==97
    assert glyph['key']['read']==rd(ROOT/'generated/bf1092/fresh_answers/plant0.json')['key']['read']
    pins=rd(R/'PINS1095.json')
    for row in pins['files']+pins['packets']:pincheck(row)
    assert len(ledger)==29 and counts==dict(FAILED_CONTROL=1,ENUMERATED=20,SAT=5,UNSAT=3)
    write(R/'RECOUNT1095.json',dict(passed=True,meaning='Receipt integrity and independent replay pass; campaign controls remain FAILED_CONTROL.',calls=len(ledger),benchmark_calls=0,counts=dict(counts),sat_witnesses=sat,sat_characters=chars,reduced_class_sets=reduced,glyph_differences=differences,glyph_legal_for_modified_cipher=True,rows=rows,owner_gate_credit=0,readable_unknown_text=False,eye_access=False))
    clock('stage5_recount_checkpoint',calls=len(ledger),sat_characters=chars,campaign='FAILED_CONTROL')
if __name__=='__main__':main()
