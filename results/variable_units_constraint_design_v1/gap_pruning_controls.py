"""Synthetic controls for sound unit-domain/gap pruning; no actual data."""
from collections import Counter, defaultdict
from itertools import product
import json
import random

MAXLEN=3
WIDTHS=(1,2,3)


def occurrences(text, unit):
    out=[]; at=0
    while True:
        at=text.find(unit,at)
        if at<0: return out
        out.append(at); at+=1


def reachable_gap(body, i, j, anchor, anchor_width, length_domains):
    """Exact sumset of token lengths from event i inclusive to j exclusive."""
    counts=Counter(body[i:j])
    sums={0}
    for label,count in counts.items():
        allowed={anchor_width} if label==anchor else set(length_domains[label])
        sums={old+count*w for old in sums for w in allowed}
    return sums


def domain_chain_possible(body, label, unit, text, length_domains):
    """Necessary-only source-position chain test for this exact label->unit value."""
    indexes=[i for i,c in enumerate(body) if c==label]
    if not indexes: return True
    width=len(unit)
    positions=occurrences(text,unit)
    first_min=indexes[0]  # At least one char for each event before this label.
    last_max=len(text)-width-(len(body)-indexes[-1]-1)
    reachable={p for p in positions if first_min<=p<=last_max}
    if not reachable: return False
    for i,j in zip(indexes,indexes[1:]):
        gaps=reachable_gap(body,i,j,label,width,length_domains)
        if not gaps: return False
        nxt=set()
        for p in reachable:
            for d in gaps:
                q=p+d
                if q in positions and q<=last_max:
                    nxt.add(q)
        if not nxt: return False
        reachable=nxt
    return True


def label_unit_domain(bodies,text,label,length_domains):
    units=set()
    for w in sorted(set(n for ds in length_domains.values() for n in ds)):
        for start in range(max(0,len(text)-w+1)):
            u=text[start:start+w]
            if all(domain_chain_possible(body,label,u,text,length_domains)
                   for body in bodies if label in body):
                units.add(u)
    return units


def exact_encoded(key,body): return ''.join(key[c] for c in body)


def exhaustive_gap_controls():
    # Independently compare exact weighted-sum DP to literal width assignments.
    checked=0
    for bodylen in range(1,7):
        for body in product((0,1,2),repeat=bodylen):
            for i in range(bodylen):
                for j in range(i+1,bodylen+1):
                    anchor=body[i]
                    if any(body[k]==anchor for k in range(i+1,j)):
                        continue  # only consecutive anchor occurrences are used
                    domains={0:(1,2,3),1:(1,3),2:(2,3)}
                    for anchor_width in WIDTHS:
                        got=reachable_gap(body,i,j,anchor,anchor_width,domains)
                        counts=Counter(body[i:j])
                        labels=sorted(counts)
                        direct=set()
                        for choices in product(*( (anchor_width,) if c==anchor else domains[c]
                                                  for c in labels)):
                            direct.add(sum(counts[c]*w for c,w in zip(labels,choices)))
                        if got!=direct: raise RuntimeError('weighted sumset mismatch')
                        checked+=1
    return checked


def controls():
    # Exhaust small body pairs, shared keys with many-to-one unit collisions,
    # arbitrary segmentation widths 1..2, and source substring offsets.
    vocab=('A','B','AA','AB','BA','BB')
    bodies=[list(x) for n in range(1,5) for x in product((0,1),repeat=n)]
    domains={0:(1,2),1:(1,2)}
    checked=0
    for b1 in bodies:
        for b2 in bodies:
            for u0 in vocab:
                for u1 in vocab:
                    key={0:u0,1:u1}
                    t1=exact_encoded(key,b1); t2=exact_encoded(key,b2)
                    text='ZZ'+t1+'XYW'+t2+'WW'
                    starts=(2,2+len(t1)+3)
                    for label in {c for b in (b1,b2) for c in b}:
                        d=label_unit_domain((b1,b2),text,label,domains)
                        if key[label] not in d:
                            raise RuntimeError(f'true unit was pruned label={label} body={b1,b2} key={key}')
                        for body,start in zip((b1,b2),starts):
                            inds=[i for i,c in enumerate(body) if c==label]
                            if not inds: continue
                            p=[start+sum(len(key[c]) for c in body[:i]) for i in inds]
                            if p[0]<inds[0] or p[-1]+len(key[label])+(len(body)-inds[-1]-1)>len(text):
                                raise RuntimeError('true occurrence violates endpoint necessary condition')
                            for i,j,pa,pb in zip(inds,inds[1:],p,p[1:]):
                                d=reachable_gap(body,i,j,label,len(key[label]),domains)
                                if pb-pa not in d:
                                    raise RuntimeError('true gap pruned by exact weighted sumset')
                        checked+=1
    gap_checks=exhaustive_gap_controls()
    return {'status':'PASS_SYNTHETIC_ONLY','tiny_sharedkey_fixtures':checked,
            'exact_gap_sumset_comparisons':gap_checks,
            'key_collisions_allowed':True,'actual_input_read':False,
            'scope':'candidate-unit and occurrence-chain pruning are necessary filters; no full solver or actual-data test'}

if __name__=='__main__': print(json.dumps(controls(),sort_keys=True))
