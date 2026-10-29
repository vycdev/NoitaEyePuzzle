"""Post-analysis arithmetic audit; no published Eye file reads."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
import csv
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from scipy.special import rel_entr
import run as R

R.verify();R.clock('before independent arithmetic and preservation audit')
p=R.read(R.OUT/'PROTOCOL.json')
for item in p['inputs']:
    assert R.pin(item['path'])==item
g=R.groups();checked=[]
for src,path in R.SOURCES.items():
    seen={}
    for q in R.rows(path):
        name=R.cohort(q,src)
        if name is None or seen.get(name,0)>=2:continue
        counts=np.zeros(64,dtype=int);opp=np.zeros(64,dtype=int)
        for i in range(9):
            for j in range(i+1,9):
                end=min(len(q['S'][i]),len(q['S'][j]));x=np.asarray(q['S'][i][:end]);y=np.asarray(q['S'][j][:end])
                non=np.flatnonzero(x!=y)
                if not len(non) or non[0]==0:continue
                d=int(non[0]);mask=(x[d+1:d+65]==y[d+1:d+65])
                counts[:len(mask)]+=mask;opp[:len(mask)]+=1
        cached=next(z for z in g[name] if z['trial']==q['trial'])
        assert counts.tolist()==[sum(z['lag_counts'][k] for z in cached['pairs']) for k in range(64)]
        assert opp.tolist()==[sum(z['lag_opportunities'][k] for z in cached['pairs']) for k in range(64)]
        c=np.array(cached['counts'][:4],dtype=float);o=np.array(cached['opportunities'][:4],dtype=float)
        expected=66*o*np.array([14/31,1,1,1]);expected/=sum(expected)/66
        obs=66*c/sum(c)
        independent=2*sum(rel_entr(obs,expected)-obs+expected)
        assert abs(independent-R.C.deviance(c,o))<1e-9
        x=np.array([2.5,6.5,12.5,24.5]);y=np.log((c+.5)/o)
        slope=np.linalg.lstsq(np.column_stack([np.ones(4),x])*np.sqrt(o)[:,None],y*np.sqrt(o),rcond=None)[0][1]
        assert abs(slope-R.C.stats(cached['counts'],cached['opportunities'])[2])<1e-12
        checked.append(dict(cohort=name,trial=q['trial'],D66_error=abs(independent-R.C.deviance(c,o))))
        seen[name]=seen.get(name,0)+1
assert len(checked)==16
stage3=R.read(R.OUT/'STAGE3.json');eye=R.read(R.OUT/'EYE_PAIR_TABLE.json')
for key,factor in [('drop_pair_',35),('drop_message_',7)]:
    a=[z for z in stage3['profiles'] if z['cut'].startswith(key)]
    for field in ['counts','opportunities']:
        assert [sum(z[field][k] for z in a) for k in range(5)]==[factor*x for x in eye[field]]
assert len(stage3['profiles'])==45
baseline=R.read(R.OUT/'STAGE2.json')['tests']
uncut=[z for z in baseline if z['cohort']=='TB3' and z['mode']=='all']
assert all(z['p_two']>=.05 for z in uncut)
table=list(csv.DictReader((R.OUT/'deletion_rank_tables.csv').open()))
assert len(table)==3600
R.save('VALIDATION.json',dict(status='PASS',independent_vectorized64_and_WLS_and_expected_deviance=checked,
   deletion_conservation_identities='PASS: sum36 pair deletions=35*uncut; sum9 message deletions=7*uncut',
   all_frozen_code_and_input_pins='UNCHANGED',deletion_rows=3600,sole_eye_read='EYE_READ_ONCE guard plus one call; validation consumes saved pair table only',
   interpretation_limit='35/36 deletions pass the requested inside-after-deletion criterion, but uncut TB3 already passes all4 central95 tests. The formal PAIR-CARRIED label is non-localizing. Fixed-template D66 remains below every TB3 packet after E1/W1 deletion.'))
R.clock('independent audit checkpoint PASS')
