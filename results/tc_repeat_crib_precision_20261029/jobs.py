import json,pathlib,sys
stage=sys.argv[1]; start={'pilot':147020000,'main':147100000}[stage]; n={'pilot':32,'main':128}[stage]
trials=[]; en=[];fi=[]; t=start
while len(en)<n//2 or len(fi)<n//2:
 pool=en if t%9<3 else fi
 if len(pool)<n//2: pool.append(t)
 t+=1
for a,b in zip(en,fi):trials.extend([a,b])
jobs=[]
for t in trials:
 for id,level in [('T0',3),('T0',0),('TB3',3)]: jobs.append({'id':id,'level':level,'m':16,'c':.015673386,'trial':t})
pathlib.Path('results/tc_repeat_crib_precision_20261029/generated/'+stage+'_jobs.json').write_text(json.dumps(jobs)+'\n')
