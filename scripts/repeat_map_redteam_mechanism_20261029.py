"""Synthetic-only length-eight mechanism counts, with early exits retained as bounds."""
import os
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[key]='1'
import json
import math
import pathlib
import subprocess
import time
import numpy as np
from repeat_map_redteam_rebuild_20261029 import OUT,ROOT,checkpoint
GEN=OUT/'generated'
def read(p):return json.loads(p.read_text())
def put(p,q):p.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
def serial(b):return '9\n'+'\n'.join(str(len(s))+' '+' '.join(map(str,s)) for s in b)+'\n'
def run():
    checkpoint('4_before_synthetic_counter');deadline=time.monotonic()+min(3000,10800-(time.monotonic()-read(OUT/'CLOCK_BASE.json')['monotonic']+read(OUT/'CLOCK_BASE.json')['initial_seconds'])-600)
    source=read(GEN/'main_rows.json');meta={(q['variant'],q['trial']):q for q in source};rows=[]
    worker=subprocess.Popen([str(GEN/'fingerprint'),'full'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,bufsize=1)
    try:
        with (GEN/'mechanism_counter.jsonl').open('x') as saved:
            for line in (GEN/'main_packets.jsonl').read_text().splitlines():
                q=json.loads(line)
                if q['variant']=='multi':continue
                if time.monotonic()>deadline-125:
                    row={'variant':q['variant'],'trial':q['trial'],'status':'STAGE_CAP'}
                else:
                    worker.stdin.write(serial(q['S']));worker.stdin.flush();reply=worker.stdout.readline()
                    if not reply:raise RuntimeError(worker.stderr.read() or 'counter closed')
                    row={'variant':q['variant'],'trial':q['trial'],**json.loads(reply)}
                    target=meta[q['variant'],q['trial']];assert row['passages']==target['passages'] and row['max_offsets']==target['max_offsets']
                saved.write(json.dumps(row)+'\n');saved.flush();rows.append(row)
                if len(rows)%16==0:print(json.dumps({'counter_completed':len(rows),'of':128}),flush=True);checkpoint('4_counter_completed_'+str(len(rows)))
    finally:
        worker.stdin.close()
        try:worker.wait(timeout=5)
        except subprocess.TimeoutExpired:worker.terminate();worker.wait(timeout=5)
    lookup={(q['variant'],q['trial']):q for q in rows};groups=[]
    for variant in ['eye','control']:
        for mi in [3,4]:
            rr=[q for q in source if q['variant']==variant and q['mi']==mi];n=len(rr);counters=[lookup[q['variant'],q['trial']] for q in rr]
            exact=[(q,c) for q,c in zip(rr,counters) if c.get('counter',{}).get('status')=='ok'];above=[(q,c) for q,c in zip(rr,counters) if c.get('counter',{}).get('status')=='ABOVE']
            caps=n-len(exact)-len(above)
            def rate(k):return {'count':int(sum(k(q) for q in rr)),'n':n,'rate':float(sum(k(q) for q in rr)/n)}
            # At ABOVE the available partial counts are lower bounds. Preserve uncertainty per coordinate.
            def ratio_status(q,c,key,threshold):
                if c.get('counter',{}).get('status') not in ['ok','ABOVE']:return None
                value=c['counter'][key]/max(1,q['passages'])
                if value>=threshold:return True
                return False if c['counter']['status']=='ok' else None
            def bounded_rate(kind):
                vals=[]
                for q,c in zip(rr,counters):
                    cc=ratio_status(q,c,'closures',69/18);re=ratio_status(q,c,'relations',119/18)
                    if kind=='closure':vals.append(cc)
                    elif kind=='relation':vals.append(re)
                    else:vals.append(True if cc is True and re is True else False if cc is False or re is False else None)
                yes=sum(x is True for x in vals);unknown=sum(x is None for x in vals)
                return {'definite_count':yes,'unknown_count':unknown,'n':n,'rate_interval':[yes/n,(yes+unknown)/n]}
            vals={}
            for key,thr in [('closures',69/18),('relations',119/18)]:
                exactvals=[c['counter'][key]/max(1,q['passages']) for q,c in exact]
                vals[key]={'exact_values':exactvals,'exact_count':len(exactvals),'ABOVE':len(above),'eye_reference':thr,
                           'known_reference_vector':'published ratios already exposed; comparisons/ranks exploratory'}
            exact_matches={}
            for field,numerator,denominator in [('closures',69,18),('relations',119,18)]:
                matches=unknown=0
                for q,c in zip(rr,counters):
                    counter=c.get('counter',{});state=counter.get('status')
                    value=counter.get(field,0)*denominator;goal=numerator*q['passages']
                    if state=='ok':matches+=value==goal
                    elif state=='ABOVE':unknown+=value<=goal
                    else:unknown+=1
                exact_matches[field]={'definite_exact_matches':matches,'unresolved':unknown,'n':n}
            groups.append({'variant':variant,'mechanism':rr[0]['mechanism'],'n':n,'at_least4_offsets':rate(lambda q:q['max_offsets']>=4),
                           'gaps_30_5_30':rate(lambda q:q['gaps_30_5_30']),'wholly_unlinked_self':rate(lambda q:q['wholly_unlinked_self']>=1),
                           'closure_ratio_at_least_eye':bounded_rate('closure'),'relation_ratio_at_least_eye':bounded_rate('relation'),'both_ratios_at_least_eye':bounded_rate('joint'),
                           'counter_exact':len(exact),'counter_ABOVE':len(above),'counter_caps':caps,'ratios':vals,
                           'exact_ratio_matches_descriptive':exact_matches})
    put(OUT/'MECHANISM_CHECK.json',{'status':'COMPLETE','groups':groups,'scope':'length<=8; unchanged step65 early exit1381closures or2381relations;120seconds,2billion nodes; ABOVE retains partial lowerbounds, not two invented exact values',
        'qualification':'descriptive, fixed exposed Eye vector; all ranks exploratory; no fit to Eye ciphertext or messages in Stage3/4; no-in-body-copy controls use the same R1p.6 source and keys with at most one motif per body',
        'ratio_reproduction_rule':'inclusive threshold >=Eye ratio, separately and jointly; interval rates when early exit leaves a ratio unresolved. No data-chosen tolerance around the Eye vector.',
        'exact_match_qualification':'Added arithmetic summary of sealed counter values, no new run or threshold. Ratios at least the known Eye values are the frozen reproduction endpoint; exact rational equalities are supplementary and exploratory.'})
    checkpoint('4_after_synthetic_counter');print(json.dumps({'groups':[{k:v for k,v in q.items() if k!='ratios'} for q in groups]},indent=2))
if __name__=='__main__':run()
