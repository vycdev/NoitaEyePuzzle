import json,math,statistics,collections,hashlib
from pathlib import Path
from compare import compare
from full import groups
R=Path(__file__).resolve().parent;G=R/'generated';O=R.parent/'fork_relative_source_kernel_20261029';B=Path('/Users/vycdev/code/NoitaEyePuzzle/results/fork_relative_source_kernel_20261029/generated')
rows=json.load(open(G/'derived_bins.json')); own={q['id']:q for q in rows};gs=groups();qmap={q['id']:q for q in gs};diff=[];counts=collections.Counter()
def check(cat,a,b,identifier=''):
 d=compare(a,b,path=cat+('/'+identifier if identifier else ''),coef=(cat=='coefficients'));diff.extend(d);counts[cat]+=1
origfit=json.load(open(O/'MODEL_FREEZE.json'));fit=json.load(open(G/'fit.json'))
check('coefficients',fit['coefficients'],origfit['coefficients']);check('objective',fit['objective'],origfit['negative_penalized_log_likelihood']);check('convergence',{'success':fit['success'],'message':fit['message'],'iterations':fit['iterations'],'training_opportunities':fit['opportunities']},{k:origfit[k] for k in ['success','message','iterations','training_opportunities']})
split={f"{q['q']['study']}:{q['q']['trial']}":q['split'] for q in gs if q['split']!='external'};original={x['group']:x['split'] for x in json.load(open(O/'GROUP_SPLIT.json'))['groups']};check('split',split,original)
source=json.load(open(B/'s0_packet_predictions.json'));external=json.load(open(B/'external_evaluation.json'));assert len(source)==288 and len(external)==448
for x in source:
 q=own[x['group']];check('packet_prediction',q['predicted'],x['predicted'],q['id']);check('packet_observed',q['observed'],x['observed'],q['id'])
for x in external:
 q=own[f"252:{x['cell']}:{x['trial']}"];check('packet_prediction',q['predicted'],x['predicted'],q['id']);check('packet_observed',q['observed'],x['observed'],q['id'])
def stats(values):
 v=sorted(values);n=len(v);return {'n':n,'median':float(statistics.median(v)),'mean':float(statistics.mean(v)),'central95':[float(v[math.floor(.025*n)]),float(v[math.ceil(.975*n)-1])]}
def agg(rs):
 v={'n':len(rs)}
 for name in ('S2','E8'):
  o=[r['observed'][name] for r in rs];p=[r['predicted'][name] for r in rs];e=[b-a for a,b in zip(o,p)];v[name]={'observed':stats(o),'predicted':stats(p),'packet_error':stats(e),'packet_MAE':statistics.mean(map(abs,e)),'median_error':statistics.median(p)-statistics.median(o)}
 v['bins']=[{'observed':stats([r['observed']['bins'][i] for r in rs]),'predicted':stats([r['predicted']['bins'][i] for r in rs])} for i in range(4)]
 v['S2_within20']=abs(v['S2']['median_error'])<=.2*v['S2']['observed']['median'];v['E8_within05']=abs(v['E8']['median_error'])<=.05;v['both']=v['S2_within20'] and v['E8_within05'];return v
out={};h=json.load(open(O/'HELDOUT_VALIDATION.json'))['groups']
for splitname in ('train','heldout'):
 for suffix in ('','229','234','en','fi'):
  name=splitname+(':'+suffix if suffix else '');rs=[r for r in rows if r['split']==splitname and (not suffix or qmap[r['id']]['q']['study']==suffix or qmap[r['id']]['q']['language']==suffix)];v=agg(rs);out[name]=v;check('aggregate_'+name,v,h[name])
e=json.load(open(O/'EXTERNAL_VALIDATION.json'));cells={}
for cell in sorted({r['cell'] for r in rows if r['split']=='external'},key=int):
 rs=[r for r in rows if r['split']=='external' and r['cell']==cell];v=agg(rs);v['cell_spec']=qmap[rs[0]['id']]['q']['cell'];cells[cell]=v;check('external_cell_'+cell,v,e['cells'][cell])
check('verdict',{'status':'PASS' if sum(v['both'] for v in cells.values())>=22 else 'KERNEL FAIL','score':[sum(v['both'] for v in cells.values()),len(cells)],'S2_only':sum(v['S2_within20'] for v in cells.values()),'E8_only':sum(v['E8_within05'] for v in cells.values())},{k:e[k] for k in ('status','score','S2_only','E8_only')})
cal=json.load(open(G/'calibration.json'));oldcal=json.load(open(O/'CALIBRATION.json'))['rows'];lookup={(r['split'],r['agree'],r['j_pre_bucket']):r for r in oldcal}
for r in cal:
 key=(r['split'],r['agree'],r['j_pre_bucket']);old=lookup[key];check('calibration',r,{k:old[k] for k in r},':'.join(map(str,key)))
assert len(cal)==len(oldcal)==36
pred_original=json.load(open(B/'external_predictions.json'));ref={(r['cell'],r['trial']):r['predicted'] for r in external};assert all(r['predicted']==ref[(r['cell'],r['trial'])] for r in pred_original) and len(pred_original)==448
(G/'clean_aggregates.json').write_text(json.dumps({'heldout_and_train':out,'external':cells},sort_keys=True,indent=2)+'\n');(G/'all_differences.json').write_text(json.dumps(diff,indent=2)+'\n')
by=collections.defaultdict(list)
for x in diff:by[x['path'].split('/')[0]].append(x)
summary={'compared':dict(counts),'nonzero_differences':len(diff),'tolerance_failures':sum(not x['pass'] for x in diff),'categories':{k:{'differences':len(v),'max_abs':max((x.get('abs',0) for x in v),default=0),'tolerance_failures':sum(not x['pass'] for x in v)} for k,v in by.items()},'limitations':'historical fit lacks status, evaluation count and gradient fields; compared all published convergence fields. All nonzero differences listed in generated/all_differences.json.'}
(R/'COMPARISON.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n');print(json.dumps(summary,indent=2))
