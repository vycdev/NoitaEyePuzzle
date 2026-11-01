"""Tiny complete local tapes, nonuniform weights; forward full versus marginal."""
from itertools import product,permutations,combinations
from fractions import Fraction
from math import prod
from common813 import canonical,sha

def run(m):
    a=m['alphabet'];n=m['length'];pairs=list(combinations(range(m['bodies']),2));p=Fraction(*m['p'])
    inj=[list(permutations(range(a),len(f['children']))) for f in m['forks']]
    edit=[list(product(range(len(e['children'])),e['words'])) for e in m['edits']]
    dist=[{},{}];masses=[Fraction(0),Fraction(0)];zs=[Fraction(0),Fraction(0)];counts=[0,0]
    def update(which,base,ii,ee,ev,word,w):
        x=[list(base) for _ in range(m['bodies'])]
        for f,vs in zip(m['forks'],ii):
            for ch,v in zip(f['children'],vs):
                for i in ch:x[i][f['at']]=v
        for (i,k),on in zip(m['noise_sites'],ev):
            if on:x[i][k]=1-x[i][k]
        for i,k in m['copies']:x[i][k]=word[0]
        for e,(c,ew) in zip(m['edits'],ee):
            for i in e['children'][c]:
                for off,v in enumerate(ew):x[i][e['at']+off]=v
        signature=[];acc=True
        for (i,j),t in zip(pairs,m['prefix']):
            for k in range(t+1):signature += [x[i][k],x[j][k]]
            acc &= x[i][:t]==x[j][:t] and x[i][t]!=x[j][t]
        key=canonical(signature);dist[which][key]=dist[which].get(key,Fraction(0))+w
        counts[which]+=1;masses[which]+=w
        if acc:zs[which]+=w
    for base in product(range(a),repeat=n):
        for ii in product(*inj):
            for ee in product(*edit):
                w=Fraction(1,a**n*prod(map(len,inj))*prod(map(len,edit)))
                update(1,base,ii,ee,[False]*len(m['noise_sites']),m['motif_words'][0],w)
                for ev in product((False,True),repeat=len(m['noise_sites'])):
                    nw=prod((p if bit else 1-p for bit in ev),start=Fraction(1))
                    for word in m['motif_words']:update(0,base,ii,ee,ev,word,w*nw/len(m['motif_words']))
    assert counts[0]==m['full_tapes'] and masses==[1,1] and zs[0]==zs[1] and dist[0]==dist[1]
    digest=sha(canonical({k:str(v) for k,v in sorted(dist[0].items())}).encode())
    return {'id':m['id'],'full_tapes':counts[0],'marginal_assignments':counts[1],'full_mass':str(masses[0]),
            'marginal_mass':str(masses[1]),'Z_full':str(zs[0]),'Z_marginal':str(zs[1]),'prefix_distribution_sha256':digest}
