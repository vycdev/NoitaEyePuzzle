"""N5 complete route using shared source likelihood, N5-only synthetic prior."""
import sys, random, json, time
from pathlib import Path
from fractions import Fraction
P=Path(__file__).resolve().parent
S=P.parent/'language_prior_rung_c_n7_exhaustive_20261030'
sys.path.insert(0,str(S))
import source_probability
sys.path.insert(0,str(P))
import tiny_physical as tiny
import synthetic_controls as controls
import audit_route as route
old=source_probability.old

def flatten(rows):return tuple(v for r in rows for v in r)
def split(text,lens):
    rows=[];i=0
    for n in lens:rows.append(list(text[i:i+n]));i+=n
    assert i==len(text);return rows

def run():
    p=old.params(5,3);p.update(f=3,m=1,lengths=[13,13,13,13,21,13,13,13,13],motif_min=3,motif_max=3,motif_offsets=[3,4])
    rng=random.Random(53310001);key=old.make_key(p,rng)
    for i in range(10000):
        sample=old.source(p,rng)
        if sample is not None:break
    else:raise RuntimeError('source exhausted')
    pt=sample['pt'];ct=old.encode(key,pt);truth=route.canonical(flatten(pt))
    reference,n=tiny.oracle(ct);actual,native=controls.native(ct)
    route.compare({'plant':reference},{'plant':actual})
    likelihood=lambda text:source_probability.probability(p,split(text,p['lengths']))
    reduced=route.reduce_classes(actual,likelihood,lambda state:Fraction(1))
    g=route.grade(reduced,truth);text=route.report(g)
    rows=[{'class':list(k),'coefficients':[[*state,c] for state,c in sorted(v.items())],
           'keymass':str(reduced[k][0]),'source':str(reduced[k][1]),'A_weight':str(reduced[k][2])} for k,v in sorted(actual.items())]
    return {'input_ciphertext':ct,'source_attempt':i+1,'legal_keys_visited':n,'classes':rows,'truth':list(truth),
            'grade':{k:(list(v) if isinstance(v,tuple) else str(v) if isinstance(v,Fraction) else v) for k,v in g.items()},'report':text,'native':native}

def main():
    st=time.monotonic();a=run();b=run();assert a==b
    assert len(a['classes']) and any(Fraction(c['source'])>0 for c in a['classes'])
    summary={'status':'PASS_DIAGNOSTIC_ONLY','elapsed_seconds':time.monotonic()-st,'full_rebuild_equal':True,
             'classes':len(a['classes']),'legal_keys_visited_per_rebuild':a['legal_keys_visited'],'grade':a['grade'],'report':a['report'],
             'limitations':'same deterministic source factory and likelihood on both rebuilds; synthetic N5 coefficient weights only; no historical schema comparison in this test'}
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
