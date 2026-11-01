"""Empty-storage independent reduced rebuild: no observer, symbolics or consumer."""
from math import gcd
def compute(w,f):
    mod=2**w;mask=mod-1;A=len(f['read']);inv=[f['S'].index(v) for v in f['read']]
    xpool=f['WF']+f['WN'];answers=[]
    def draw(state,n):
        state=(state+5)%mod
        x=state^(state//(2**max(1,w//2)))
        v=x*(state|1)%mod
        v2=(v+((v^(v//(2**max(1,w//3))))*(v|3)))%mod
        v2=v2^v;word=v2^(v2//(2**max(1,w//2)))
        return state,(word*n)//mod
    for original in range(mod):
        s=original;pos=inv[:]
        for _ in range(8):
            s,ix=draw(s,len(xpool));x=xpool[ix]
            s,branch=draw(s,100);cross=branch<20
            fside=x in f['WF'];pool=f['WN'] if fside==cross else f['WF']
            ypool=[z for z in pool if z!=x];s,iy=draw(s,len(ypool));y=ypool[iy]
            pos=[y if z==x else x if z==y else z for z in pos]
        assert s==(original+120)%mod
        answers.append([z not in f['read'] for z in pos])
    return answers
def rows(w,name,f,C,answers):
    B=2**w;out=[]
    for initial in range(B):
        state=initial;bad=None
        for a in range(len(f['read'])):
            accepted=False
            for _ in range(C):
                accepted=answers[state][a];state=(state+120)%B
                if accepted:break
            if not accepted:bad=a;break
        out.append(dict(width=w,frame=name,start=initial,state=state,out='success' if bad is None else 'fail',failed_letter=bad))
    return out
def check_certificate(q,answers,result):
    B=2**q['w'];g=gcd(120,B);L=B//g
    assert q['B']==B and q['stride']==120%B and q['classes']==g and q['L']==L
    nchecked=0
    def leaf(n,lo,hi,r):
        nonlocal nchecked
        assert (n['lo'],n['hi'])==(lo,hi)
        if 'children' in n:
            left,right=n['children'];mid=left['hi'];assert lo<mid<hi
            leaf(left,lo,mid,r);leaf(right,mid,hi,r)
        else:
            for phase in range(lo,hi):
                state=(r+120*phase)%B
                for a,label in enumerate(n['labels']):
                    assert label in ('A','R') and answers[state][a]==(label=='A')
                nchecked+=1
    for r,n in enumerate(q['roots']):leaf(n,0,L,r)
    assert nchecked==B
    # Transfer certificate is checked against direct per-initial-state walks.
    C=result['cap'];seen=set();counts=dict(success=0,fail=0,unknown=0)
    for piece in result['transfers']:
        for j in range(piece['lo'],piece['hi']):
            s0=(piece['r']+120*j)%B;assert s0 not in seen;seen.add(s0)
            s=s0;bad=None
            for a in range(len(q['frame']['read'])):
                hit=False
                for _ in range(C):
                    hit=answers[s][a];s=(s+120)%B
                    if hit:break
                if not hit:bad=a;break
            out='success' if bad is None else 'fail';assert piece['out']==out and piece['failed_letter']==bad
            phase=(j+piece['value'])%L if piece['kind']=='shift' else piece['value']
            assert (piece['r']+120*phase)%B==s
            counts[out]+=1
    assert len(seen)==B and counts==result['counts']
    assert result['lower_num']==counts['success']==result['upper_num'] and result['denominator']==B
    return dict(states=B,counts=counts)
