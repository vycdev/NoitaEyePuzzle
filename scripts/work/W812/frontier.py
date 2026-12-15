"""Follow-up 1. Carry physical occurrences until the first empty extension."""
from collections import Counter, defaultdict
from itertools import product
import ctypes as ct
import json
from common import GEN, OUT, S, IDS, source, save
from solve import Budget, singles
from pairindex import Fast, joined
from run import counters

cross=ct.CDLL(str(GEN/'direct.so')).cross
cross.restype=ct.c_int
I=ct.c_int
B=ct.c_char_p
cross.argtypes=[I,I,B,B,B,I,B,I,B,B,ct.POINTER(I),I]


def direct(c,obs,view,cap):
    a,b=map(list,view)
    if not a or not b:
        return []
    size=min(cap,len(a)*len(b))
    pool=(I*(2*size))()
    n=cross(*map(len,obs),*map(bytes,obs),b''.join(a),len(a),b''.join(b),len(b),
            bytes(v for q in c.Q for v in q),bytes(c.C),pool,size)
    assert 0<=n<=size
    return [(a[pool[2*i]],b[pool[2*i+1]]) for i in range(n)]


def extend(T,obs,wires,by_start,win):
    # Make a trie for each role. A prefix can have several physical
    # children but each child has just one parent.
    lengths=[24,20]
    path=[]
    for n,m in [(24,j) for j in range(21,25)]+[(j,j)for j in range(25,65)]:
        if not win:
            break
        next_win=set()
        weight,tried=0,0
        new=[n,m]
        children=[defaultdict(Counter) for _ in range(2)]
        for h in range(2):
            for x,q in by_start[h].items():
                children[h][x[:lengths[h]]][x[:new[h]]]+=q
        sub=[y[:j] for y,j in zip(obs,new)]
        for a,b in sorted(win):
            ca,cb=children[0][a],children[1][b]
            for i,j in product(ca,cb):
                tried+=1
                if T.decide([i,j],sub,wires)=='ok':
                    next_win.add((i,j))
                    weight+=ca[i]*cb[j]
        path.append([n,m,tried,len(next_win),weight])
        win,lengths=next_win,new
    return path


def replay(c,obs,wires,src,off,ref,budget,do_direct):
    budget.joins=0
    T=Fast(c,budget)
    scan=[singles(c,src,off,y,n) for y,n in zip(obs,(24,20))]
    starts=[s[1][0] for s in scan]
    view=[counters(src,o,n) for o,n in zip(starts,(24,20))]
    short=[obs[0][:24],obs[1][:20]]
    pairs,hist,weights=joined(c,short,view,2000000)
    expected=ref['stages'][0]
    assert len(pairs)+sum(hist.values())==ref['joins']
    winners=set()
    for a,b in pairs:
        reason=T.decide([a,b],short,wires)
        hist[reason]+=1
        weights[reason]+=view[0][a]*view[1][b]
        if reason=='ok':
            winners.add((a,b))
    assert hist==expected['pairs'] and weights==expected['locations']
    info=dict(short=len(winners),multiplicity=weights['ok'])
    if do_direct:
        pool=direct(c,short,view,2000000-budget.joins)
        assert len(pool)==ref['joins'] and set(pairs)<=set(pool)
        again={(a,b) for a,b in pool if T.decide([a,b],short,wires)=='ok'}
        assert winners==again
        # Independently try all physically available 40-character pairs
        # without requiring membership in the short set.
        at40=[counters(src,s[1][1],40) for s in scan]
        whole=list(product(*at40))
        assert not any(T.decide(pair,[y[:40]for y in obs],wires)=='ok' for pair in whole)
        info.update(direct_product=len(view[0])*len(view[1]),direct_checked=len(pool),
                    direct40=len(whole))
    keep=[{x[h]for x in winners} for h in range(2)]
    by_start=[Counter(src[i:i+64] for i in offsets if src[i:i+n] in keep[h])
              for h,(offsets,n) in enumerate(zip(starts,(24,20)))]
    assert sum(by_start[0].values())<=len(starts[0])
    path=extend(T,obs,wires,by_start,winners)
    assert not path or (path[-1][3]==0 and path[-1][0]<=40)
    info.update(path=path,checked=budget.joins)
    return info


if __name__=='__main__':
    text,starts=source()
    off=(I*len(starts))(*starts)
    packets=list(S.packets())
    records=[]
    times={}
    for name,pool,limit in [('eyes',packets[-1:],240),('comparisons',packets[:-1],160)]:
        budget=Budget(limit)
        refs={(r['packet'],r['cid']):r for r in json.loads((OUT/(name+'.json')).read_text())['rows']}
        for tag,w,decks in pool:
            for cid in IDS:
                c=S.cell(cid,decks)
                ys,ev=S.traces(c,w)
                if ys is None:
                    continue
                row=replay(c,[ys[0][:64],ys[6][:64]],[w[0],w[6]],text,off,refs[tag,cid],budget,tag=='eyes')
                records.append(dict(row,packet=tag,cid=cid))
            print(tag,budget.elapsed(),flush=True)
        budget.check()
        times[name]=budget.elapsed()
    save('extension',dict(rows=records,cpu=times))
