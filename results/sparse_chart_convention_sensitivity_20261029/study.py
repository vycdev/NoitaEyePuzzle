#!/usr/bin/env python3
"""Step 315: independent pull/inverse engines and exact serialized finite table."""
import itertools, json, hashlib, sys, time, os
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).parent
LENS=[34,33,33,28,30,25,25,27,25,28,28,28,26,33,28,28,28,28]
PAIRS=[(4,2),(4,3),(5,2),(5,3),(7,3)]
CONVS=[('physical',1),('physical',-1),('history',1),('history',-1)]
WORDS=list(itertools.product(range(2),repeat=4))
def frac(n,d=1): return str(Fraction(n,d))
def swaps(n): return [(i,j) for i in range(n) for j in range(i+1,n) if i<2]
def keys(n,k):
    ss=swaps(n)
    tapes=list(itertools.product(ss,repeat=k)) if k else [()]
    return itertools.product(tapes,repeat=2)
def init_pull(n,w,key,start,s):
    states=[]
    for a in range(2):
        st=[list(range(n)),[-1]*w,None]
        if start=='physical':
            for _ in range(w): pull(st,a,key,s)
        else: st[1]=[a]*w
        states.append(st)
    return states
def pull(st,a,key,s):
    deck,h,last=st; bank=deck.copy()
    for symbol in h:
        if symbol>=0:
            for i,j in key[symbol]: bank[i],bank[j]=bank[j],bank[i]
    if last is not None:
        if bank[0]==last: bank[0],bank[2]=bank[2],bank[0]
        elif bank[1]==last: bank[1],bank[2]=bank[2],bank[1]
    output=bank[a]; n=len(deck); step=s if a==0 else -s
    st[:]=[[deck[(i+step)%n] for i in range(n)],h[1:]+[a],output]
    return bank,output
# Independent representation: indexed by physical label, value is site.
def physical(st,a,key,s):
    positions,h,last=st; n=len(positions); tmp=positions.copy()
    for x in h:
        if x!=-1:
            for u,v in key[x]:
                for label in range(n):
                    if tmp[label]==u: tmp[label]=v
                    elif tmp[label]==v: tmp[label]=u
    if last is not None and tmp[last]<2:
        source=tmp[last]
        for label in range(n):
            if tmp[label]==2: tmp[label]=source; break
        tmp[last]=2
    out=tmp.index(a)
    bank=[tmp.index(i) for i in range(n)]
    delta=s if a==0 else -s
    st[:]=[[(p-delta)%n for p in positions],h[1:]+[a],out]
    return bank,out
def init_phys(n,w,key,start,s):
    arr=[]
    for a in range(2):
        st=[list(range(n)),[-1]*w,None]
        if start=='physical':
            for _ in range(w): physical(st,a,key,s)
        else: st[1]=[a]*w
        arr.append(st)
    return arr

def trajectory(n,w,key,start,s,word,check=True):
    astate=init_pull(n,w,key,start,s); bstate=init_phys(n,w,key,start,s)
    forward={}; inverse={}; xs=[]; ys=[]; alive=True; kernel_alive=True; killed=None; out=[]
    for t,a in enumerate(word,1):
        b0,x=pull(astate[0],a,key,s); b1,y=pull(astate[1],a,key,s)
        c0,xx=physical(bstate[0],a,key,s); c1,yy=physical(bstate[1],a,key,s)
        if check and (b0!=c0 or b1!=c1 or x!=xx or y!=yy or any(astate[q][0][i]!=bstate[q][0].index(i) for q in range(2) for i in range(n))): raise AssertionError(('engine',n,w,key,start,s,t))
        if alive and ((x in forward and forward[x]!=y) or (y in inverse and inverse[y]!=x)): alive=False; killed=t
        if alive: forward[x]=y; inverse[y]=x
        kernel_alive = kernel_alive and all((u==x)==(v==y) for u,v in zip(xs,ys)); xs.append(x);ys.append(y)
        if check and alive != (killed is None) : raise AssertionError('kill')
        if check and kernel_alive != alive: raise AssertionError(('kernel',t))
        out.append((int(alive),sum(v==z for v,z in zip(b0,b1)),sum(b0[i]==b1[i] for i in range(2)),int(b0[a]==b1[a]),b0,b1,x,y))
    return out

def cell(n,w,k,start,s):
    den=(2*n-3)**(2*k); sums=[[0,0,0,0] for _ in range(34)]; count=0
    for key in keys(n,k):
        count+=1; path=trajectory(n,w,key,start,s,[i%2 for i in range(34)])
        for t,row in enumerate(path):
            for j in range(4): sums[t][j]+=row[j]
        for word in WORDS: trajectory(n,w,key,start,s,word)
    assert count==den
    return {'n':n,'w':w,'k':k,'start':start,'sign':s,'den':den,'keys':count,'words':count*16,'sums':sums}
def identity(c): return (c['n'],c['w'],c['k'],c['start'],c['sign'])
def enrich(c,base):
    d=c['den']; b=base['den']; sums=c['sums']; bs=base['sums']
    surv=[frac(row[0],d) for row in sums]
    occ=[[frac(row[j],d) for j in range(1,4)] for row in sums[:32]]
    delta=[[str(Fraction(row[j],d)-Fraction(bs[t][j],b)) for j in range(1,4)] for t,row in enumerate(sums[:32])]
    avg=lambda seq: [str(sum((Fraction(delta[t][j]) for t in seq),Fraction())/len(seq)) for j in range(3)]
    return {'id':list(identity(c)),'survival':surv,'occupancy':occ,'changes':delta,'early':avg(range(4)),'late':avg(range(16,32)),'mean_lengths':str(sum((Fraction(surv[x-1]) for x in LENS),Fraction())/len(LENS))}
def build(raw):
    lookup={identity(c):c for c in raw}
    assert len(lookup)==len(raw)
    table=[enrich(c,lookup[(c['n'],c['w'],0,c['start'],c['sign'])]) for c in raw]
    by={tuple(x['id']):x for x in table}; contrasts=[]
    for n,w in sorted({(c['n'],c['w']) for c in raw}):
      for k in sorted({c['k'] for c in raw if c['n']==n and c['w']==w}):
       for typ,aa,bb in [('sign physical',('physical',1),('physical',-1)),('sign history',('history',1),('history',-1)),('start plus',('physical',1),('history',1)),('start minus',('physical',-1),('history',-1))]:
        a=by[(n,w,k,*aa)]; b=by[(n,w,k,*bb)]
        diff=lambda x,y:str(Fraction(x)-Fraction(y))
        contrasts.append({'id':[n,w,k,typ],'mean_lengths':diff(a['mean_lengths'],b['mean_lengths']),'survival':[diff(x,y) for x,y in zip(a['survival'],b['survival'])], 'occupancy':[[diff(x,y) for x,y in zip(u,v)] for u,v in zip(a['occupancy'],b['occupancy'])], 'changes':[[diff(x,y) for x,y in zip(u,v)] for u,v in zip(a['changes'],b['changes'])], 'early':[diff(x,y) for x,y in zip(a['early'],b['early'])], 'late':[diff(x,y) for x,y in zip(a['late'],b['late'])]})
    return table,contrasts

def check_raw(raw, expected):
    assert len(raw)==len(expected) and len({identity(c) for c in raw})==len(raw)
    assert {identity(c) for c in raw}==set(expected)
    for c in raw:
        n,w,k,st,s=identity(c); den=(2*n-3)**(2*k)
        assert c['den']==c['keys']==den and c['words']==16*den and len(c['sums'])==34
        assert all(len(x)==4 and 0<=x[0]<=den and all(0<=v<=n*den for v in x[1:]) for x in c['sums'])
        assert all(c['sums'][i][0]>=c['sums'][i+1][0] for i in range(33))

def canonical(x): return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def write(path,x): path.write_bytes(canonical(x))
def report(table,contrasts):
    lines=['# Exact convention table','', 'Fractions are exact; differences are first convention minus second.','', '| N | w | k | start | sign | survival mean | early full, reader, current | late full, reader, current |','|---|---|---|---|---|---|---|---|']
    for x in table: lines.append('| '+' | '.join(map(str,x['id']))+' | '+x['mean_lengths']+' | '+', '.join(x['early'])+' | '+', '.join(x['late'])+' |')
    lines+=['','## Contrasts','', '| N | w | k | pair | survival mean | early | late |','|---|---|---|---|---|---|---|']
    for x in contrasts: lines.append('| '+' | '.join(map(str,x['id']))+' | '+x['mean_lengths']+' | '+', '.join(x['early'])+' | '+', '.join(x['late'])+' |')
    return '\n'.join(lines)+'\n'
def export(dest,raw,expected):
    dest.mkdir(parents=True,exist_ok=False); check_raw(raw,expected)
    table,contrast=build(raw); write(dest/'raw.json',raw);write(dest/'table.json',table);write(dest/'contrasts.json',contrast); (dest/'report.md').write_text(report(table,contrast))
    files=['raw.json','table.json','contrasts.json','report.md']; seal={f:hashlib.sha256((dest/f).read_bytes()).hexdigest() for f in files};write(dest/'seal.json',seal)

def verify(dest,expected):
    seal=json.loads((dest/'seal.json').read_text())
    assert set(seal) in ({'raw.json','table.json','contrasts.json','report.md'}, {'raw.json','table.json','contrasts.json','report.md','witnesses.json'})
    for f,h in seal.items(): assert hashlib.sha256((dest/f).read_bytes()).hexdigest()==h
    raw=json.loads((dest/'raw.json').read_text());check_raw(raw,expected); tab,con=build(raw)
    assert json.loads((dest/'table.json').read_text())==tab and json.loads((dest/'contrasts.json').read_text())==con and (dest/'report.md').read_text()==report(tab,con)
    return raw

def ids(pairs,ks): return [(n,w,k,st,s) for n,w in pairs for k in ks for st,s in CONVS]
def run(pairs,ks):
    raw=[]
    for n,w,k,st,s in ids(pairs,ks):
        before=time.monotonic(); raw.append(cell(n,w,k,st,s)); print('cell',n,w,k,st,s,'seconds',round(time.monotonic()-before,3),flush=True)
    return raw
if __name__=='__main__':
    mode=sys.argv[1]; dest=Path(sys.argv[2]); pairs=PAIRS if mode=='main' else [(3,1),(3,2)]
    if mode in ('main','pilot'): export(dest,run(pairs,[0,1,2] if mode=='main' else [0,1]),ids(pairs,[0,1,2] if mode=='main' else [0,1]))
    elif mode=='verify': verify(dest,ids(PAIRS,[0,1,2])); print('verified')
