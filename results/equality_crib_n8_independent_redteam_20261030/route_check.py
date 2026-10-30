#!/usr/bin/env python3
import json,shutil,hashlib
from pathlib import Path
import run as r
R=r.R;G=r.G

def check(root,level,expected=None,identity=None):
 p=json.loads((root/'packet.json').read_text()); out=json.loads((root/'output.json').read_text());seal=json.loads((root/'seal.json').read_text())
 assert seal=={'packet':r.digest(root/'packet.json'),'output':r.digest(root/'output.json')}
 classes=out['classes'];assert out['count']==len(classes) and len({tuple(x) for x in classes})==len(classes)
 assert out['status'] in ('EXHAUSTED','TIMEOUT','CAP') and all(r.semantic(p,level,x) for x in classes)
 if expected is not None:assert out['status']=='EXHAUSTED' and {tuple(x) for x in classes}=={tuple(x) for x in expected}
 if identity is not None:assert list(identity) in classes
 return {'status':out['status'],'count':out['count']}
def must_fail(f):
 try:f()
 except (AssertionError,KeyError,ValueError):return
 raise AssertionError('corruption accepted')
def main():
 r.clock('route verification start'); src=G/'control_4_K0_C2';p=json.loads((src/'packet.json').read_text());x=json.loads((src/'output.json').read_text());obs=sorted(set(sum(p['cipher'],[])));k=p['generating_key'];sig=r.o.keyclass(k['deck'],k['actions'],p['generating_words'],obs)
 check(src,'C2',x['classes'],sig)
 for tag in ('duplicate','count','missing_identity','illegal'):
  dest=G/('fault_'+tag);shutil.rmtree(dest,ignore_errors=True);shutil.copytree(src,dest); y=json.loads((dest/'output.json').read_text())
  if tag=='duplicate':y['classes'].append(y['classes'][0]);y['count']+=1
  elif tag=='count':y['count']+=1
  elif tag=='missing_identity':y['classes'].remove(list(sig));y['count']-=1
  else:y['classes'][0][len(obs)]=99
  r.dump(dest/'output.json',y);r.dump(dest/'seal.json',{'packet':r.digest(dest/'packet.json'),'output':r.digest(dest/'output.json')})
  must_fail(lambda:check(dest,'C2',x['classes'] if tag=='count' else None,sig if tag=='missing_identity' else None))
 for source,level in ((src,'C2'),(G/'empty','C1')):
  dest=G/('rebuild_'+source.name);shutil.rmtree(dest,ignore_errors=True);p=json.loads((source/'packet.json').read_text());a=r.route(dest,p,level,120,4096);original=json.loads((source/'output.json').read_text());check(dest,level,original['classes']);assert a['status']==original['status']
 rows=[{'case':str(s.name),'level':l,**check(s,l)} for s,l in ((src,'C2'),(G/'empty','C1'))]
 table='| Case | Level | Status | Count |\n|---|---|---|---:|\n'+''.join('| {case} | {level} | {status} | {count} |\n'.format(**x) for x in rows)
 report='Development route: positive and empty sets rebuilt and compared. Fault checks rejected duplicate projections, missing generating class, changed counts, and a rehashed illegal action.\n\n'+table
 r.dump(R/'ROUTE_CONTROL.json',{'rows':rows,'faults_rejected':['duplicate','count','missing_identity','illegal_rehashed'],'empty_directory_rebuild':True,'table':table,'prose':report})
 r.clock('route verification checkpoint')
if __name__=='__main__':main()
