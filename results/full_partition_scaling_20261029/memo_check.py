"""Exact Fraction replay of memoized likelihood against preserved v1 outputs."""
import collections
import json
import math
from fractions import Fraction as F
from common import ROOT,clock,save
from source_bounds import parameters
from source_probability import probability
from likelihood_signature import signature
from posterior import split
from prefix import coefficient

def main():
    clock('source_memo_validation_before');rows=[]
    for name,n,scale in [('case197410019',5,2),('pilot_N5_scale4',5,4),
                         ('pilot_N7_scale1',7,1),('pilot_N7_scale4',7,4)]:
        old=json.loads((ROOT/f'generated/posterior/{name}.json').read_text())
        p=parameters(n,scale);masses=collections.defaultdict(F)
        for line in (ROOT/f'generated/posterior/{name}.tsv').read_text().splitlines():
            state,encoded,count,*_=line.split('\t');text=tuple(map(int,encoded))
            masses[text]+=int(count)*coefficient(n,int(state))*54/math.comb(n,3)
        cache={};weighted={}
        for text,keymass in masses.items():
            bodies=split(text,p['lengths']);sig=signature(bodies)
            direct=probability(p,bodies)
            if sig in cache:assert cache[sig]==direct
            else:cache[sig]=direct
            if direct:weighted[text]=keymass*cache[sig]
        total=sum(weighted.values());posterior={x:v/total for x,v in weighted.items()}
        expected={tuple(row['plaintext']):F(row['posterior']) for row in old['normalized_weights']}
        assert posterior==expected
        rows.append(dict(case=name,all_texts=len(masses),signatures=len(cache),
                          positive_classes=len(posterior),posterior_exactly_equal=True))
    save('MEMO_EQUIVALENCE.json',dict(status='PASS',cases=rows,
        proof='Column canonical partitions preserve every background/BE marginal; canonical equality of bodies1/2 tails preserves every possible cross-column motif constraint. Both together determine the source likelihood. All positive classes still receive independent157 vector replay via their signature representative.',
        checkpoint=clock('source_memo_validation_checkpoint')))
    print(rows)

if __name__=='__main__':main()
