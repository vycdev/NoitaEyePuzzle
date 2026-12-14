"""W680 paired screen. Run from repository root with -B and the eyeloop venv."""
import csv
import hashlib
import itertools as it
import json
import math
from pathlib import Path
import re
import sys
import time
from collections import Counter

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "W678"))
sys.path.insert(0, str(HERE.parent / "W672"))
import w678_links as prior
import replay
from decks import deck_from, SEED, P

OUT = Path('results/work/W680')
DATA = Path('data/derived')
BOOKS = [Path('data/reference_texts/kalevala_' + suffix + '.txt')
         for suffix in ('english_pg5186', 'finnish_pg7000')]
ALPH = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ' + extra + ' ' for extra in ('', 'ÅÄÖ')]
FAMS = ('gak', 'pos', 'shared_1', 'swap1_50')
LANG = ('EN', 'FI')
N = 1024
ID = bytes(range(83))
REST = bytes(range(83, 256))
LENS = (98,102,117,101,136,123,118,119,113)
CP = (24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
PAIRS = list(it.combinations(range(9),2))
PREF = np.zeros((9,9),int)
for (i,j),k in zip(PAIRS, CP):
    PREF[i,j] = PREF[j,i] = k
COPY = [(0,0,[])]
for i in range(1,9):
    k = max(PREF[i,:i]).item()
    sibs = [j for j in range(i) if PREF[i,j] == k]
    COPY.append((sibs[0], k, sibs))
# For a row visited after W2 and its predecessors only novel suffixes add trie edges.
KEEP = [i for i in range(9) if i != 3]
CUT = {i:max(1,max(int(PREF[i,j]) for j in [3]+KEEP[:n])) for n,i in enumerate(KEEP)}

def dump(filename, x):
    (OUT/filename).write_text(json.dumps(x, indent=2, allow_nan=False)+'\n')

def digest(b):
    return hashlib.sha256(b).hexdigest()

def lcp(a,b):
    return next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y), min(len(a),len(b)))

def tree(msgs):
    assert tuple(map(len,msgs)) == LENS
    assert tuple(lcp(msgs[i],msgs[j]) for i,j in PAIRS) == CP

def by_cycles(deck):
    # Rebuild M[b] as an offset in b's own cycle, without exponentiating.
    table = np.zeros((6,83), int)
    remaining = set(range(83))
    while remaining:
        x = min(remaining)
        cyc = []
        while x in remaining:
            remaining.remove(x)
            cyc.append(x)
            x = deck[x]
        assert x == cyc[0]
        for j,y in enumerate(cyc):
            table[:,y] = [cyc[(j+t)%len(cyc)] for t in (1,-1,2,-2,3,-3)]
    return table

def setup():
    D,h = deck_from(SEED,'round')
    F,_ = deck_from(SEED,'trunc')
    assert SEED == 234899046 and h == 278659395
    # Draw modulo p by two independent routes, then replay by reversing destinations.
    assert replay.shuffle(replay.draws(replay.BASE), replay.ALL) == D
    steps = []
    for t in range(1,83):
        s = SEED*pow(16807,t,P)%P
        n = 84-t
        steps.append((n-1,divmod(2*(n-1)*s+P,2*P)[0],n*s//P))
    def rev(m,col):
        positions=list(range(83))
        for step in steps[:m][::-1]:
            i,j=step[0],step[col]
            positions[i],positions[j]=positions[j],positions[i]
        return [positions.index(i) for i in range(83)]
    d9=rev(9,1)
    assert rev(82,1)==D and rev(82,2)==F
    s9=SEED*pow(16807,9,P)%P
    assert s == h
    x=234899046
    check=list(range(83))
    for j in range(82,0,-1):
        hi,lo = divmod(x,127773)
        x = (16807*lo-2836*hi)%P
        k = (j*x + P//2)//P
        check[j],check[k]=check[k],check[j]
        if j==74:
            assert x==s9 and check==d9
    assert x==h and check==D
    maps=np.stack(prior.maps_from(D,F))
    via_cycles=np.vstack([by_cycles(deck) for deck in (D,F)])
    assert np.array_equal(maps,via_cycles)
    W = np.zeros((83,83),int)
    for row in via_cycles:
        W[row,np.arange(83)] += 1
    assert np.array_equal(W,W.T) and W.sum()==996
    return bytes(D), bytes(F), bytes(d9), s9, h, maps, via_cycles, W

D,F,D9,S9,H,MAPS,CYC,W=setup()

def recount(lines):
    # Distinct prefix nodes are the adjacent edges in each new suffix,
    # even when the previous pair of symbols has occurred many times.
    edges=Counter()
    for i,k in CUT.items():
        edges.update(zip(lines[i][k-1:],lines[i][k:]))
    m = np.zeros((83,83),np.int32)
    for (a,b),c in edges.items():
        m[a,b]=c
    return m[CYC,np.arange(83)].sum(axis=1), m

def sample_a(lines):
    # Direct prefix hashing, independently of CUT. All values are bytes.
    seen = {lines[3][:k] for k in range(2,len(lines[3])+1)}
    a,b=bytearray(),bytearray()
    for i in KEEP:
        line=lines[i]
        for k in range(1,len(line)):
            key=line[:k+1]
            if key not in seen:
                a.append(line[k-1])
                b.append(line[k])
                seen.add(key)
    counts=(MAPS[:,np.frombuffer(b,dtype='u1')]==np.frombuffer(a,dtype='u1')).sum(axis=1)
    return counts,len(a)

def score(lines):
    tree(lines)
    assert all(x!=y for line in lines for x,y in it.pairwise(line))
    direct,n=sample_a(lines)
    other,m=recount(lines)
    assert n==m.sum() and np.array_equal(direct,other)
    return int(direct.sum())

def check_target():
    packet=prior.load(DATA/'messages.json')
    csv_input={s:[] for s in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')}
    with (DATA/'trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            v=csv_input[record['message']]
            assert int(record['index'])==len(v)
            a,b,c=map(int,record['digits_base5'])
            val=25*a+5*b+c
            assert val==int(record['value'])
            v.append(val)
    assert list(csv_input.values())==packet
    assert bytes(row[0] for row in packet)==D[74:]==D9[74:]
    # Use W678's actual events and count_cells, without a call to its chain search.
    ev=prior.events(packet,1,KEEP,drop_prefixes_of=3)
    counts=prior.count_cells(MAPS,ev)[::4]
    lines=[bytes(row[1:]) for row in csv_input.values()]
    assert all(line[0]==66 for line in lines)
    alt,m=recount(lines)
    assert counts==alt.tolist() and sum(counts)==score(lines)==78
    assert m.sum()==len(ev[1][0])
    result=dict(seed=SEED,after9=S9,after82=H,deal=list(D[74:]),D9=list(D9),D=list(D),
                F=list(F),lengths=LENS,prefix=CP,first_novel_index0=CUT,
                events=int(m.sum()),unique_ordered_edges=int((m>0).sum()),
                powers=prior.POWERS,counts=counts,total=sum(counts),
                input_sha256={str(p):digest(p.read_bytes()) for p in (DATA/'messages.json',DATA/'trigrams.csv',*BOOKS)})
    dump('sample.json',result)
    print('deal, states, sample A',result['deal'],S9,H,result['events'],counts,sum(counts))

if __name__=='__main__' and sys.argv[1:]==['sample']:
    check_target()

def read_books():
    texts=[]
    for path,alphabet in zip(BOOKS,ALPH):
        text=path.read_text(encoding='utf-8')
        start=re.search(r'^\*\*\* START OF .*$',text,re.M).end()
        end=re.search(r'^\*\*\* END OF .*$',text,re.M).start()
        norm=re.sub('[^'+alphabet[:-1]+']+',' ',text[start:end].upper()).strip()
        texts.append(bytes(map(alphabet.index,norm)))
    return texts

def rng_for(phase,fi,li,r):
    return np.random.Generator(np.random.PCG64([680,phase,fi,li,r]))

def windows(rng,book):
    lines=[]
    for n,(parent,k,sibs) in zip(LENS,COPY):
        prefix=lines[parent][:k] if k else b''
        while True:
            start=int(rng.integers(len(book)-n+1))
            if all(lines[j][k]!=book[start+k] for j in sibs):
                lines.append(prefix+book[start+k:start+n])
                break
    tree(lines)
    return lines

def perm(rng,n):
    return rng.permutation(n).astype('u1').tobytes()

def complement(sites):
    omit=set(sites)
    return bytes(x for x in ID if x not in omit)

def swap(values,i,j):
    q=bytearray(values)
    q[i],q[j]=q[j],q[i]
    return bytes(q)

def inv(values):
    out=bytearray(83)
    for i,c in enumerate(values):
        out[c]=i
    return bytes(out)

def generate(rng,fi,n):
    if fi==0:
        q=b'\x00'+bytes(1+i for i in perm(rng,82))
        # Compose swap then gather. Every row begins with its site.
        indices=inv(q)
        read=ID[1:n+1]
        rows=[swap(q,0,indices[r]) for r in read]
    elif fi==1:
        read=ID[1:n+1]
        tails=rng.permuted(np.tile(np.arange(82,dtype='u1'),(83,1)),axis=1)
        tails+=(tails>=np.arange(83)[:,None])
        rows=[bytes([r])+tails[r].tobytes() for r in read]
    else:
        read=perm(rng,83)[:n]
        left=complement(read)
        image=rng.permutation(list(left))[:n].astype('u1').tobytes()
        right=rng.permutation(list(complement(image))).astype('u1').tobytes()
        s=bytearray(83)
        for i,j in zip(read+left,image+right):
            s[i]=j
        s=bytes(s)
        rows=[]
        for r in read:
            if fi==2 or rng.integers(2)==0:
                rows.append(s)
            else:
                while True:
                    i=int(rng.integers(83))
                    j=int(rng.integers(82))
                    q=swap(s,i,j+(j>=i))
                    if all(q[t]!=r for t in read):
                        rows.append(q)
                        break
    assert len(set(read))==n
    for r,q in zip(read,rows):
        assert len(q)==83 and len(set(q))==83 and all(q[t]!=r for t in read)
        if fi<2:
            assert q[0]==r
    return read,rows

def encrypt(start,read,rows,lines,top):
    result=[]
    for line in lines:
        deck=start
        out=bytearray()
        for a in line:
            if not top:
                out.append(deck[read[a]])
            deck=rows[a].translate(deck+REST)
            if top:
                out.append(deck[0])
        result.append(bytes(out))
    return result

def decode(start,read,rows,wire):
    # Instead of gathering a deck, advance the position of each card.
    token={r:a for a,r in enumerate(read)}
    move=[inv(q)+REST for q in rows]
    result=[]
    for line in wire:
        positions=inv(start)
        out=bytearray()
        for card in line:
            a=token[positions[card]]
            out.append(a)
            positions=positions.translate(move[a])
        result.append(bytes(out))
    return result

def trial(books,fi,li,r,phase=0):
    rng=rng_for(phase,fi,li,r)
    text=windows(rng,books[li])
    read,rows=generate(rng,fi,len(ALPH[li]))
    ctrl=perm(rng,74).translate(D+REST)+D[74:]
    assert sorted(ctrl)==list(ID) and ctrl[74:]==D[74:]
    return text,read,rows,ctrl

def one_pair(books,fi,li,r):
    text,read,rows,ctrl=trial(books,fi,li,r)
    hash_input=hashlib.sha256(b''.join([*text,read,*rows,ctrl]))
    scores=[]
    for deck in (D,ctrl):
        wire=encrypt(deck,read,rows,text,fi<2)
        assert decode(deck,read,rows,wire)==text
        scores.append(score(wire))
        hash_input.update(b''.join(wire))
    return [*scores,hash_input.hexdigest()]

def interval(values):
    x=sorted(map(int,values))
    n=len(x)
    return dict(mean=sum(x)/n,median=(x[(n-1)//2]+x[n//2])/2,
                central95=[x[math.ceil(n/40)-1], x[math.ceil(39*n/40)-1]])

def summary(pairs):
    a,b=zip(*pairs)
    d=[x-y for x,y in pairs]
    neg=int(sum(v<0 for v in d))
    pos=int(sum(v>0 for v in d))
    n=neg+pos
    tail=sum(math.comb(n,k) for k in range(neg,n+1))
    p=tail/2**n
    if n:
        assert math.isclose(p,binomtest(neg,n,.5,alternative='greater').pvalue,rel_tol=1e-10)
    l,h=interval(a)['central95']
    return dict(D=interval(a),control=interval(b),delta=interval(d),
                negative=neg,ties=len(d)-n,positive=pos,sign_p=p,
                target_inside=l<=78<=h,target_below=78<interval(b)['central95'][0])

def adjust(cells):
    last=0.
    for j,key in enumerate(sorted(cells,key=lambda k:cells[k]['sign_p'])):
        c=cells[key]
        last=max(last,min(1.,(len(cells)-j)*c['sign_p']))
        c.update(holm=last,meets_cell=last<=.01 and c['delta']['median']<0
                 and c['target_inside'] and c['target_below'])
    return [fam for fam in FAMS if all(cells[fam+'_'+lg]['meets_cell'] for lg in LANG)]

def positive(r):
    # Grow a pair of labelled tries. Each node gets a fresh random ordering,
    # used in both twins. Distinct siblings use eligibility in assignment order.
    rng=rng_for(1,0,0,r)
    lines=[[],[]]
    used=[{},{}]
    count=sum(n-k for n,(_,k,_) in zip(LENS,COPY))
    orders=rng.permuted(np.tile(np.arange(83,dtype='u1'),(count,1)),axis=1)
    forbid=rng.integers(3,size=count)==0
    j=0
    for i,(p,k,_) in enumerate(COPY):
        for arm in (0,1):
            line=bytearray(lines[arm][p][:k] if k else b'')
            for t in range(k,LENS[i]):
                siblings=used[arm].setdefault(bytes(line),set())
                for x in orders[j+t-k]:
                    if x in siblings or (t and x==line[-1]):
                        continue
                    if t and arm and forbid[j+t-k] and W[line[-1],x]>0:
                        continue
                    line.append(x)
                    siblings.add(x)
                    break
                assert len(line)==t+1
            lines[arm].append(bytes(line))
        j+=LENS[i]-k
    assert j==count
    return score(lines[1]),score(lines[0])

def main():
    start=time.monotonic()
    books=read_books()
    result={'book_lengths':list(map(len,books)),'paired':{},'seconds':{}}
    with (OUT/'pairs.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['mechanism','language','replicate','D','control','sha256'])
        for fi,fam in enumerate(FAMS):
            for li,lg in enumerate(LANG):
                key=fam+'_'+lg
                t=time.monotonic()
                pairs=[]
                for r in range(N):
                    a,b,receipt=one_pair(books,fi,li,r)
                    pairs.append((a,b))
                    writer.writerow([fam,lg,r,a,b,receipt])
                result['paired'][key]=summary(pairs)
                result['seconds'][key]=round(time.monotonic()-t,3)
                print(key,result['seconds'][key],result['paired'][key],flush=True)
    result['explains']=adjust(result['paired'])
    t=time.monotonic()
    planted=[positive(r) for r in range(N)]
    with (OUT/'avoidance.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['avoid','ordinary'])
        w.writerows(planted)
    check=summary(planted)
    result['avoidance']=check
    result['seconds']['positive']=round(time.monotonic()-t,3)
    result['seconds']['total']=round(time.monotonic()-start,3)
    dump('primary.json',result)
    print('positive',check,'elapsed',result['seconds']['total'],'passes',result['explains'])
    assert check['sign_p']<=.01/8 and check['delta']['median']<0
    assert check['target_inside'] and check['target_below']

if __name__=='__main__' and sys.argv[1:]==['pairs']:
    main()
