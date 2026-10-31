print('777_DESCRIBE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from campaign777 import *
import stage1_777 as ST1
def saved_rebuild():
 clock('descriptive_saved_rebuild_before');rr=list(rows(SAVED/'rows.jsonl'));assert len(rr)==34816;by=collections.defaultdict(list)
 for r in rr:by[r['id']].append(r)
 rebuilt={a:ST1.raw_summary(v)for a,v in sorted(by.items())};assert canon(rebuilt)==canon(read(D/'SAVED_CENSUS.json')['cells'])
 old=read(D/'EYE_LATE_ANATOMY.json');sites=[(i,j,t,t-S.FORK[i,j])for i,j,t in S.BASE if 17<=t-S.FORK[i,j]<=32];assert len(sites)==34;assert canon(ST1.site_counts(sites))==canon(old['counts'])
 agg={a:collections.defaultdict(lambda:[0,0])for a in ST1.ARMS};an={a:[]for a in ST1.ARMS};seen=collections.Counter();objects=[]
 for q in rows(SAVED/'packets.jsonl'):
  a=q['id']
  if a not in ST1.ARMS or seen[a]>=256:continue
  seen[a]+=1;ss=[]
  for i,j,f in S.TREE:
   for g in range(17,33):
    if f+g<min(L[i],L[j])and q['S'][i][f+g]==q['S'][j][f+g]:ss.append((i,j,f+g,g))
  ST1.kernel_add(q,agg[a]);an[a].append(ST1.site_counts(ss));objects.append(dict(trial=q['trial'],id=a,packet_object_hash=digest(q),source_hash=q['source_hash']))
  if all(seen[a]==256 for a in ST1.ARMS):break
 kernels={a:ST1.kernel_summary(agg[a],256)for a in ST1.ARMS};assert canon(kernels)==canon(read(D/'TIE_KERNEL_TABLES.json')['cells'])
 ec=old['counts'];mids={a:{gr:{lag:{metric:dict(Eye=target[metric],midrank=(sum(x[gr][lag][metric]<target[metric]for x in an[a])+.5*sum(x[gr][lag][metric]==target[metric]for x in an[a]))/256,distribution=desc([x[gr][lag][metric]for x in an[a]]))for metric in ['raw','event','rank']}for lag,target in ll.items()}for gr,ll in ec.items()}for a in ST1.ARMS}
 prior=read(D/'EYE_SUBBIN_MIDRANKS.json');assert canon(mids)==canon(prior['cells'])and canon(objects)==canon(prior['objects'])
 exact=[]
 for a,cs in kernels.items():
  vv=cs['tables']
  for d in range(1,33):
   x=vv.get('3/d='+str(d)+'/tied');y=vv.get('4/d='+str(d)+'/tied')
   if x and y:exact.append(dict(cell=a,d=d,bin3=x,bin4=y,bin4_minus_bin3=y['rate']-x['rate'],at_least200_each=x['n']>=200 and y['n']>=200))
 save('FIXED_D_LAG_CONTRASTS.json',dict(role='LATE_DESCRIPTIVE',tables=exact,zero_verdict_weight=True,scope='Conditional histories differ even at fixed d; no causal lag effect or independent-pair p-value asserted.'))
 save('DESCRIPTIVE_EMPTY_REBUILD.json',dict(passed=True,input_rows=34816,input_packets=dict(seen),canonical_tables=['SAVED_CENSUS.cells','EYE_LATE_ANATOMY.counts','TIE_KERNEL_TABLES.cells','EYE_SUBBIN_MIDRANKS.cells_and_objects'],hashes={n:sha(D/n)for n in ['SAVED_CENSUS.json','EYE_LATE_ANATOMY.json','TIE_KERNEL_TABLES.json','EYE_SUBBIN_MIDRANKS.json']},fresh_cipher_draws=0))
def kernels(stage):
 clock('main_kernel_before',dataset=stage);agg={};seen=collections.Counter();parent={};obj=[]
 for q in rows(G/stage/'packets.jsonl'):
  a=q['id']
  if not q['control']:parent[a]=q
  lang=q['language']
  if seen[a,lang]>=128:continue
  q0=q if not q['control']else dict(q,pt=parent[a.removesuffix('_NULL')]['pt']);seen[a,lang]+=1
  if a not in agg:agg[a]=collections.defaultdict(lambda:[0,0])
  ST1.kernel_add(q0,agg[a]);obj.append(dict(trial=q['trial'],id=a,language=lang,object_hash=digest(q)))
 expected=list(read(D/(stage.upper()+'_TIMING.json'))['expected']);assert all(seen[a,'en']==seen[a,'fi']==128 for a in expected)
 cs={a:ST1.kernel_summary(v,256)for a,v in sorted(agg.items())};save(stage.upper()+'_KERNEL_TABLES.json',dict(role='DESCRIPTIVE',source=stage,blocks_per_cell=256,balanced=True,cells=cs,objects=obj,null_d_scope='Null d is from its parent synthetic plaintext; not a recovered null plaintext.'))
def main():
 clock('descriptive_before');saved_rebuild();stage='main'if(G/'main/rows.jsonl').exists()else'pilot';kernels(stage);checkpoint('descriptive',passed=True,main_kernel_stage=stage,Eye17to32_gap='UNAVAILABLE_FROM_ALLOWED_RECEIPT',zero_score_weight=True)
if __name__=='__main__':main()
