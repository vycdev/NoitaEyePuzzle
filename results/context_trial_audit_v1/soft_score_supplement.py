#!/usr/bin/env python3
"""Independent recomputation of soft-run position entropy and objective."""
import hashlib, json, math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'results/context_search_trial_v1'
SOFT=BASE/'soft_attempt02'
WEIGHT={26:ROOT/'results/recency_language_trial_v1/case_01.weights.txt',
        29:ROOT/'results/recency_language_trial_v1/case_02.weights.txt'}
OUT=Path(__file__).resolve().parent

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def j(p): return json.loads(p.read_text(encoding='utf-8'))
def calc(bodies,mapping,vocab,weights):
    pos=[label for body in bodies for label in body]
    counts=[0]*vocab
    for label in pos: counts[mapping[label]]+=1
    n=len(pos)
    h=-sum((x/n)*math.log(x/n) for x in counts if x and n)
    h=max(0.0,min(1.0,h/math.log(vocab)))
    q=0.0
    for body in bodies:
        z=[mapping[x] for x in body]
        for i in range(3,len(z)):
            a,b,c,d=z[i-3:i+1]
            q+=weights[((a*vocab+b)*vocab+c)*vocab+d]
    return counts,q,h,q*h

def main():
    reports={'format':'independent-soft-score-supplement-v1','cases':[]}
    for k in range(1,5):
        cid=f'case_{k:02d}'; inp=j(BASE/f'context_input_{cid}.json'); v=len(inp['alphabet']); bodies=inp['ciphertext_bodies']
        w=[float(x) for x in WEIGHT[v].read_text(encoding='ascii').split()]
        out=j(SOFT/f'soft_{cid}.json')['candidate']; rows=[('top',{'map':out['map'],'quad_sum':out['train_quad_sum'],'entropy':out['train_entropy'],'score':out['train_score']})]
        for mode in ('unconstrained_best','legal_best'):
            r=out.get(mode)
            if r: rows.append((mode,r['snapshot']))
        for rr in out['restart_results']:
            for mode in ('unconstrained','legal'):
                if rr.get(mode): rows.append((f"restart_{rr['restart']}.{mode}",rr[mode]['snapshot']))
        entries=[]
        for tag,snap in rows:
            counts,q,h,score=calc(bodies,snap['map'],v,w)
            entries.append({'record_id':tag,'saved_counts_match':counts==snap['counts'] if 'counts'in snap else None,
                'counts':counts,'saved_quad_sum':snap['quad_sum'],'independent_quad_sum':q,
                'quad_abs_diff':abs(q-snap['quad_sum']),'saved_entropy':snap['entropy'],
                'independent_entropy':h,'entropy_abs_diff':abs(h-snap['entropy']),
                'saved_score':snap['score'],'independent_score':score,
                'score_abs_diff':abs(score-snap['score'])})
        reports['cases'].append({'case_id':cid,'alphabet_size':v,'positions':sum(map(len,bodies)),
            'records':entries,'max_quad_abs_diff':max(x['quad_abs_diff'] for x in entries),
            'max_entropy_abs_diff':max(x['entropy_abs_diff'] for x in entries),
            'max_score_abs_diff':max(x['score_abs_diff'] for x in entries),
            'count_vector_mismatches':[x['record_id'] for x in entries if x['saved_counts_match'] is False]})
    p=OUT/'SOFT_SCORE_SUPPLEMENT.json';p.write_text(json.dumps(reports,indent=2,allow_nan=False)+'\n',encoding='utf-8');print(p)

if __name__=='__main__': main()
