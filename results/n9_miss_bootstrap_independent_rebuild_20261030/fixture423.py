#!/usr/bin/env python3
import hashlib,json,pathlib,sys,shutil
from fractions import Fraction as F
from rebuild423 import pool,bootstrap,vectors,classify,dump,load
root=pathlib.Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=True)
a=bytes([0]*20+[1]*10);b=bytes([0,1]*15)
def c(t,m):return {'tokens':t.hex(),'sha256':hashlib.sha256(t).hexdigest(),'source':'1','conditional':str(m)}
def run(path,rows):
 path.mkdir(parents=True,exist_ok=True);dump(path/'export.json',rows);raw=(path/'export.json').read_bytes(); p=pool(load(path/'export.json'),2);dump(path/'pool.json',p); assert p['selected']==0
 plant=1;v=vectors(8);bt=bootstrap(p,plant,v); agree=sum(p['balls'][s]==p['balls'][p['selected']] for s in p['seed_selected'] if s is not None);different=len({tuple(p['balls'][s]) for s in p['seed_selected'] if s is not None})>1
 label=classify(8,True,agree,different,False,True,bt['interval'][0],bt['delta'],bt['seed_sd']); result={'export_sha256':hashlib.sha256(raw).hexdigest(),'gap':bt['delta'],'interval':bt['interval'],'label':label}; dump(path/'classification.json',result);(path/'report.txt').write_text(f"Export {result['export_sha256']}; gap {bt['delta']:.17g}; label {label}.\n");return result
changes=[]
for k in range(64):
 rows=[{'seed':423000000+k*8+i,'draws':i+1,'classes':[c(a,F(1,2)),c(b,F(1,2))]} for i in range(8)]
 x=run(root/str(k)/'before',rows)
 for row in rows:row['classes'][0]['conditional']=str(F(3,4))
 y=run(root/str(k)/'after',rows)
 assert x['label']=='UNRESOLVED' and y['label']=='STABLE-INFORMATION' and x['gap']==0 and y['gap']>0 and x['export_sha256']!=y['export_sha256'];changes.append([x['gap'],y['gap']])
# Distinct discovered classes with identical radius neighborhood, plus missing class and source-zero cases.
r=[{'seed':1,'draws':1,'classes':[c(a,1),c(bytes([0]*19+[1]+[1]*10),1)]},{'seed':2,'draws':2,'classes':[c(a,1)]}];p=pool(r,2);assert p['balls'][0]==p['balls'][1] and p['conditional'][1][1]=='0'
r=[{'seed':1,'draws':1,'classes':[dict(c(a,1),source='0')]}];assert not pool(r)['normalized_defined']
dump(root/'summary.json',{'fixture_count':64,'gap_changes':len(changes),'label_changes':len(changes),'serialized_export_pool_bootstrap_classification_prose':True,'shared_ball_distinct_centres':True,'missing_class_zero':True,'zero_source_undefined':True})
