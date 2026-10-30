import json,hashlib,sys
from pathlib import Path
from fractions import Fraction as F
from replay import HERE,BOOKS,clock,save,bound
clock('producer_comparison_start')
p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/prime_degree_group_registers_20261030'); which=sys.argv[1] if len(sys.argv)>1 else 'corrected_first'; ours=json.loads((HERE/'generated'/which/'result.json').read_text());books=json.loads(BOOKS.read_text()); laws=json.loads((p/'EXACT_LAWS.json').read_text()); glob=json.loads((p/'UNIFORM_GLOBAL_MAXIMUM.json').read_text()); errs=[]; checked={'book_denominators':0,'book_histograms':0,'integer_counts':0,'curves':0,'moments':0,'menu_values':0,'menu_winners':0,'bound_values':0};
def eq(label,a,b):
 if a!=b:errs.append({'field':label,'ours':str(a),'producer':str(b)})
def rat(x):return F(int(x['numerator']),int(x['denominator']))
for book in books:
 bid=str(book['book']);prod=json.loads((p/'generated'/f'book{bid}_exact.json').read_text());actual=ours['tables'][bid]; eq(bid+'.denominator',ours['source'][bid]['pairs'],prod['forks']);checked['book_denominators']+=1;eq(bid+'.histogram',ours['source'][bid]['histogram'],prod['histogram']);checked['book_histograms']+=1
 eq(bid+'.key_set',set(actual),{c['id'] for c in prod['cells']})
 for c in prod['cells']:
  for law in ['natural','absorbed']:
   for i,(a,b) in enumerate(zip(actual[c['id']][law],c[law+'_counts'])):eq(f'{bid}.{c["id"]}.{law}.{i+1}',a,b);checked['integer_counts']+=1
   eq(f'{bid}.{c["id"]}.{law}.length',len(actual[c['id']][law]),len(c[law+'_counts']))
prod_ids={c['id'] for c in laws['cells']};eq('aggregate cell ids',set(ours['aggregate']),prod_ids)
for c in laws['cells']:
 for law in ['natural','absorbed','uniform']:
  a=ours['aggregate'][c['id']][law];b=c[law];eq(f'{c["id"]}.{law}.curve length',len(a['curve']),len(b['curve']))
  for i,(v,w) in enumerate(zip(a['curve'],b['curve'])):eq(f'{c["id"]}.{law}.curve.{i+1}',F(v),rat(w));checked['curves']+=1
  for i,j in [('S2','S2'),('E8','E8'),('ratio','rise_ratio')]:eq(f'{c["id"]}.{law}.{i}',F(a[i]),rat(b[j]));checked['moments']+=1
for group in laws['menu_maxima']:
 for law in ['natural','absorbed','uniform']:
  for metric,pmetric,cell in [('S2','S2','S2_cell'),('ratio','rise_ratio','rise_cell')]:
   row=ours['maxima'][group['group']][law][metric];eq(f'{group["group"]}.{law}.{metric}',F(row['value']),rat(group[law][pmetric]));checked['menu_values']+=1
   eq(f'{group["group"]}.{law}.{metric}.argmax',row['ties'],[group[law][cell]]);checked['menu_winners']+=1
for name in ['en','fi']:
 pc=next(x for x in glob['proof_constants'] if x['language']==name);eq(name+'.coefficient',F(ours['bound'][name]['coefficient']),rat(pc['loss_coefficient']));checked['bound_values']+=1
eq('ambient S2',F(ours['bound']['ambient_S2']),rat(glob['maximum']['S2']));checked['bound_values']+=1
curve=[]
for lag in range(1,33):
 curve.append(sum((sum((F(sum(b['histogram'][1:lag+1]),sum(b['histogram'])) for b in books if b['language']==lang),F(0))/sum(b['language']==lang for b in books) for lang in ['en','fi']),F(0))/2)
for i,(a,b) in enumerate(zip(curve,glob['maximum']['curve'])):eq(f'global curve.{i+1}',a,rat(b));checked['bound_values']+=1
eq('global E8',sum(curve[:8])/sum(curve),rat(glob['maximum']['E8']));checked['bound_values']+=1
eq('global ratio',sum(curve[4:8])/sum(curve[:4]),rat(glob['maximum']['rise_ratio']));checked['bound_values']+=1
sources=[p/'EXACT_LAWS.json',p/'UNIFORM_GLOBAL_MAXIMUM.json']+[p/'generated'/f"book{b['book']}_exact.json" for b in books]
save(HERE/('COMPARISON_REBUILD.json' if which=='corrected_rebuild' else 'COMPARISON.json'),{'status':'PASS' if not errs else 'MISMATCH','checks':checked,'mismatch_count':len(errs),'first_mismatches':errs[:10],'producer_sha256':{str(s):hashlib.sha256(s.read_bytes()).hexdigest() for s in sources},'ties':ours['maxima']});clock('producer_comparison_checkpoint');print(json.dumps({'status':'PASS' if not errs else 'MISMATCH','checks':checked,'count':len(errs),'first':errs[:2]},indent=2))
