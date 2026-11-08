"""Balanced fresh solve-time samples; sealed outputs, zero gate credit."""
from bp1206_common import *
from bp1206_models import *
from bp1206_engine3 import call
from bp1206_pilot import plant
from bp1206_selector import select
ORDER=['M1_STERN17','M1_BEATTY17','M1_COSTAS19']
def main(name):
 clock('absorbing_tail_'+name);cap=int(os.environ.get('BP1206_TAIL_CAP','600'));assert 300<=cap<=1800;assert remaining()>2*cap+650,'TIME_LIMIT: entire sealed timing pair plus closeout cannot fit';cfg=next(c for c in designs()if c['name']==name);di=ORDER.index(name);pp=[plant(cfg,1206158000+100*di+i,lang,book,f'tail_{name}_{i}')for i,(lang,book)in enumerate([('EN',83),('FI',34722)])]
 dump('TAIL_INPUT_SEAL_'+name,dict(packets=pp,cap=cap,Eye_imports=0,owner_gate_credit=False));oo=[]
 for i,p in enumerate(pp):
  assert remaining()>cap+625,'TIME_LIMIT: full frozen tail cap plus closeout cannot fit';tag=f'tail_{name}_{i}';o=call(dict(config=cfg,ct=read(ROOT/p['packet']['path'])['ct']),cap,tag,heartbeat=lambda:print(tag,utc(),flush=True));oo.append(o)
 dump('TAIL_OUTPUT_SEAL_'+name,dict(seals=[pin(G/f'outputs/tail_{name}_{i}.seal.json')for i in range(2)],both_before_answers=True));grades=[]
 for o,p in zip(oo,pp):
  a=read(ROOT/p['answer']['path']);assert o['status']!='UNSAT','FAILED_CONTROL: planted puzzle rejected';q,s=select(o,cfg,a['ciphertext']);g=grade(q,cfg,a);g.update(language=p['language'],seconds=o.get('seconds'),selection=s);grades.append(g)
 dump('TAIL_'+name,dict(rows=grades,cap_each=cap,owner_gate_credit=False,Eye_imports=0,source='Fresh windows of development books; no independent-book replication claim'))
 print(name,json.dumps(grades),flush=True);checkpoint('absorbing tail balanced timing pair '+name)
if __name__=='__main__':main(sys.argv[1])
