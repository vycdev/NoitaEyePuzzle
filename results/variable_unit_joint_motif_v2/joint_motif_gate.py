"""Exact local joint-motif necessary-condition checker; synthetic controls only."""
from collections import Counter
from functools import lru_cache
import re


def select_local_template(bodies, max_tokens=12):
    """Mirror the existing shortest-window / repeat-threshold policy."""
    for threshold in (3, 2, 1):
        options=[]
        for bi, body in enumerate(bodies):
            for width in range(1, min(max_tokens, len(body))+1):
                for start in range(len(body)-width+1):
                    labels=body[start:start+width]
                    repeats=sum(n-1 for n in Counter(labels).values())
                    if repeats>=threshold:
                        options.append((width, bi, start, repeats, tuple(labels)))
        if options:
            width,bi,start,repeats,labels=min(options,key=lambda x:(x[0],x[1],x[2]))
            return (bi,start,labels,repeats,threshold)
    b=bodies[0]
    return (0,0,tuple(b[:max_tokens]),0,0)


def literal_oracle(labels, text, assigned, max_width=3):
    """Exhaustive parse over every offset and all legal units for free labels."""
    if any(not isinstance(v,str) or not 1<=len(v)<=max_width for v in assigned.values()):
        return False
    for start in range(len(text)):
        key=dict(assigned)
        def rec(i,pos):
            if i==len(labels):
                return True
            label=labels[i]
            if label in key:
                unit=key[label]
                return text.startswith(unit,pos) and rec(i+1,pos+len(unit))
            for width in range(1,max_width+1):
                unit=text[pos:pos+width]
                if len(unit)==width:
                    key[label]=unit
                    if rec(i+1,pos+width):
                        del key[label]
                        return True
                    del key[label]
            return False
        if rec(0,start):
            return True
    return False


def regex_exists(labels, text, assigned, max_width=3):
    """Existential regex parse; literals are escaped and free labels share groups."""
    if any(not isinstance(v,str) or not 1<=len(v)<=max_width for v in assigned.values()):
        return False
    names={}; parts=[]
    for label in labels:
        if label in assigned:
            parts.append(re.escape(assigned[label]))
        elif label in names:
            parts.append(f"(?P={names[label]})")
        else:
            name=f"u{len(names)}"; names[label]=name
            parts.append(f"(?P<{name}>.{{1,{max_width}}})")
    pattern=re.compile("(?="+"".join(parts)+")",re.DOTALL)
    return pattern.search(text) is not None


def make_gate(bodies, sources, max_width=3):
    if not isinstance(max_width,int) or not 1<=max_width<=3:
        raise ValueError('max_width must be 1..3')
    if not isinstance(bodies,(list,tuple)) or not isinstance(sources,(list,tuple)):
        raise ValueError('bodies and sources must be sequences')
    if not bodies or len(bodies)!=len(sources):
        raise ValueError('one source per nonempty body required')
    if any(not body for body in bodies):
        raise ValueError('bodies must be nonempty')
    if any(not isinstance(source,str) for source in sources):
        raise ValueError('sources must be strings')
    motifs=[select_local_template([body]) for body in bodies]
    # select_local_template([body]) always returns local body index 0.
    labels=[m[2] for m in motifs]
    caches=[{} for _ in bodies]
    metrics={'calls':0,'cache_hits':0,'regex_evaluations':0,
             'motif_rejects':0,'regex_seconds':0.0}
    def allowed(key):
        from time import perf_counter
        metrics['calls']+=1
        # Validate the entire assignment before using a motif-projected cache key.
        # Otherwise an invalid irrelevant entry could poison a later valid lookup.
        if not isinstance(key,dict) or any(
                not isinstance(v,str) or not 1<=len(v)<=max_width
                for v in key.values()):
            metrics['motif_rejects']+=1
            return False
        for bi,(seq,text) in enumerate(zip(labels,sources)):
            relevant=tuple((c,key[c]) for c in dict.fromkeys(seq) if c in key)
            if relevant in caches[bi]:
                metrics['cache_hits']+=1
                ok=caches[bi][relevant]
            else:
                t=perf_counter()
                ok=regex_exists(seq,text,key,max_width)
                metrics['regex_seconds']+=perf_counter()-t
                metrics['regex_evaluations']+=1
                caches[bi][relevant]=ok
            if not ok:
                metrics['motif_rejects']+=1
                return False
        return True
    return motifs,allowed,metrics


def chain_possible(indices, positions, width, body_length, source_length, max_width=3):
    """Unary repeated-label necessary condition copied from the scoped solver."""
    if len(positions)<len(indices): return False
    live=[p for p in positions if p>=indices[0]]
    for previous,current in zip(indices,indices[1:]):
        gap=current-previous-1; low=width+gap; high=width+max_width*gap
        live=[p for p in positions if any(p-high<=q<=p-low for q in live)]
        if not live:return False
    remaining=body_length-indices[-1]-1
    return any(p+width+remaining<=source_length for p in live)


def unary_domains_nonempty(body, text, max_width=3):
    positions={c:[i for i,x in enumerate(body) if x==c] for c in set(body)}
    for c,inds in positions.items():
        found=False
        for start in range(len(text)):
            for width in range(1,max_width+1):
                unit=text[start:start+width]
                if len(unit)==width:
                    occ=[j for j in range(len(text)) if text.startswith(unit,j)]
                    if chain_possible(inds,occ,width,len(body),len(text),max_width):
                        found=True;break
            if found:break
        if not found:return False
    return True


def tiny_oracle_suite():
    cases=[
        ((0,1,0), 'xyx', {}),
        ((0,1,0), 'zzaba', {0:'a',1:'b'}), # true ABA at final legal offset 2
        ((0,1,0), 'aXab', {0:'a',1:'b'}), # each unary domain exists; joint motif absent
        ((0,1,0,1), 'xyxy', {}), # overlapping/equal captures
        ((0,1,0), 'a.b.a', {0:'.',1:'b'}), # regex metacharacter literal
        ((0,1,0), 'ababa', {0:'a',1:'b'}),
        ((0,1,0), 'ababa', {0:'b',1:'a'}),
        ((0,1,0), 'abab', {0:'a',1:'bb'}), # bound-label conflict
    ]
    compared=0
    for labels,text,key in cases:
        oracle=literal_oracle(labels,text,key)
        fast=regex_exists(labels,text,key)
        if fast!=oracle: raise AssertionError((labels,text,key,fast,oracle))
        compared+=1
    # Exhaust all short texts over a metacharacter-bearing alphabet and partial keys.
    from itertools import product
    alphabet='a.*'
    menus=[((0,1,0),),((0,1,0,1),),((0,0,1,0),)]
    units=['a','*','.','aa','a*','.*','aaa']
    for (labels,) in menus:
        distinct=list(dict.fromkeys(labels))
        for n in range(1,6):
            for chars in product(alphabet,repeat=n):
                text=''.join(chars)
                assignments=[{}]
                for mask in range(1,1<<len(distinct)):
                    bound=[distinct[j] for j in range(len(distinct)) if mask>>j&1]
                    # All value tuples include conflicts and legal literal strings.
                    from itertools import product as iproduct
                    assignments.extend(dict(zip(bound,vals)) for vals in iproduct(units,repeat=len(bound)))
                for key in assignments:
                    a=literal_oracle(labels,text,key);b=regex_exists(labels,text,key)
                    if a!=b:raise AssertionError((labels,text,key,a,b))
                    compared+=1
    return compared


if __name__=='__main__':
    print({'status':'MODULE_ONLY','note':'Use frozen driver in EXECUTION.py after STARTED pin.'})
