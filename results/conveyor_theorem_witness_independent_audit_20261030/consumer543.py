#!/usr/bin/env python3
"""Semantic consumers: census orbit partition, pattern sums, witnesses, phase and theorem."""
from itertools import permutations
from fractions import Fraction as F
from controls543 import comp,inv,legal,deterministic

def vec(s):return tuple(map(int,s.rstrip(',').split(',')))
def census(text,n,complete=True):
    lines=text.splitlines();ps=list(permutations(range(n)));valid=[p for p in ps if p[0]>=2 and p[1]>=2];group=[p for p in ps if p[:2]==(0,1)];seen=set();sums=[0]*256;patterns={}
    for line in lines:
        row=line.split()
        if row[0]=='O':
            sz=int(row[1]);a=vec(row[2]);values=list(map(int,row[3:])); assert len(values)==256 and sum(values)==len(valid)
            x=0; path=[]
            for _ in range(8): path.append(x);x=a[x]
            oracle=[0]*256
            for b in valid:
                mask=sum((b[x]==a[x])<<t for t,x in enumerate(path));oracle[mask]+=1
            assert values==oracle
            orbit={comp(comp(g,a),inv(g)) for g in group};assert len(orbit)==sz and a==min(orbit) and not seen.intersection(orbit);seen.update(orbit)
            for i,x in enumerate(values):sums[i]+=x*sz*n*(n-1)
        elif row[0]=='P':
            idx=int(row[1]);assert idx not in patterns;patterns[idx]=int(row[2]);
            if len(row)>3:
                a,b=vec(row[3]),vec(row[4]);assert legal((a,b),(0,1));assert sum(x<<j for j,x in enumerate(deterministic((a,b),(0,1))))==idx
            else:assert int(row[2])==0
    assert set(patterns)==set(range(256)) and [patterns[i] for i in range(256)]==sums
    if complete:assert seen==set(valid) and sum(sums)==n*(n-1)*len(valid)**2
    return sums

def phase(vals):
    assert len(vals)==8
    for d,s in vals:assert 0<=d<=1 and 0<=s<=1 and d+s<=1
    ed=sum(d for d,s in vals[:4])/4;es=sum(s for d,s in vals[:4])/4;L=sum(s for d,s in vals[4:])/4
    early=sum(d+s for d,s in vals[:4])/4;late=sum(d+s for d,s in vals[4:])/4
    assert early<=ed+es and late>=L
    return ed,es,L,early,late


def checked_phase(vals,expected):
    assert vals==expected
    return phase(vals)

def checked_report(report,expected):
    assert report==expected

def same_trees(left,right):
    assert left==right
