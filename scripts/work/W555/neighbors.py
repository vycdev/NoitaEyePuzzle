"""Supplied-generator transposition audit, entirely outside scoring."""
import inspect
from collections import Counter
from itertools import combinations
from time import process_time
from unittest.mock import patch
import maps
from trial import G,R,read,write,utc,packets,sc
from decide import test,graph,bounded,backward
from audit import apply_key,shape_legal


def inverse(perm):
    rev=[None]*len(perm)
    for i,p in enumerate(perm):
        rev[p]=i
    return rev


def faster():
    src=inspect.getsource(maps.components)
    needle='[board.index(i) for i in range(n)]'
    assert src.count(needle)==1
    env=vars(maps)|dict(inverse=inverse)
    exec(src.replace(needle,'inverse(board)'),env)
    return env['components']


def fixed(key,plain,wire,move):
    site=key['sites'][26]
    row=[(move[(i-site)%83]+site)%83 for i in range(83)]
    if not shape_legal(83,row,key['sites'],range(8,17)):
        return dict(legal=False)
    new=sc.audit.forward_wire(key['physical'],row,key['sites'],plain)
    assert new==apply_key(key['physical'],row,key['sites'],plain)
    return dict(legal=True,matches=all(x[:30]==y[:30] for x,y in zip(wire,new)),
                frame=packets.frame_ok(new),changed=sum(u!=v for x,y in zip(wire,new) for u,v in zip(x,y)))


def scan():
    revealed=read(G/'reveal.json')
    plants={a['group']:(a,revealed['hidden'][t]['glyphs']) for t,a in revealed['answers'].items()
            if a['role']=='plant'}
    keys=read(R/'replay.json')['rows']
    tapes={h:read((R if h==24 else R/str(h))/'scores.json')['rows'] for h in (24,27,30)}
    start=process_time()
    counts=Counter()
    rows={}
    audits=[]
    fast=faster()
    for i,(a,wire) in sorted(plants.items()):
        root=keys[str(i)]['generator']
        p,_=read(G/'filter'/a['pair']/'in.json')
        offers={h:[m['move'] for m in arm[str(i)]['offers']] for h,arm in tapes.items()}
        pos=[]
        summary=Counter()
        with patch.object(maps,'components',fast):
            for x,y in combinations(range(83),2):
                m=root[:]
                m[x],m[y]=m[y],m[x]
                width=sum(j!=v for j,v in enumerate(m))
                if not 8<=width<=16:
                    summary['outside']+=1
                    continue
                if process_time()-start>600:
                    summary['untested']+=1
                    continue
                event=dict(move=m,witness_sites=list(range(27)))
                verdict,_,w=bounded(graph,p,event)
                summary[verdict]+=1
                if verdict=='SAT':
                    backward(p,m,w)
                    truth=fixed(a['key'],a['plain'],wire,m)
                    pos.append(dict(x=x,y=y,width=width,fixed=truth,
                                    offered=[h for h,ms in offers.items() if m in ms]))
                if verdict=='SAT' or (verdict=='UNSAT' and (counts['UNSAT']+summary['UNSAT'])%101==0):
                    audits.append((verdict,i,x,y,p,event))
        counts.update(summary)
        rows[i]=dict(summary=summary,positive=pos,width=a['width'])
        print(i,summary,len(pos),round(process_time()-start,2),flush=True)
    mid=process_time()
    checks=Counter()
    verified=[]
    for verdict,i,x,y,p,event in sorted(audits,key=lambda row:row[0]):
        if process_time()-mid>180:
            checks['skipped']+=1
            continue
        out=test(p,event)
        assert all(r['verdict']==verdict for r in out.values())
        checks[verdict]+=1
        verified.append([i,x,y])
    write(R/'neighbors.json',dict(utc=utc(),counts=counts,rows=rows,checks=checks,
                                  verified=verified,cpu=mid-start,audit=process_time()-mid))


if __name__=='__main__':
    scan()
