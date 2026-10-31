from core752 import *
from retention750 import retained
from scipy.stats import spearmanr

def stage5():
 clock('stage5_before');t0=time.monotonic();rows=list(stream(G/'main/rows.jsonl'));by={(r['trial'],r['id']):r for r in rows};ret=[]
 for p in stream(G/'main/packets.jsonl'):
  if p['control']:continue
  r=by[p['trial'],p['id']];v=retained(ES,edges(p['H']));ret.append(dict(trial=p['trial'],id=p['id'],language=p['language'],book=p['book']['book'],CM=r['CM'],J=r['J'],**{k:v[k] for k in ('strict','position_recall','split_classes','strict_classes','J_true','merged_components')}))
 with (G/'retention_rows.jsonl').open('w') as f:
  for r in ret:f.write(json.dumps(r)+'\n')
 out={}
 for m in load(P/'MAIN_ALLOCATION.json')['arms']:
  for subset in ('all','CM'):
   v=[r for r in ret if r['id']==m and (subset=='all' or r['CM'])];tags=[(r['language'],r['book']) for r in v]
   out[m+'/'+subset]=dict(n=len(v),split_blocks=sum(r['split_classes']>0 for r in v),metrics={f:boot([r[f] for r in v],tags) for f in ('strict','position_recall','split_classes','strict_classes','J_true','merged_components')} if v else {})
 save('RETENTION.json',dict(status='DESCRIPTIVE',groups=out,interpretation='Split planted classes can contribute multiple detected components to J; strictrecall/positionrecall show whether CM J is intactmap carriage. No gate or label influence.'))
 failures={}
 for m in load(P/'MAIN_ALLOCATION.json')['arms']:
  v=[r for r in rows if r['id']==m];failures[m]=dict(first_failed=dict(collections.Counter(next((f for f,b in gates(r).items() if not b),'PASS') for r in v)),one_gate_short=dict(collections.Counter(next(f for f,b in gates(r).items() if not b) for r in v if sum(not b for b in gates(r).values())==1)))
 save('FAILURE_ATTRIBUTION.json',dict(status='DESCRIPTIVE',gate_order=GATE_ORDER,arms=failures))
 frame=[]
 for stage in ('screen','frame_report'):
  path=O/'generated'/stage/'packets.jsonl';selected=[]
  for p in stream(path):
   if p['machine']=='FRAME_PRODUCT_c32' and not p['control'] and p['w'] in ('R0',0):selected.append(p)
  ids={(p['trial'],p['id']) for p in selected};stored={}
  for r in stream(path.with_name('rows.jsonl')):
   if (r['trial'],r['id']) in ids:stored[r['trial'],r['id']]=r
  for p in selected:
   r=copy.deepcopy(stored[p['trial'],p['id']]);delimiter=p['key']['letter_map'].index(0);r['delimiter_share']=sum(w.count(delimiter) for w in p['pt'])/1027;r['retention']=retained(ES,edges(p['H']));r['cohort']=stage;frame.append(r)
 groups={}
 for stage in ('screen','frame_report'):
  for w in ('R0',0):
   v=sorted([r for r in frame if r['cohort']==stage and r['w']==w],key=lambda r:(r['delimiter_share'],r['trial']))
   if not v:continue
   qgroups={}
   for k in range(4):
    vv=v[k*len(v)//4:(k+1)*len(v)//4];tags=[(r['language'],r['book']['book']) for r in vv];z=dict(n=len(vv),delimiter_share=qs([r['delimiter_share'] for r in vv]))
    for f in ('S2','E8','R','J'):z[f]=boot([r[f] for r in vv],tags)
    z['strict_recall']=boot([r['retention']['strict'] for r in vv],tags);z['bins']=[boot([sum(r['lag'][a-1:b]) for r in vv],tags) for a,b in BINS];z['floors']={f:sum(gates(r)[f] for r in vv) for f in FLOORS};z['joint']=sum(r['joint'] for r in vv);z['mask_exact']=sum(r['mask_exact'] for r in vv);z['runs13']=dict(blocks=sum(r['runs13']>0 for r in vv),runs=sum(r['runs13'] for r in vv));qgroups['Q'+str(k+1)]=z
   corr=spearmanr([r['delimiter_share'] for r in v],[r['S2'] for r in v]);groups[stage+'/'+str(w)]=dict(n=len(v),quartiles=qgroups,spearman_S2=dict(rho=float(corr.statistic),p=float(corr.pvalue)))
 save('FRAME_SPLIT.json',dict(status='DESCRIPTIVE',posthoc=True,delimiter='plaintext letter whose key.letter_map entry equals0; realized share across1027 characters; quartiles within savedcohort/w ordered by share then trial',groups=groups))
 save('SWAP_CROSS_STATUS.json',dict(status='NOT_RUN',reason='Optional newdraw requires at least15minutes remaining inside15minute Stage5 after mandatory savedrow reports; this condition is not satisfied.',label_influence=False));save('STAGE5_CHECKPOINT.json',dict(status='PASS',seconds=time.monotonic()-t0,limit=900));clock('stage5_checkpoint')
if __name__=='__main__':stage5()
