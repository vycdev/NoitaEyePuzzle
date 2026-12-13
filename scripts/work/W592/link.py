"""Exact join of continuation orbits. Run from repo root in W572 env."""
import json, signal, sys
from itertools import permutations, combinations
from time import process_time as cpu
from pathlib import Path
import trial, rivals, maps
from decide import backward
from held import sat
from audit import apply_key, shape_legal
from unittest.mock import patch

OUT=Path('results/work/W592')
def save(name,obj):
    (OUT/name).write_text(json.dumps(obj,separators=(',',':'))+'\n')

def inputs(i):
    read=trial.read
    r=read(trial.R/'scores.json')['rows'][i]
    h=read(trial.R/'horizons.json')['rows'][i]
    before=read(trial.R/'global_reverse.json')['rows'][i]
    assert before.get('status')=='UNKNOWN' if i=='9' else before['counts']['false_possible']==1
    moves={tuple(r['generator'])}
    for d in h['fails']:
        m=r['generator'][:]
        for j,x in d['delta']: m[j]=x
        assert d['direct']
        moves.add(tuple(m))
    assert h['status']=='EXHAUSTED' and len(moves)==h['n']=={'9':104,'2':457}[i]
    offers=list(map(tuple,r['offers']))
    assert len(set(offers))==len(offers)==8 and set(offers)<moves
    assert all(sorted(m)==list(range(83)) and 8<=rivals.width(m)<=16 for m in moves)
    if '--compact' in sys.argv:
        cached=read(OUT/('control.json' if i=='2' else 'inputs.json'))
        if i=='9':
            assert list(map(tuple,cached['offers']))==offers
            assert list(map(tuple,cached['off']))==sorted(moves-set(offers))
        return cached['text'],cached['wire'],offers,sorted(moves-set(offers))
    tape=read(trial.G/'tapes'/r['pair']/'packet.json')
    arms,events=read(trial.G/'filter'/r['pair']/'in.json')
    full=arms['plant']['crib']
    assert [tuple(e['move']) for e in events]==offers
    assert len(full)==len(tape['glyphs'])==9 and all(len(row)==36 for row in full)
    assert all(len(row)==30 for row in tape['glyphs'])
    assert [row[:30] for row in arms['plant']['glyphs']]==tape['glyphs']
    assert trial.sc.pattern([row[:30] for row in full],26)[0]==tape['crib']
    return full,tape['glyphs'],offers,sorted(moves-set(offers))

def paths(text,m,k):
    for row in text:
        deck=list(range(len(m)))
        for j,t in enumerate(row):
            yield j,t,deck
            deck=deck[1:]+deck[:1]
            if t==k-1: deck=[deck[x] for x in m]

def canon(slots,fixed,free):
    table=fixed.copy()
    left=iter(free)
    out=[]
    for x in slots:
        if x not in table: table[x]=next(left)
        out.append(table[x])
    return bytes(out),table,left

def support(text,wire,m,k=27):
    """Project prefix solutions first on held reads of old tokens only."""
    n=len(m)
    h=len(wire[0])
    short=dict(crib=[r[:h] for r in text],glyphs=wire)
    old=set(sum(short['crib'],[]))|{k-1}
    new=set(sum(text,[]))|old
    event=dict(move=list(m),witness_sites=list(range(k)))
    allcells=list(paths(text,m,k))
    prefix=[(t,d) for j,t,d in allcells if j<h]
    hold=[(t,d) for j,t,d in allcells if j>=h]
    free=sorted(set(range(n))-set(sum(wire,[])))
    out={}
    for s in maps.maps(short,event):
        fixed={}
        for (t,d),g in zip(prefix,sum(wire,[]),strict=True):
            assert fixed.setdefault(d[s[t]],g)==g
        assert len(fixed)==n-len(free)
        sig=canon((d[s[t]] for t,d in hold if t in old),fixed,free)[0]
        out.setdefault(sig,[]).append((s,fixed))
    def extend(keys):
        ans={}
        for sig in keys:
            for partial,fixed in out[sig]:
                if new==old:
                    banks=[partial]
                elif n==83:
                    banks=rivals.extensions(m,partial,old,new)
                else:
                    banks=([partial[t] if t in old else p[t] for t in range(k)]
                           for p in permutations(range(n),k))
                for sites in banks:
                    if n!=83 and not shape_legal(n,m,sites,range(n+1)): continue
                    a,table,left=canon((d[sites[t]] for t,d in hold),fixed,free)
                    if a not in ans:
                        deck=[table[x] if x in table else next(left) for x in range(n)]
                        ans[a]=dict(deck=deck,sites=sites)
        return ans
    return out,extend

def join(text,wire,a,b,k=27):
    x,ex=support(text,wire,a,k)
    y,ey=support(text,wire,b,k)
    assert x and y
    overlap=x.keys()&y.keys()
    left,right=ex(overlap),ey(overlap)
    return [len(x),len(y),len(overlap)],left,right

def replay(text,wire,sig,m,w):
    n=len(m)
    k=len(w['sites'])
    size=len(text[0])-len(wire[0])
    obs=[row+list(sig[j*size:(j+1)*size]) for j,row in enumerate(wire)]
    assert sorted(w['deck'])==list(range(n)) and shape_legal(n,m,w['sites'],range(n+1))
    assert w['sites'][-1]==0
    f=[w['deck'][d[w['sites'][t]]] for j,t,d in paths(text,m,k)]
    assert f==sum(obs,[]) and apply_key(w['deck'],m,w['sites'],text)==obs
    packet=dict(crib=text,glyphs=obs)
    if n==83: backward(packet,m,w)
    return packet

def compare(text,wire,a,offers,rank):
    start=cpu()
    row=dict(status='UNKNOWN',blocks=0)
    signal.setitimer(signal.ITIMER_PROF,4.90)
    try:
        b=offers[rank]
        counts,left,right=join(text,wire,a,b)
        row['projection']=counts
        shared=sorted(left.keys()&right.keys())
        row['shared']=len(shared)
        for sig in shared:
            packet=replay(text,wire,sig,a,left[sig])
            replay(text,wire,sig,b,right[sig])
            fits={}
            for j,m in enumerate(offers):
                if j==rank: continue
                w=sat(packet,dict(move=m))
                if w:
                    replay(text,wire,sig,m,w)
                    fits[j+1]=w
            if not fits:
                row.update(status='FALSE',sig=list(sig),omitted=left[sig],offered=right[sig])
                break
            row['blocks']+=1  # unique canonical signatures, never revisit this orbit
        else:
            row['status']='EMPTY'
    except TimeoutError:
        pass
    finally:
        signal.setitimer(signal.ITIMER_PROF,0)
    row['cpu']=round(cpu()-start,6)
    if row['cpu']>=5: row['status']='UNKNOWN'
    return row

def tiny():
    n,k=5,2
    text=[[1,0,1,0,0],[1,1,0,1,0]]
    wire=[[0],[0]]
    truth={}
    for m in permutations(range(n)):
        vals=set()
        for s in ([2,0],[3,0]):
            if not shape_legal(n,m,s,range(n+1)): continue
            for tail in permutations(range(1,n)):
                obs=apply_key((0,)+tail,m,s,text)
                vals.add(canon(sum([r[1:] for r in obs],[]),{0:0},range(1,n))[0])
        if vals: truth[m]=vals
    counts=[0,0]
    for a,b in combinations(truth,2):
        _,x,y=join(text,wire,a,b,k)
        intersection=x.keys()&y.keys()
        assert intersection==truth[a]&truth[b]
        counts[bool(intersection)]+=1
        for sig in intersection:
            replay(text,wire,sig,a,x[sig])
            replay(text,wire,sig,b,y[sig])
    assert min(counts)>0
    return counts

def expire(*args): raise TimeoutError

def main():
    start=cpu()
    signal.signal(signal.SIGPROF,expire)
    with patch.object(maps,'components',rivals.faster()):
        counts=tiny()
        print('tiny',counts,flush=True)
        text,wire,offers,off=inputs('2')
        a=tuple(rivals.swap(offers[2],47,63))
        assert a in off
        ctrl=compare(text,wire,a,offers,2)
        print('pair2',ctrl['status'],ctrl['cpu'],flush=True)
        assert ctrl['status']=='FALSE' and ctrl['shared']==1
        assert ctrl['sig']==trial.read(OUT/'control.json')['sig']
        if '--compact' not in sys.argv:
            assert ctrl['sig']==trial.read(trial.G/'reverse_global_2.json')['flags'][0]['sig']
        text,wire,offers,off=inputs('9')
        save('inputs.json',dict(text=text,wire=wire,offers=offers,off=off))
        rows=[]
        for i,a in enumerate(off):
            for j in range(8):
                r=compare(text,wire,a,offers,j)
                rows.append(dict(i=i,rank=j+1,**r))
                if r['status']=='FALSE': break
            if r['status']=='FALSE': break
        save('links.json',dict(tiny=counts,control=ctrl,rows=rows,cpu=cpu()-start))
        print(len(rows),rows[-1]['status'],cpu()-start)
if __name__=='__main__': main()
