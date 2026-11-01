"""Independent local full-tape sums using backward cell lookup, flat product."""
from itertools import product,permutations,combinations
from fractions import Fraction
from math import prod
from common813 import canonical,sha

def run(m):
    bases=list(product(range(2),repeat=m['length']))
    inj=[list(permutations((0,1),len(f['children']))) for f in m['forks']]
    eds=[[(i,w) for i in range(len(e['children'])) for w in e['words']] for e in m['edits']]
    nf=len(inj);p=Fraction(*m['p']);out=[];ds=[]
    for full in (True,False):
        axes=[bases]+inj+eds
        if full:axes += [list(product((0,1),repeat=len(m['noise_sites']))),m['motif_words']]
        count=0;mass=Fraction(0);z=Fraction(0);dist={}
        for v in product(*axes):
            base=v[0];u=v[1:1+nf];ee=v[1+nf:1+nf+len(eds)]
            events=v[-2] if full else (0,)*len(m['noise_sites']);word=v[-1] if full else m['motif_words'][0]
            w=Fraction(1,len(bases)*prod(map(len,inj))*prod(map(len,eds)))
            if full:w=w*prod((p if b else 1-p for b in events),start=Fraction(1))/len(m['motif_words'])
            def before(i,k):
                for f,values in reversed(list(zip(m['forks'],u))):
                    if f['at']==k:
                        for ch,value in zip(f['children'],values):
                            if i in ch:return value
                return base[k]
            def cell(i,k):
                for e,(c,ew) in reversed(list(zip(m['edits'],ee))):
                    off=k-e['at']
                    if 0<=off<len(ew) and i in e['children'][c]:return ew[off]
                for body,site in reversed(m['copies']):
                    if i==body and k==site:return word[0]
                for site,on in zip(m['noise_sites'],events):
                    if site==[i,k] and on:return 1-before(i,k)
                return before(i,k)
            sig=[];ok=True
            for (i,j),t in zip(combinations(range(m['bodies']),2),m['prefix']):
                for k in range(t+1):sig += [cell(i,k),cell(j,k)]
                ok &= all(cell(i,k)==cell(j,k) for k in range(t)) and cell(i,t)!=cell(j,t)
            key=canonical(sig);dist[key]=dist.get(key,Fraction(0))+w
            count+=1;mass+=w
            if ok:z+=w
        out.append((count,mass,z));ds.append(dist)
    assert out[0][0]==m['full_tapes'] and out[0][1]==out[1][1]==1 and out[0][2]==out[1][2] and ds[0]==ds[1]
    return {'id':m['id'],'full_tapes':out[0][0],'marginal_assignments':out[1][0],'full_mass':str(out[0][1]),
      'marginal_mass':str(out[1][1]),'Z_full':str(out[0][2]),'Z_marginal':str(out[1][2]),
      'prefix_distribution_sha256':sha(canonical({k:str(v) for k,v in sorted(ds[0].items())}).encode())}
