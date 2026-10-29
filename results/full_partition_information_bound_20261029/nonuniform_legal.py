"""Supplementary legal-key realization of the frozen nonuniform-D0 counterexample."""
import itertools
import json

from census import ROOT, clock, save
from verify import encrypt, independent_keys, restricted


def run():
    clock('legal_nonuniform_control_before')
    k,e=independent_keys(4)[0]
    s,read,t0,t1=k
    g=(1,2,3,0); inverse=tuple(g.index(i) for i in range(4))
    def conj(p):return tuple(g[p[inverse[i]]] for i in range(4))
    k2=(conj(s),tuple(g[r] for r in read),conj(t0),conj(t1))
    e2=(k2[1],conj(e[1]),conj(e[2]))
    assert (k2,e2) in independent_keys(4)
    text=(0,0,0,0,0,1,0,0)
    c1=encrypt(e,text); c2=encrypt(e2,text)
    assert c1!=c2 and restricted(c1)==restricted(c2)
    named={c1:[1,0],c2:[0,1]}
    # D0 has mass1 at identity, independently of the two equally probable keys.
    # The sum over every deck is explicit, including its zero weights.
    decks=list(itertools.permutations(range(4)))
    counts={}
    for index,ee in enumerate((e,e2)):
        row={}
        for d in decks:
            weight=int(d==tuple(range(4)))
            c=encrypt(ee,text,d)
            row[c]=row.get(c,0)+weight
        counts[index]={c:w for c,w in row.items() if w}
        assert sum(counts[index].values())==1
    assert counts[0]=={c1:1} and counts[1]=={c2:1}
    save('NONUNIFORM_LEGAL.json',{'status':'PASS','N':4,'hypothesis_prior':['1/2','1/2'],
        'D0_prior':'point mass at identity, independent of hypothesis and source',
        'source':text,'keys':[k,k2],'actions':[e[1:],e2[1:]],'D0':[0,1,2,3],
        'ciphertexts':[c1,c2],'shared_partition':restricted(c1),
        'named_C1_likelihoods':['1/1','0/1'],'partition_likelihoods':['1/1','1/1'],
        'posterior_hypothesis_given_C1':['1/1','0/1'],
        'posterior_hypothesis_given_partition':['1/2','1/2'],
        'MI_named_bits':1,'MI_partition_bits':0,'all_24_D0_weights_summed':True,
        'note':'Legal coordinate-conjugate mechanics; named-output collision is NOT claimed under this nonuniform prior.'})
    save('NONUNIFORM_CHECKPOINT.json',clock('legal_nonuniform_control_checkpoint'))
    print('PASS: legal nonuniform-D0 counterexample, 1 bit named versus 0 partition.')


if __name__=='__main__':run()
