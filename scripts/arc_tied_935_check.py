"""Independent935 seed/source/physical/framing/seal audit; no production imports."""
import os
for name in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS']:os.environ[name]='1'
import json,hashlib,time,random,math,re,datetime
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'results/arc_tied_actions_20261102';G=D/'generated'
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i]) for i in range(9)]
def rd(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def legal(k):
    r=k['read'];assert len(r)==27 and len(set(r))==27 and all(0<=q<83 and (q+1)%83 not in r for q in r)
    assert sum((r[(j+1)%27]-r[j])%83 for j in range(27))==83
    assert sorted(k['D'])==list(range(83))
    X=set(sorted(r)[:14]);Y=set(sorted(set(range(83))-set(r))[:13])
    assert len(k['swaps'])==27
    for row in k['swaps']:
        assert len(row)==6 and len(set(sum(row,[])))==12
        assert all(x in X and y in X and x!=y for x,y in row[:3])
        assert all(x in Y and y in Y and x!=y for x,y in row[3:])
def physical(k,pt):
    legal(k);out=[]
    for body in pt:
        positions=[k['D'].index(c) for c in range(83)];tape=[]
        for t,v in enumerate(body):
            assert 0<=v<27
            site=k['read'][(v+sum(body[max(0,t-3):t])+min(t,3))%27]
            tape.append(positions.index(site))
            perm=list(range(83))
            if t>=3:
                for x,y in k['swaps'][body[t-3]]:perm[x]=y;perm[y]=x
            positions=[perm[(q+82)%83] for q in positions]
        out.append(tape)
    return out

def geom(p):
    c=p['cipher'];assert list(map(len,c))==L
    a=[]
    for h in p['passages']:
        x=c[h['i']][h['start']:h['end']];y=c[h['j']][h['other_start']:h['other_end']]
        a.append(all((u==v)==(y[i]==y[j]) for i,u in enumerate(x) for j,v in enumerate(x)))
    b=[c[i][:f]==c[j][:f] and c[i][f]!=c[j][f] for i,j,f in p['tree']]
    assert len(a)==18 and sum(a)==18 and len(b)==36 and sum(b)==36
    assert all(x!=y for body in c for x,y in zip(body,body[1:]))
    return dict(passages=18,openings=36,no_doubles=True)

def groups(p,context=0):
    par=list(range(1027))
    def find(x):
        while par[x]!=x:x=par[x]
        return x
    def merge(x,y):
        x,y=find(x),find(y);par[max(x,y)]=min(x,y)
    for i,j,f in p['tree']:
        for t in range(f):merge(OFF[i]+t,OFF[j]+t)
    for h in p['passages']:
        for t in range(-context,h['length']):merge(OFF[h['i']]+h['start']+t,OFF[h['j']]+h['other_start']+t)
    out={}
    for q in range(1027):out.setdefault(find(q),[]).append(q)
    return list(out.values())

def keyseed(seed):
    rng=random.Random(seed);cuts=[0]+sorted(rng.sample(range(1,56),26))+[56]
    reads=[rng.randrange(83)]
    for lo,hi in zip(cuts[:-2],cuts[1:-1]):reads.append((reads[-1]+hi-lo+1)%83)
    X=sorted(reads)[:14];Y=sorted(set(range(83))-set(reads))[:13]
    deck=list(range(83));rng.shuffle(deck);swaps=[]
    for letter in range(27):
        row=[]
        for pool in [X,Y]:
            picked=rng.sample(pool,6);row += [[picked[j],picked[j+1]] for j in [0,2,4]]
        swaps.append(row)
    return dict(read=reads,D=deck,swaps=swaps)

TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
def regenerate_source(p,truth):
    src=truth['source'];text=(G/'books'/f'text{src["book"]}.txt').read_text();rng=random.Random(src['seed']);cache={}
    def choose(n,trailing,exclude):
        k=n,trailing
        if k not in cache:
            starts=[]
            for s,ch in enumerate(text):
                if ch==' ' or (s and text[s-1]!=' '):continue
                e=s+n
                if e>=len(text):continue
                if (text[e-1]==' ') if trailing else (text[e-1]!=' ' and text[e]==' '):starts.append(s)
            cache[k]=starts
        starts=[s for s in cache[k] if ABC.index(text[s]) not in exclude]
        s=rng.choice(starts);return text[s:s+n],dict(book=src['book'],offset=s,length=n,trailing_space=trailing)
    for attempt in range(100):
        texts=['']*9;windows=[]
        def grow(node,start,exclude=()):
            if type(node)==int:ids=[node];end=L[node];children=[];trailing=False
            else:ids,end,children=node;trailing=True
            fragment,w=choose(end-start,trailing,exclude)
            for b in ids:texts[b]+=fragment;windows.append(dict(body=b,target_start=start,**w))
            used=[]
            for child in children:used.append(grow(child,end,used))
            return ABC.index(fragment[0])
        grow(TOPO,0);base=[[ABC.index(c) for c in s] for s in texts];flat=sum(base,[]);projected=flat[:]
        for g in groups(p,3):
            for q in g:projected[q]=flat[min(g)]
        pt=[projected[o:o+n] for o,n in zip(OFF,L)]
        if any(pt[i][f]==pt[j][f] for i,j,f in p['tree']):continue
        assert pt==src['pt'] and base==src['base'] and windows==src['windows'] and attempt+1==src['attempts']
        return dict(seed=src['seed'],book=src['book'],source_seed_replayed=True,key_seed_replayed=True)
    raise AssertionError('source regeneration cap')

def bank_count(p):
    # Independent component extraction from the supplied PUBLIC maps, including
    # donor maps on the null, followed by exact cycle-independent-set DP.
    adj={q:set() for q in range(83)}
    for action in p['fixed']['actions_partial'].values():
        for q,v in enumerate(action):
            if q!=v:adj[q].add(v);adj[v].add(q)
    components=[];seen=set()
    for q in range(83):
        if not adj[q] or q in seen:continue
        group={q};todo=[q];seen.add(q)
        while todo:
            for v in adj[todo.pop()]:
                if v not in seen:seen.add(v);group.add(v);todo.append(v)
        components.append(group)
    assert sorted(map(len,components))==[13,14]
    X=next(g for g in components if len(g)==14);Y=next(g for g in components if len(g)==13);xmax=max(X);ymax=max(Y)
    force_in=X|{q for q in range(ymax+1) if q not in Y}
    force_out=Y|{q for q in range(xmax+1) if q not in X}
    assert not force_in.intersection(force_out)
    @lru_cache(None)
    def f(q,left,previous,first):
        if q==83:return int(left==0 and not(previous and first))
        if left<0 or left>83-q:return 0
        total=0
        if q not in force_in:total+=f(q+1,left,0,first)
        if not previous and q not in force_out:total+=f(q+1,left-1,1,1 if q==0 else first)
        return total
    total=f(0,27,0,0)*27;assert total>0
    return dict(compatible_ordered_banks=str(total),remaining_bank_bits=math.log2(total))

def readable(pt):
    import collections,numpy as np
    folder=ROOT/'results/small_key_longjob_20261102/generated/pins/books'
    words=[(folder/f'text{b}.txt').read_text().split() for b in [11,84]]
    un=collections.Counter(w for ws in words for w in ws);bi=collections.Counter(pair for ws in words for pair in zip(ws,ws[1:]));lp=np.load(folder/'lm27.npy')
    total=sum(un.values());V=len(un);score=uni=llr=0.;oov=pairs=ascending=tri=repeat=0
    for body in pt:
        for t in range(3,len(body)):score+=float(lp[((body[t-3]*27+body[t-2])*27+body[t-1])*27+body[t]])
        ws=[w for w in ''.join(ABC[v] for v in body).split(' ')[1:-1] if w]
        triples=list(zip(ws,ws[1:],ws[2:]));tri+=len(triples);repeat+=len(triples)-len(set(triples))
        for w in ws:
            uni-=math.log((un[w]+.1)/(total+.1*(V+1)));oov+=len(w) if w not in un else 0
        for u,v in zip(ws,ws[1:]):
            pairs+=1;ascending+=u<=v;prob=(un[v]+.1)/(total+.1*(V+1));llr+=math.log((bi[u,v]+prob)/(un[u]+1.)/prob)
    return score>=-2007.5453470565105 and uni+2*oov<=2076.646370214399 and llr/max(1,pairs)>=-2.5039815487179156 and repeat/max(1,tri)<=.07380952380952381 and ascending/max(1,pairs)<=.6561797752808989

def run():
    tic=time.monotonic();packets=[];sats=[];jobs=rd(D/'ANCHOR_INPUTS.json')['jobs']
    r0p=rd(G/'cohorts/r0_replay/inputs/r0_replay_N83_0.json');r0t=rd(G/'cohorts/r0_replay/answers/r0_replay_N83_0.json');r0z=rd(G/'R0_replay.json')
    canonical_r0=dict(r0p,id='r0pilot_N83_0');assert hashlib.sha256(canon(canonical_r0).encode()).hexdigest()=='3a74b91a4f5404532c95739624897e151d335804276963f60d6439523381ac48'
    assert r0z['status']=='SAT' and r0z['plaintext']==r0t['source']['pt']
    assert physical(r0t['key'],r0z['plaintext'])==r0p['cipher']
    maps=[]
    for pairs in r0t['key']['swaps']:
        a=list(range(83))
        for x,y in pairs:a[x]=y;a[y]=x
        maps+=a
    assert maps==r0z['T']
    historical=geom(rd(rd(D/'STAGE0.json')['framed_packet']['input']['path']))
    for job in jobs:
        assert sha(job['input']['path'])==job['input']['sha256'] and sha(job['truth']['path'])==job['truth']['sha256']
        p=rd(job['input']['path']);truth=rd(job['truth']['path']);k=keyseed(truth['source']['seed']+935000000000)
        assert all(k[n]==truth['key'][n] for n in k)
        assert physical(truth['key'],truth['source']['pt'])==p['cipher']
        assert sha(job['input']['path'])==job['input']['sha256']
        assert hashlib.sha256(canon(groups(p)).encode()).hexdigest()==p['class_digest']
        packets.append(dict(id=job['id'],**geom(p),**regenerate_source(p,truth),**bank_count(p)))
    seals=[rd(D/'ANCHOR_SEAL.json')]
    if (D/'RESIDUAL_SEAL.json').exists():seals.append(rd(D/'RESIDUAL_SEAL.json'))
    rows=rd(D/'ANCHOR.json')['rows']+ (rd(D/'RESIDUAL.json')['rows'] if (D/'RESIDUAL.json').exists() else [])
    for seal in seals:
        assert seal['before_grading']
        for pin in seal['outputs']:assert sha(pin['path'])==pin['sha256']
    for row in rows:
        pin=row['output'];assert sha(pin['path'])==pin['sha256'];z=rd(pin['path']);p=rd(z['input']['path'])
        assert sha(z['input']['path'])==z['input']['sha256'];geom(p)
        assert all(v<0 for body in p['crib'] for v in body)
        assert not p['fixed']['D_partial'] and len(p['fixed']['actions_partial'])==27
        assert len(p['fixed']['read_partial'])==(27 if row['id'].endswith('_readers') else 0)
        if z['status']=='SAT':
            k=z['key'];pt=z['plaintext'];assert physical(k,pt)==p['cipher']
            for j,expected in p['fixed']['actions_partial'].items():
                action=list(range(83))
                for x,y in k['swaps'][int(j)]:action[x]=y;action[y]=x
                assert action==expected
            for j,v in p['fixed']['read_partial'].items():assert k['read'][int(j)]==v
            flat=sum(pt,[]);assert all(len({flat[q] for q in g})==1 for g in groups(p))
            assert all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in p['tree'])
            truth=rd(G/'answers'/f'{p["id"]}.json');target=truth['source']['pt']
            diffs=[[b,j,u,v] for b,(x,y) in enumerate(zip(target,pt)) for j,(u,v) in enumerate(zip(x,y)) if u!=v]
            assert diffs==row['grade']['differences'] and 1027-len(diffs)==row['grade']['correct']
            assert readable(pt)==row['grade']['readable']
            sats.append(dict(id=row['id'],characters=1027,correct=1027-len(diffs),reencryption=True,equivalence=True,readable=readable(pt)))
    pins=rd(D/'PINS.json')['files']
    for pin in pins:assert sha(pin['path'])==pin['sha256']
    freeze=rd(D/'ANCHOR_FREEZE.json')
    for pin in freeze['files']+[freeze['protocol'],freeze['native'],freeze['inputs']]:assert sha(pin['path'])==pin['sha256']
    result=dict(passed=True,production_imports=False,R0=dict(characters=1027,exact=True,reencryption=True,actions_exact=True),historical931_framing=historical,packets=packets,SAT_witnesses=sats,pins_unchanged=len(pins),seconds=time.monotonic()-tic)
    write(D/'CHECK.json',result)
    with (D/'MACHINE.jsonl').open('a') as f:f.write(canon(dict(stage='independent_check',seconds=time.monotonic()-tic))+'\n')
    print(canon(result))
if __name__=='__main__':run()
