"""Verify isomorphs and truth-label copied cores before interpreting shifts."""
import itertools
import json
import sys
from collections import Counter

import related_text_models_20261025 as R
from related_text_models_20261025 import np,ROOT,OUT,GEN,get,put,guard,stamp,writecsv,A
from lag4_isomorph_precision import fast_scan
from related_text_models_estimator_20261025 import ratio

def summarize():
    guard('independent offset detector, core truth and uncertainty audit');rows=get('generated/ISOMORPH_TRUTH_ROWS.json');cases=get('ISOMORPH_CASES.json')['cases'];checks=0;truthcells=0
    for case in cases:
        for r in get(f'generated/ISOMORPH_CASE_{case["case"]}_CHECKS.json'):
            S=r['ciphertext'];pt=r['source']['plaintext'];assert [R.encode(r['key'],p) for p in pt]==S
            hs=[h for h in fast_scan({str(i):s[25:] for i,s in enumerate(S)},3,False) if h[2]-h[1]>=24 and 4*h[7]<=h[2]-h[1]]
            oracle=sorted((int(h[0]),int(h[3]),h[1]+25,h[2]+25,h[4]+25,h[4]-h[1],h[6]) for h in hs);actual=sorted((h['i'],h['j'],h['start'],h['end'],h['other_start'],h['offset'],h['strength']) for h in r['hits']);assert oracle==actual
            for h in r['hits']:
                corresponding=[pt[h['i']][t]==pt[h['j']][t+h['offset']] for t in range(h['start'],h['end'])];truthcells+=len(corresponding)
            checks+=1
    out=[]
    for case in cases:
        rr=[r for r in rows if r['case']==case['case']]
        for threshold in [3,5,7]:
            ss=[r for r in rr if r['strength']>=threshold];meta=np.zeros((len(ss),4),int)
            if len(ss):meta[:,0]=[r['trial'] for r in ss]
            for kind in ['all','within_triples']:
                use=np.array([kind=='all' or (r['i']<3 and r['j']<3) or (r['i']>=6 and r['j']>=6) for r in ss]);elig=np.ones(len(ss),bool)&use
                out.append(dict(case=case['case'],family=case['family'],source=case['source'],cell=case['cell'],threshold=threshold,selection=kind,hits=int(elig.sum()),full_span_precision=ratio(np.array([r['full_exact'] for r in ss]),elig,meta),core_exact_precision=ratio(np.array([r['core_exact'] for r in ss]),elig,meta),core_site_agreement=sum(r['core_agreements'] for r,u in zip(ss,use) if u)/max(1,sum(r['core_sites'] for r,u in zip(ss,use) if u)),nonzero_offset_hits=sum(r['offset']!=0 for r,u in zip(ss,use) if u)))
    eye=get('ISOMORPH_EYE.json')['features'];network=[]
    for c in cases:
        x=np.array(get(f'generated/ISOMORPH_CASE_{c["case"]}.json')['features']);names=[]
        for th in [3,5,7]:
            for scope in ['all','triples']:
                for s in ['total','zero_offset','nonzero_offset']:names.append(f'{scope}:strength{th}:{s}')
        for j,n in enumerate(names):network.append(dict(case=c['case'],family=c['family'],source=c['source'],feature=n,eye=eye[j],mean=float(x[:,j].mean()),q95=float(np.quantile(x[:,j],.95)),lower_add1=float((1+np.sum(x[:,j]<=eye[j]))/513),upper_add1=float((1+np.sum(x[:,j]>=eye[j]))/513)))
    writecsv('ISOMORPH_OFFSET_COMPARISON.csv',network)
    put('ISOMORPH_CORE_VALIDATION.json',dict(status='PASS',created_utc=stamp(),independent_detector_packets=checks,truth_cells=truthcells,results=out,scope='Fresh related-text public supplied-key laws, all9 pair searches, complete-packet EN/FI-stratified bootstrap. Precisions do not authenticate every Eye span or establish a language posterior.'))
    print(json.dumps(dict(status='PASS',packets=checks,rows=len(out))))

def interpretations():
    guard('conditional published-network offsets, preserving full-span authentication limits');assert get('ISOMORPH_CORE_VALIDATION.json')['status']=='PASS'
    raw=(ROOT/'data/derived/messages.json').read_bytes();assert R.sha(raw)=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';S={n:v['values'] for n,v in json.loads(raw)['messages'].items()};specs=[('A','east4',68,'west4',71,34),('B','west4',34,'east5',33,33),('C','west4',68,'east5',66,33),('D','west1',29,'east2',34,28),('E','east4',68,'east5',69,30)];rows=[];maps={}
    for ident,a,i,b,j,L in specs:
        x=S[a][i:i+L];y=S[b][j:j+L];mp={};rev={}
        for u,v in zip(x,y):assert (u not in mp or mp[u]==v) and (v not in rev or rev[v]==u);mp[u]=v;rev[v]=u
        cnt=Counter(x);core=[k for k,u in enumerate(x) if cnt[u]>1];rows.append(dict(id=ident,left=a,right=b,left_c1=[i-1,i-1+L],right_c1=[j-1,j-1+L],offset=j-i,strength=L-len(mp),core_positions_left_c1=[i-1+k for k in core],core_positions_right_c1=[j-1+k for k in core],conditional_edit_statement=f'If corresponding cores are copied text, {b} has net {j-i:+d} input units before this shared passage relative to {a}; insertions, deletions or unequal-length replacements can contribute. Whole span and boundary are not authenticated.'));maps[ident]=mp
    agree=[u for u,v in maps['A'].items() if v in maps['C'] and u in maps['E'] and maps['C'][v]==maps['E'][u]]
    assert len(agree)==25
    b=rows[1];c=rows[2];last_b=max(b['core_positions_left_c1']);first_c=min(c['core_positions_left_c1']);bounded=dict(left='west4',right='east5',left_anchor_interval_c1=[last_b,first_c],right_anchor_interval_c1=[last_b+b['offset'],first_c+c['offset']],net_right_minus_left_change=-1,interpretation='Conditional on both repeated cores being genuine copies, E5 loses one net unit relative to W4 between these anchors. This need not be one literal deletion; multiple edits or an unequal word replacement can have the same net change. The maximal-window gap alone does not localize it.')
    put('ISOMORPH_CONDITIONAL_EDIT_MAP.json',dict(created_utc=stamp(),status='CONDITIONAL_NOT_PLAINTEXT',relations=rows,timed_triangle=dict(oriented_relation='C after A equals E',distinct_labels=25,redundant=True,not_independent_evidence=True),between_B_C=bounded,original_key_gate_credit_or_change=0,no_unknown_key_fit=True))
    print(json.dumps(dict(relations=[{k:r[k] for k in ['id','left','right','offset','strength']} for r in rows],between_B_C=bounded)))

if __name__=='__main__':globals()[sys.argv[1]]()
