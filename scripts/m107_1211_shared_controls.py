"""Supplemental shared-prefix controls for the context-equality implication."""
from m107_1211_common import *
from m107_1211_models import designs,draw,encode
from m107_1211_stage1 import data_text,MODES

def main():
 cfg=designs(2)[0];text=[]
 for f in range(4):
  c=json.loads(json.dumps(cfg));rng=random.Random(1211010000+f)
  if f:c['trans_early']=[[rng.randrange(7)for _ in range(27)]for _ in range(7)]
  for i in range(10):
   seed=1211030000+100*f+i;rng=random.Random(seed);pt=[[rng.randrange(27)for _ in range(n)]for n in L]
   for group in[[0,1,2],[3,4,5,6,7,8]]:
    for b in group[1:]:pt[b][:24]=pt[group[0]][:24]
   key,sig=draw(seed+100000,c);ct=encode(c,key,sig,pt)
   for mode in MODES.values():text.append(str(mode)+'\n'+data_text(dict(config=c,ct=ct,supplied=key,sigma=sig),30))
 ip=G/'inputs/shared_prefix_controls.txt';ip.write_text(str(len(text))+'\n'+''.join(text));res=wave([('shared_prefix_controls',[str(G/'core'),str(ip),str(G/'outputs/shared_prefix_controls.jsonl'),'-1'],90)],'shared_prefix_necessity');out=[json.loads(s)for s in(G/'outputs/shared_prefix_controls.jsonl').read_text().splitlines()];assert len(out)==320 and all(x['status']=='SURVIVES'for x in out);dump('SHARED_PREFIX_CONTROLS1211',dict(utc=utc(),status='PASS',packets=40,filter_calls=320,laws=4,shared_groups=[[0,1,2],[3,4,5,6,7,8]],input=pin(ip),output=pin(G/'outputs/shared_prefix_controls.jsonl')))
if __name__=='__main__':main()
