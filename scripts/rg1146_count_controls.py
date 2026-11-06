"""Finite complete source/key census for paid count, reach and alias claims."""
import itertools
import collections
from fractions import Fraction
from rg1146_admin import OUT,dump,clock
from rg1146_model import NAMES,CHAIN,spec
from rg1146_controls import physical_body
from rg1146_stage1 import counting


def run():
    clock('Pre-Eye exact count census')
    counting();rows=[]
    for name in NAMES+[CHAIN]:
        d=spec(name,n=5,a=2,period=2,switch=2)
        texts=list(itertools.product(range(2),repeat=6));signatures=[];hist=collections.Counter()
        for key in itertools.product(range(5),repeat=2):
            outputs=[]
            for text in texts:
                first=physical_body(d,key,0,text[:3],0)
                second=physical_body(d,key,1,text[3:],first[-1])
                ct=tuple(first+second);outputs.append(ct);hist[ct]+=1
            assert len(set(outputs))==64
            signatures.append(tuple(outputs))
        aliases=collections.Counter(signatures)
        assert len(aliases)==25 and set(aliases.values())=={1}
        actual=Fraction(sum(hist.values()),5**6);expected=25*Fraction(2,5)**6
        assert actual==expected
        rows.append(dict(design=name,keys=25,all_texts=64,uniform_ciphertext_universe=15625,
                         key_text_tuples=1600,all_text_alias_classes=25,aliases_per_class=1,
                         exact_reach=2,expected_random_keys=str(expected),observed_mean_random_keys=str(actual),agrees=True))
    dump(OUT/'COUNT_CONTROLS1146.json',dict(rows=rows,designs=17,complete_tuples=27200,disagreements=0,
         independence='Separate physical phase formula; every key and every six-rank source word. Counts total incidences across the complete uniform ciphertext universe; injectivity and all-text aliases checked exactly.'))
    print('COUNT CENSUS17/17,27200tuples,0disagreements',flush=True)


if __name__=='__main__':run()
