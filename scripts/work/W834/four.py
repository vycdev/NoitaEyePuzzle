"""Recheck unresolved subsets. Independent four-panel test discarding reset."""
from model834 import Packet, cell, compare, prepare, OUT, save, bits
from itertools import combinations
from collections import Counter, defaultdict
from time import process_time, monotonic
import json
import sys
from graph import projected
from panels import group, project
from classes import decision
from slots import process


def verify(d,panels,k,wit,r0=None):
    digits,H=wit
    c=d.c
    for p in panels:
        v=d.wires[p]
        start=c.B[0] if c.frame==1 else v[2]
        if r0 is not None:
            assert v[c.frame] in d.lists[start][r0]
        for j in range(c.frame+1,len(v)):
            t=j-c.frame
            g=v[j-1]
            h=v[j-2] if t>1 else start
            r=(H[d.B.index(g)%k,d.B.index(h)%k]+d.K[t]+digits[t%k])%c.A
            assert v[j] in d.lists[g][r]


def observations(d,l):
    m=d.c.A
    first=[{} for _ in range(9)]
    second=[{} for _ in range(9)]
    slots={g:r%l for r,g in enumerate(d.B)}
    for p,t,(g,h),z in d.raw:
        key=(slots[g],slots[h]),t%l
        first[p][key]=first[p].get(key,(1<<m)-1)&z
    # Forward list rebuilt from card outputs. No reset check.
    for p,v in enumerate(d.wires):
        f=d.c.frame
        initial=d.B[0] if f==1 else v[2]
        path=[initial]+v[f:]
        for j in range(2,len(path)):
            h,g,x=path[j-2:j+1]
            t=j-1
            allow={z for z in range(m) if x in d.lists[g][(z+d.K[t])%m]}
            key=(d.B.index(g)%l,d.B.index(h)%l),t%l
            second[p].setdefault(key,set(range(m))).intersection_update(allow)
    for i in range(9):
        assert first[i]=={e:bits(r) for e,r in second[i].items()}
    return first,second


def subset(d,first,second,panels):
    left={}
    for p in panels:
        for key,z in first[p].items():
            left[key]=left.get(key,-1)&z
            if not left[key]:
                direct=set(range(d.c.A))
                for i in reversed(panels):
                    if key in second[i]:
                        direct &= second[i][key]
                assert not direct
                return None,None
    right={}
    for p in reversed(panels):
        for key,s in second[p].items():
            if key not in right:
                right[key]=s.copy()
            else:
                right[key]&=s
    return left,right


def run(p,q,eyes):
    base=process_time()
    w,_=prepare(True)
    previous=json.loads((OUT/'panels_eyes.json').read_text())
    old={(cid,l):z for _,cid,l,z in previous['rows']}
    main=json.loads((OUT/'main.json').read_text())
    totals=Counter()
    native=0
    rows=[]
    retries=[]
    cap=405 if eyes else 34
    for tag,v,perm in compare(w):
        if (tag=='eyes')!=eyes:
            continue
        ids=range(48) if eyes else [min(cid for name,cid,_ in main['comparisons'] if name==tag)]
        for cid in ids:
            d=Packet(cell(cid,perm),v,perm)
            assert not d.forbidden
            for l in (range(2,13) if eyes else [12]):
                counts=Counter()
                trouble=[]
                spent=old[cid,l]['work'].get('splits',0) if eyes else 0
                if eyes and old[cid,l]['caps']:
                    a,b=group(d,l)
                    for mask in old[cid,l]['caps']:
                        left,right=project(mask,a,b)
                        r0=min(right.pop(None))
                        del left[None]
                        rem=cap-native-(process_time()-base)
                        if rem<1:
                            continue
                        z,sol=decision(q,d.c.A,l,left,right,min(rem-0.8,6),2000000-spent)
                        native+=z.get('cpu',0)
                        spent+=z.get('splits',0)
                        if sol:
                            verify(d,[x for x in range(9) if mask>>x&1],l,sol,r0)
                        retries.append([cid,l,mask,z])
                if cap-native-(process_time()-base)<1:
                    totals['skipped']+=126
                    continue
                first,second=observations(d,l)
                for panels in combinations(range(9),4):
                    left,right=subset(d,first,second,panels)
                    if left is None:
                        counts['edge']+=1
                        continue
                    rem=cap-native-(process_time()-base)
                    if rem<1 or spent>=2000000:
                        counts['skipped']+=1
                        continue
                    # Keep only stars touching more than one phase on the projected route.
                    freqs=Counter(k for k,i in left)
                    small={e:s for e,s in left.items() if freqs[e[0]]>1}
                    ok,steps,wit=projected(d.c.A,small,cap=min(2000000-spent,2000))
                    spent+=steps
                    counts['phase_splits']+=steps
                    z,sol=decision(p,d.c.A,l,left,right,min(.5,rem-.5),2000000-spent)
                    native+=z.get('cpu',0)
                    spent+=z.get('splits',0)
                    if z['status']=='no':
                        counts['replay']+=z['replay']
                    if ok is not None and z['status']!='cap':
                        assert ok==(sol is not None)
                    if sol:
                        verify(d,panels,l,sol)
                    if wit:
                        digits,H=wit
                        for (key,i),s in right.items():
                            if i not in digits:
                                digits[i]=0
                            if key not in H:
                                H[key]=(min(s)-digits[i])%d.c.A
                        verify(d,panels,l,(digits,H))
                    if z['status']=='cap' or ok is None:
                        trouble.append([panels,ok,z])
                        counts['cap']+=1
                    else:
                        counts[z['status']]+=1
                assert spent<=2000000
                counts['spent']=spent
                totals.update(counts)
                rows.append([tag,cid,l,counts,trouble])
            if not eyes or cid%8==7:
                print(tag,cid,totals,round(native+process_time()-base,3),flush=True)
    return dict(cpu=native+process_time()-base,counts=totals,rows=rows,retries=retries)


if __name__=='__main__':
    mode=sys.argv[1]
    wall=monotonic()
    with process() as p,process('weighted') as q:
        out=run(p,q,mode=='eyes')
    save('four_'+mode,dict(wall=monotonic()-wall,**out))
