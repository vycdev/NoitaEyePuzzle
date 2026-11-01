"""Frozen exhaustive local source-domain tables and physical latent oracles."""
from itertools import product,permutations
from collections import Counter

def equal_terms(text,terms,extra=()):
    seen={}
    for x,key in list(zip(text,terms))+list(extra):
        if key in seen and seen[key]!=x:return False
        seen[key]=x
    return True

def local_tables():
    rows=[];hits=Counter();examples={}
    def mark(name,actual,expected,context):
        if actual!=expected:
            hits[name]+=1
            examples.setdefault(name,{'id':name,'expected':expected,'actual':actual,'context':context})
    for a in (2,3,4):
        for r in range(1,5):
            for mask in product((0,1),repeat=r):
                where=[j for j,v in enumerate(mask) if v]
                for observed in product(range(a),repeat=len(where)):
                    expected=any(all(full[j]==x for j,x in zip(where,observed)) for full in permutations(range(a),r))
                    actual=a>=r and len(set(observed))==len(observed)
                    assert actual==expected
                    mutant=(a>=r) # drops visible-value distinctness
                    mark('impossible_injection',mutant,expected,[a,r,list(mask),list(observed)])
                    rows.append(['injection',a,r,list(mask),list(observed),expected])
    for m in range(1,4):
        for off in range(1,4):
            length=m+off
            for edit in range(-1,length):
                terms=[('free',t) for t in range(length)]
                earlier=[('free',t) for t in range(length)]
                for start in (0,off):
                    for k in range(m):terms[start+k]=('motif',k)
                for start in (off,0):
                    for k in range(m):earlier[start+k]=('motif',k)
                original=list(terms)
                if edit>=0:terms[edit]=('edit',0);earlier[edit]=('edit',0)
                free=[t for t in range(length) if original[t][0]=='free']
                reachable=set()
                for motif in product((0,1),repeat=m):
                    for noise in product((0,1),repeat=len(free)):
                        for value in ((0,1) if edit>=0 else (0,)):
                            out=[0]*length
                            for t,v in zip(free,noise):out[t]=v
                            for start in (0,off):out[start:start+m]=motif
                            if edit>=0:out[edit]=value
                            reachable.add(tuple(out))
                short=[('free',t) for t in range(length)]
                for start in (0,off):short[start]=('motif',0)
                if edit>=0:short[edit]=('edit',0)
                for text in product((0,1),repeat=length):
                    expected=text in reachable;actual=equal_terms(text,terms)
                    assert actual==expected
                    assert not expected or equal_terms(text,short) # long -> minimum1, converse is union inclusion
                    mark('wrong_copy_overwrite',equal_terms(text,earlier),expected,[m,off,edit,list(text)])
                    # Wrongly keeps all earlier overwritten observations of a motif token.
                    extra=[(text[start+k],('motif',k)) for start in (0,off) for k in range(m) if start+k!=edit]
                    mark('motif_overlap',equal_terms(text,terms,extra),expected,[m,off,edit,list(text)])
                    mark('invisible_edit',equal_terms(text,terms,[(text[edit],original[edit])] if edit>=0 else ()),expected,[m,off,edit,list(text)])
                    rows.append(['motif',m,off,edit,list(text),expected])
    for s0,s1,g0,g1 in product((0,1),(0,1),((0,),(1,),(0,1)),((0,),(1,),(0,1))):
        terms=[('base',t) for i in range(2) for t in range(3)]
        reverse=list(terms)
        for j,(start,group) in enumerate(((s0,g0),(s1,g1))):
            for i in group:
                for k in range(2):terms[i*3+start+k]=('edit',j,k)
        for j in (1,0):
            start,group=((s0,g0),(s1,g1))[j]
            for i in group:
                for k in range(2):reverse[i*3+start+k]=('edit',j,k)
        physical=set()
        for base in product((0,1),repeat=3):
            for x0 in product((0,1),repeat=2):
                for x1 in product((0,1),repeat=2):
                    out=[list(base),list(base)]
                    for start,group,tokens in ((s0,g0,x0),(s1,g1,x1)):
                        for i in group:out[i][start:start+2]=tokens
                    physical.add(tuple(out[0]+out[1]))
        for text in product((0,1),repeat=6):
            expected=text in physical;actual=equal_terms(text,terms)
            assert actual==expected
            mark('wrong_edit_overwrite',equal_terms(text,reverse),expected,[s0,s1,list(g0),list(g1),list(text)])
            rows.append(['edits',s0,s1,list(g0),list(g1),list(text),expected])
    counts=dict(Counter(row[0] for row in rows))
    assert counts=={'injection':1240,'motif':1148,'edits':2304}
    return rows,{'counts':counts,'total':len(rows),'mutant_hits':dict(hits),'examples':examples}
