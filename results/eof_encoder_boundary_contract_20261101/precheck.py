print('STEP835_PRECHECK_FIRST_STATEMENT', flush=True)
import faulthandler; faulthandler.enable()
import signal; signal.alarm(0)
import os, sys, itertools, json, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'), XDG_CACHE_HOME=str(ROOT/'generated/cache'))
start=time.process_time()
tot={'words':0,'source_labels':0,'pairs':0,'boundary_refs':0,'blocks':0,'block_labels':0,'prefix_suffix_labels':0,'deck_labels':0}
cells=[]
for n,a,limit in [(7,2,5),(11,3,3)]:
    words=[w for l in range(limit+1) for w in itertools.product(range(a),repeat=l)]
    pairs=[(x,y) for x in words for y in words if len(x)==len(y)]
    cells.append({'N':n,'A':a,'max_length':limit,'words':len(words),'pairs':len(pairs)})
    tot['words']+=len(words); tot['source_labels']+=sum(map(len,words))
    tot['deck_labels']+=sum(n*(len(w)+1) for w in words)
    for x,y in pairs:
        l=len(x);tot['pairs']+=1;tot['boundary_refs']+=(l+1)**2
        tot['prefix_suffix_labels']+=4*l
        for i in range(l+1):
            for j in range(l+1):
                for k in range(min(l-i,l-j)+1):
                    if x[i:i+k]==y[j:j+k]:
                        tot['blocks']+=1;tot['block_labels']+=k
recipes=[]
for a in [27,30]:
    for naming in ['identity','reversal']:
        recipes.append({'id':f'A{a}_{naming}_opening','N':83,'A':a,'naming':naming,'x':[0,1,2,3,4,5,6,7,8,9,10,a-1],'y':[0,1,2,3,4,5,6,7,8,9,10,a-2]})
        recipes.append({'id':f'A{a}_{naming}_ending','N':83,'A':a,'naming':naming,'x':[a-1,a-2,2,3,4,5,6,7,8,9,0,1],'y':[a-3,a-4,2,3,4,5,6,7,8,9,0,1]})
for r in recipes:
    n=r['N'];x=tuple(r['x']);y=tuple(r['y']);l=len(x)
    tot['words']+=2;tot['source_labels']+=2*l;tot['deck_labels']+=2*n*(l+1)
    tot['pairs']+=1;tot['boundary_refs']+=(l+1)**2;tot['prefix_suffix_labels']+=4*l
    for i in range(l+1):
        for j in range(l+1):
            for k in range(min(l-i,l-j)+1):
                if x[i:i+k]==y[j:j+k]:tot['blocks']+=1;tot['block_labels']+=k
# Four full catalogues, both laws. State references represent complete deck maps;
# no N!-search or per-block expansion. Conservatively charge fixed operation bounds.
labels_four=4*2*(16*tot['deck_labels']+8*tot['block_labels']+2*tot['prefix_suffix_labels']+16*tot['source_labels'])
physical_four=4*2*4*tot['words']
out={'schema':1,'cells':cells,'native_recipes':recipes,'per_law_catalogue':tot,
     'full_catalogues':4,'labels_four_bound':labels_four,'physical_rows_four_bound':physical_four,
     'control_label_allowance':150000,'control_physical_allowance':2000,
     'inclusive_labels_bound':labels_four+150000,'inclusive_physical_rows_bound':physical_four+2000,
     'CPU_unmetered_preparation_delivery_allowance':200,'forecast_rule':'2*(200+measured_supervised_CPU+2*pilot_A_B_CPU+20)<600',
     'precheck_cpu':time.process_time()-start,
     'bound_explanation':'16 deck passes cover both transducers, inverse, re-encryption, state/permutation consumer and maps; 8 labels per matched-block symbol cover both production and independent consumer covariance/literal/partition verification; prefix/suffix equalities use incremental masks, 2*4L checks; 16 source-length label passes cover output/inverse/causality scans. No domain reduction.',
     'retained_initial_bound':'generated/precheck_attempt1.json: loose 15915920 bound, no transduction/outcomes; refined shared-state references and incremental checks on unchanged corpus'}
out['feasible']=out['inclusive_labels_bound']<=6000000 and out['inclusive_physical_rows_bound']<=100000
(ROOT/'PRECHECK.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(out,sort_keys=True))
assert out['feasible']
