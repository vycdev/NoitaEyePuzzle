#!/usr/bin/env python3
"""Deterministic unequal book-dependent failure plants, not a rate-power forecast."""
import json, pathlib
from bounds664 import reduce_pairs
P=pathlib.Path(__file__).resolve().parent
pop=[]
for i in range(256):
    book=i%8
    # Exact fixed population: unequal arm rates, concentrated in book zero.
    fail_d=(book==0 and i//8<12) or (book==1 and i//8<4)
    fail_k=(book==0 and i//8<4) or (book==2 and i//8<2)
    od=(i//8)%2; ok=(i//8)%2
    nd=None if fail_d else (i//16)%2
    nk=None if fail_k else (i//16)%2
    pop.append({'block':i,'book':book,'DICE24':{'original':od,'null':nd},'K0':{'original':ok,'null':nk}})

def recount(pop):
    result={}
    for arm in ('DICE24','K0'):
        result[arm]=reduce_pairs([(p[arm]['original'],p[arm]['null']) for p in pop])
        result[arm]['failures_by_book']={str(b):sum(p[arm]['null'] is None for p in pop if p['book']==b) for b in range(8)}
    result['paired_failure_difference']=sum((p['DICE24']['null'] is None)-(p['K0']['null'] is None) for p in pop)/len(pop)
    return result
r=recount(pop)
assert r['DICE24']['missing']==16 and r['K0']['missing']==6 and r['paired_failure_difference']==10/256
assert all(any(p[arm]['original']==o and p[arm]['null'] is n for p in pop) for arm in ('DICE24','K0') for o in (0,1) for n in (None,))
(P/'SENSITIVITY_POPULATION.json').write_text(json.dumps(pop,indent=2)+'\n')
(P/'SENSITIVITY_RESULT.json').write_text(json.dumps({'status':'PASS','result':r,'qualification':'Pre-enumerated deterministic sensitivity instrument only; not a rare-event power estimate and not the final census runner.'},indent=2)+'\n')
