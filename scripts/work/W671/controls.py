"""Small executable controls, modular-difference audit and vertical arrangement sweep."""
import hashlib
import itertools
import json
import os
from fractions import Fraction
from pathlib import Path
import random
import subprocess
import time
from count import A, S, P, R, save
from check import explicit_deck, T

G=Path('generated/work_W671')


def plant():
    source=Path('scripts/work/W671/windows.cpp').read_text()
    assert hashlib.sha256(source.encode()).hexdigest()=='536f2381ed35a132e029e39d019bdc162b3202d1e7ab4a57c85cf9bc503b7830'
    # Only the constant set and main driver are replaced. Keep scan() intact.
    test=source[:source.index('int main(')].replace(
        'constexpr int wanted[]={50,80,36,76,63,34,27,77,33};','int wanted[9];')
    test+="""
int main(){
    unsigned a,x;
    while(cin>>a>>x) {
        for(auto &k:wanted) cin>>k;
        if(a==16807) scan<16807>(x,x+1);
        else scan<48271>(x,x+1);
    }
}
"""
    exe=G/'plants'
    subprocess.run(['clang++','-O3','-std=c++17','-x','c++','-','-o',str(exe)],
                   input=test,text=True,check=True,
                   env={**os.environ,'TMPDIR':str(G.resolve()),'CLANG_MODULE_CACHE_PATH':str(G.resolve()/'clang')})
    rng=random.Random(671)
    skipped=0
    inputs=[]
    expected=[]
    for a,n,f,w in itertools.product((A,48271),(0,1),(0,1),range(75)):
        while True:
            x=rng.randrange(1,P)
            s=P-x if f else x
            seq=explicit_deck(a,n,f,s)[w:w+9]
            if not set(seq).intersection(82-v for v in seq): break
            skipped+=1
        inputs.append(' '.join(map(str,(a,x,*seq))))
        check=set()
        for rule,direction in itertools.product((0,1),repeat=2):
            seed=P-x if direction else x
            d=explicit_deck(a,rule,direction,seed)
            for k in range(75):
                if set(d[k:k+9])==set(seq):
                    check.add((a,rule,direction,seed,k))
        assert (a,n,f,s,w) in check
        expected.append(check)
    lines=subprocess.check_output([str(exe)],input='\n'.join(inputs)+'\n',text=True).splitlines()
    got=[]
    matches=set()
    for line in lines:
        if line.startswith('hit '):
            matches.add(tuple(map(int,line.split()[1:])))
        else:
            assert line.startswith('through ')
            got.append(matches)
            matches=set()
    assert got==expected
    return dict(plants=len(inputs),skipped_non_disjoint=skipped,window_checks=len(inputs)*300,
                hits=sum(map(len,got)),seed=671)


def differences(a,width):
    # For d1 in [1,H], a*d1 must lie within h of q*p for some q.
    H=(P-1)//width
    h=(P-1)//(width-1)
    bands=[]
    for q in range((a*H+h)//P+1):
        l=max(1,(q*P-h+a-1)//a)
        r=min(H,(q*P+h)//a)
        if l<=r: bands.append((l,r))
    counts=[H,sum(r-l+1 for l,r in bands)]
    # At the third step each interval generally contains at most one integer.
    h=(P-1)//(width-2)
    d=[]
    for l,r in bands:
        m=a*a
        for q in range((m*l-h+P-1)//P,(m*r+h)//P+1):
            d.extend(range(max(l,(q*P-h+m-1)//m),min(r,(q*P+h)//m)+1))
    counts.append(len(d))
    for k in range(3,9):
        m=a**k
        h=(P-1)//(width-k)
        d=[x for x in d if (m*x+h)%P<=2*h]
        counts.append(len(d))
    return counts


def sweep(seed):
    # All lines expressed as p*b = intercept + slope*a. Vertical order changes
    # only at pairwise crossings, including the two triangle boundaries.
    states=[seed*pow(A,k,P)%P for k in range(1,83)]
    lows=[(82-k)*s//P for k,s in enumerate(states)]
    lines=[(P-((82-k)*s%P),-s) for k,s in enumerate(states)]
    points={Fraction(0),Fraction(1)}
    for (b,m),(c,n) in itertools.combinations(lines+[(0,0),(P,-P)],2):
        if m!=n:
            x=Fraction(c-b,m-n)
            if 0<x<1: points.add(x)
    xs=sorted(points)
    probes=xs+[Fraction(a.numerator+b.numerator,a.denominator+b.denominator) for a,b in zip(xs,xs[1:])]
    # Infer the required mask from card positions rather than geometry.
    positions=list(range(83))
    wanted=0
    for k,x in enumerate(reversed(T)):
        j=positions[x]
        wanted|=(j-lows[k])<<k
        hole=positions.index(82-k)
        positions[x],positions[hole]=82-k,j
    masks=set()
    for t in probes:
        a,b=t.numerator,t.denominator
        transitions={}
        mask=0
        for k,(u,v) in enumerate(lines):
            y=u*b+v*a
            if y<=0: mask|=1<<k
            elif y<=P*(b-a): transitions[y]=transitions.get(y,0)|(1<<k)
        if mask&511==wanted: masks.add(mask)
        for y in sorted(transitions):
            mask|=transitions[y]
            if mask&511==wanted: masks.add(mask)
    choices=[set() for _ in range(83)]
    for mask in masks:
        cards=list(range(83))
        for k,l in enumerate(lows):
            i=82-k
            j=l+((mask>>k)&1)
            cards[i],cards[j]=cards[j],cards[i]
        assert tuple(cards[74:])==T
        for k,x in enumerate(cards): choices[k].add(x)
    return dict(seed=seed,deck_count=len(masks),invariant_slots=[k for k,g in enumerate(choices) if len(g)==1],
                vertical_probes=len(probes))


if __name__=='__main__':
    start=time.monotonic()
    report={'window_plants':plant()}
    diffs=json.loads((R/'census.json').read_text())['differences']
    for d in diffs:
        assert differences(d['a'],82 if d['nearest'] else 83)==d['counts']
    report['difference_checks']=len(diffs)
    tables=json.loads((R/'rounding.json').read_text())
    report['sweeps']=[]
    for row in tables['feasible']:
        result=sweep(row['seed'])
        assert all(result[k]==row[k] for k in ('deck_count','invariant_slots'))
        report['sweeps'].append(result)
    report['elapsed_s']=time.monotonic()-start
    save('controls.json',report)
    print(report)
