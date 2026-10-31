import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import common755 as M
from common755 import *
import runpy
if __name__=='__main__':
 clock('late_table_rebuild_before');empty=G/'late_tables_empty';empty.mkdir(exist_ok=False);products={};original_save=M.save
 def output(name,z):
  p=empty/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(canon(z)+'\n');assert canon(json.loads(p.read_text()))==canon(json.loads((D/name).read_text())),name;products[name]=digest(z)
 M.save=output
 try:runpy.run_path(str(D/'pair_covariance755.py'),run_name='__main__')
 finally:M.save=original_save
 rect=json.loads((D/'RECTANGLE.json').read_text());obj=json.loads((G/'rectangle_objects.json').read_text());rows=readrows(G/'rectangle_rows.jsonl');tail={}
 for l in LANGS:
  p=np.array(rect['tail_prediction'][l]['predicted_values']);y=matrix(rows,l,'bin33_64').mean(0);v=rect['languages'][l]['bin33_64']['signed']['key'];cov=float(np.cov(p,y,ddof=1)[0,1]);tail[l]={'unfitted_explained_key_variance_fraction':(2*cov-float(p.var(ddof=1)))/v if v>0 else None,**rect['tail_prediction'][l]}
 output('TAIL_FORMULA_CARD.json',{'status':'LATE_DESCRIPTIVE','languages':tail})
 rs=readrows(G/'held_rows.jsonl');n=json.loads((D/'SCREEN.json').read_text())['selected_per_language'];per=[];old=json.loads((D/'PER_KEY.json').read_text());oldby={(r['language'],r['index']):r for r in old};maxdelta=-1
 for l in LANGS:
  cm=float(matrix(rs,l,'E8')[:,n:].mean())
  for j in range(2*n):
   rr=[r for r in rs if r['language']==l and r['key_index']==j];o=oldby[l,j];means={f:float(np.mean([value(r,f) for r in rr])) for f in METRICS};assert abs(means['E8']-o['E8'])<1e-14 and abs(means['S2']-o['S2'])<1e-14 and abs(means['J']-o['J'])<1e-14;assert sum(r['C5'] for r in rr)==o['C5'];maxdelta=max(maxdelta,cm-means['E8']);per.append({'language':l,'role':'selected' if j<n else 'control','key_trial':rr[0]['key_trial'],'key_hash':rr[0]['key_hash'],'sources':len(rr),'means':means,'C5_count':sum(r['C5'] for r in rr)})
 output('PER_KEY_CARD.json',{'status':'LATE_DESCRIPTIVE','keys':per});assert maxdelta<.10 and json.loads((D/'TAIL.json').read_text())['candidates']==0
 save('LATE_TABLE_REBUILD.json',{'status':'DONE','empty_directory':str(empty.relative_to(ROOT)),'canonical_products':products,'original_PER_KEY_crosschecked':True,'largest_held_control_minus_key_E8':maxdelta,'no_tail_candidate_threshold_check':True});clock('late_table_rebuild_checkpoint');print('LATE_TABLES_REBUILT',flush=True)
