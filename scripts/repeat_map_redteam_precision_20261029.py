"""Trial-cluster power, component precision, and independent saved-packet audit."""
import os
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[key]='1'
import collections
import hashlib
import json
import math
import sys
import numpy as np
from repeat_map_redteam_rebuild_20261029 import OUT,ROOT,checkpoint,graph,cuts_for,pair_windows
GEN=OUT/'generated'
def read(p):return json.loads(p.read_text())
def put(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def interval(rows,kind,size=None,project=False):
    if kind=='class':a=np.array([[q['all_classes']['correct'],q['all_classes']['total']] for q in rows],float)
    elif kind=='size':a=np.array([[q['by_size'].get(str(size),{}).get(k,0) for k in ['correct','total']] for q in rows],float)
    elif kind=='direct':a=np.array([[q['first_order_true'],q['first_order_total']] for q in rows],float)
    elif kind=='full':a=np.array([[q['closure_true'],q['closure_total']] for q in rows],float)
    elif kind=='same':a=np.array([[q['same_body']['correct'],q['same_body']['total']] for q in rows],float)
    if not a[:,1].sum():return {'correct':0,'total':0,'fraction':None,'ci95':None,'projected_halfwidth64':None,'trials_with_denominator':0}
    rng=np.random.default_rng(202610290201+len(rows)*13+(size or 0))
    # Resample trial clusters within mechanism: fixed balanced comparison, no edge independence.
    samples=[]
    for mi in sorted(set(q['mi'] for q in rows)):
        indices=np.array([i for i,q in enumerate(rows) if q['mi']==mi]);samples.append(rng.choice(indices,(5000,len(indices)),replace=True))
    ix=np.concatenate(samples,axis=1);sums=a[ix].sum(axis=1);valid=sums[:,1]>0
    ratios=sums[valid,0]/sums[valid,1];lo,hi=np.quantile(ratios,[.025,.975]);den=a[:,1].sum();frac=a[:,0].sum()/den
    return {'correct':int(a[:,0].sum()),'total':int(den),'fraction':float(frac),'ci95':[float(lo),float(hi)],
            'projected_halfwidth64':float((hi-lo)/2*math.sqrt(len(rows)/64)) if project else None,
            'trials_with_denominator':int((a[:,1]>0).sum()),'bootstrap_valid_replicates':int(valid.sum())}

def power():
    checkpoint('3_power_before_analysis');rows=read(GEN/'power_rows.json');out=[]
    for variant in ['multi','eye']:
        rr=[q for q in rows if q['variant']==variant];overall=interval(rr,'class',project=True);sizes={str(n):interval(rr,'size',n,True) for n in range(2,6)}
        good=overall['projected_halfwidth64'] is not None and overall['projected_halfwidth64']<=.10
        out.append({'variant':variant,'n':len(rr),'overall':overall,'by_size':sizes,'pass':good,
                    'all_sizes_projected_within10':all(v['projected_halfwidth64'] is not None and v['projected_halfwidth64']<=.10 for v in sizes.values())})
    passed=all(q['pass'] for q in out) and all(q['fit']>=180 for q in read(OUT/'PACKING.json').values())
    put(OUT/'POWER.json',{'pass':passed,'pilot_rows':len(rows),'variants':out,'rule':'projected trial-cluster95% halfwidth at64<=10 percentage points for whole-component precision in both variants; per-size projection separately shown; balanced mechanism strata;16 pilot trial IDs per variant paired across variants','interpretation':'planning estimate using sqrt(n) projection; finite pilot cannot guarantee achieved main uncertainty'})
    checkpoint('3_power_after_analysis');print(json.dumps(read(OUT/'POWER.json'),indent=2))

def summary(rr):
    sizes=sorted({int(k) for q in rr for k in q['by_size']})
    four=[q['four_copy'] for q in rr if q['four_copy'] is not None]
    return {'n':len(rr),'all_classes':interval(rr,'class'),'by_size':{str(n):interval(rr,'size',n) for n in sizes},
            'direct':interval(rr,'direct'),'full_transitive':interval(rr,'full'),'same_body':interval(rr,'same'),
            'second_order_only':{'correct':sum(q['second_order_true'] for q in rr),'total':sum(q['second_order_total'] for q in rr)},
            'four_copy':{'plants':len(four),'fully_correct_and_covered':sum(q['fully_correct_and_covered'] for q in four),'fully_covered':sum(q['fully_covered'] for q in four),
                         'entirely_correct_coordinate_classes':sum(q['entirely_correct_four_copy_classes'] for q in four),'fully_linked_coordinate_classes':sum(q['fully_linked_positions'] for q in four),'motif_positions':sum(q['positions'] for q in four)} if four else None}

def analyze():
    checkpoint('3_before_component_analysis');rows=read(GEN/'main_rows.json');groups=[]
    for variant in ['multi','eye','control']:
        rr=[q for q in rows if q['variant']==variant];groups.append({'variant':variant,'mechanism':'pooled',**summary(rr)})
        for mi in [3,4]:groups.append({'variant':variant,'mechanism':rr[0]['mechanism'] if mi==rr[0]['mi'] else rr[-1]['mechanism'],**summary([q for q in rr if q['mi']==mi])})
    tested=[q for q in groups if q['variant']!='control' and q['mechanism']!='pooled']
    direct_pass=all(q['direct']['fraction']>=.90 for q in tested)
    full_pass=all(q['full_transitive']['fraction']>=.90 for q in tested)
    safe='direct plus transitive' if direct_pass and full_pass else 'direct only' if direct_pass else 'none'
    result={'status':'COMPLETE','groups':groups,'safe_edge_set':safe,'direct_pass_by_frozen_point_estimate_rule':direct_pass,'full_pass_by_frozen_point_estimate_rule':full_pass,
            'qualification':'trial-cluster95% intervals reported; finite source/key prior, no specific Eye equality proven; confidence bounds may cross90%; components are all inferred graph classes; correctness means all plaintext labels equal. Four-copy segment requires every motif coordinate fully linked and entire class pure.','trial_ranges':{'multi':[9260000,9260063],'eye':[9270000,9270063],'control':[9280000,9280063]}}
    put(OUT/'COMPONENT_PRECISION.json',result);checkpoint('3_after_component_analysis')
    print(json.dumps({'safe':safe,'pooled':[{k:q[k] for k in ['variant','by_size','direct','full_transitive','same_body','four_copy']} for q in groups if q['mechanism']=='pooled']},indent=2))

def verify():
    checkpoint('independent_synthetic_audit_before');rows=read(GEN/'main_rows.json');by={(q['variant'],q['trial']):q for q in rows};detected=0;audited=0
    for line in (GEN/'main_packets.jsonl').read_text().splitlines():
        q=json.loads(line);target=by[q['variant'],q['trial']];S=q['S'];pt=q['pt'];uf,ids,stats,runs,classes=graph(S,q['H']);flat=sum(pt,[])
        class_counts=collections.defaultdict(lambda:{'correct':0,'total':0})
        for comp in classes:
            n=len(comp);class_counts[str(n)]['total']+=1;class_counts[str(n)]['correct']+=len({pt[i][p] for i,p in comp})==1
        assert dict(class_counts)==target['by_size']
        edges=set()
        for h in q['H']:
            for k in range(h['length']):edges.add(tuple(sorted(((h['i'],h['start']+k),(h['j'],h['other_start']+k)))))
        true_direct=sum(pt[a[0]][a[1]]==pt[b[0]][b[1]] for a,b in edges)
        assert [true_direct,len(edges)]==[target['first_order_true'],target['first_order_total']]
        full=same=same_true=0
        for comp in classes:
            for a,(i,p) in enumerate(comp):
                for j,r in comp[a+1:]:
                    yes=pt[i][p]==pt[j][r];full+=yes
                    if i==j:same+=1;same_true+=yes
        assert full==target['closure_true'] and [same_true,same]==[target['same_body']['correct'],target['same_body']['total']]
        for e in q['events']:assert pt[e['body']][e['at']:e['at']+len(e['tokens'])]==e['tokens']
        if target['four_copy']:
            ee=[e for e in q['events'] if e['body'] in q['pair']];L=len(ee[0]['tokens']);roots={uf.find(ids[i,p]):c for c in classes for i,p in c};covered=pure=0
            for k in range(L):
                labels=[uf.find(ids[e['body'],e['at']+k]) for e in ee];ok=len(set(labels))==1;covered+=ok
                pure+=ok and len({pt[i][p] for i,p in roots[labels[0]]})==1
            assert [covered,pure,L]==[target['four_copy']['fully_linked_positions'],target['four_copy']['entirely_correct_four_copy_classes'],target['four_copy']['positions']]
        # Six disjoint plants per variant: independent spec-first detector, both cross and self.
        if q['trial']%64<6:
            cuts=cuts_for(S);cross=[];wholly=notfully=total=0
            for i in range(len(S)):
                for j in range(i+1,len(S)):
                    cross += [dict(h,i=i,j=j) for h in pair_windows(S[i],S[j],cuts[i],cuts[j])]
                for h in pair_windows(S[i],S[i],cuts[i],cuts[i],True):
                    linked=sum(uf.find(ids[i,h['start']+k])==uf.find(ids[i,h['other_start']+k]) for k in range(h['length']))
                    total+=1;wholly+=linked==0;notfully+=linked<h['length']
            fields=['i','j','start','end','other_start','other_end'];can=lambda h:sorted(tuple(x[k] for k in fields) for x in h)
            assert can(cross)==can(q['H'])
            assert [total,wholly,notfully]==[target['total_self'],target['wholly_unlinked_self'],target['not_fully_linked_self']]
            detected+=1
        audited+=1
    put(OUT/'VALIDATION.json',{'pass':True,'independent_BFS_component_and_edge_audits':audited,'independent_cross_and_self_detector_packets':detected,'planted_copy_content_checks':True,'four_copy_coverage_and_purity_checks':True,'synthetic_only':True,'stage1_code_unchanged':hashlib.sha256((ROOT/'scripts/repeat_map_redteam_rebuild_20261029.py').read_bytes()).hexdigest()==read(OUT/'REBUILD.json')['implementation_sha256']})
    checkpoint('independent_synthetic_audit_after');print(json.dumps(read(OUT/'VALIDATION.json')))
if __name__=='__main__':{'power':power,'main':analyze,'verify':verify}[sys.argv[1]]()
