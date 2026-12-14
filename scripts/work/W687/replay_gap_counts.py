"""Reconstruct the size of the permuted domain independently from the draws."""
import json
from random import Random
from low import pace
import primary as p
from reference import extra_seeds
import source as s

rec=s.read(s.OUT/'gap.json')
for j,(arm,fixed) in enumerate([('deal',set()),('header',{5,66})]):
    rng=Random(extra_seeds()[j])
    cards=[g for g in p.D[:74] if g not in fixed]
    touched=set()
    for i in range(9999):
        labels=rng.sample(cards,len(cards))
        touched.update(a for a,b in zip(cards,labels) if a!=b)
        if i%64==0:
            pace()
    assert touched==set(range(83))-set(p.TAIL)-fixed
    entry=rec['results'][arm]
    assert entry['permutable'] in (179,len(touched))
    entry['permutable']=len(touched)
    print(arm,len(touched))
p.write('gap',rec)
