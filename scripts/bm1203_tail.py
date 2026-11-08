"""Fresh exposed solve-time samples after all eligible pilots; no gate credit."""
from bm1203_pilot import *
def one(name,z):
 clock('tail_before_'+name+'_'+str(z));assert remaining()>1800+1500+30,'Full cap cannot fit before closeout reserve'
 f=read(R/'PILOT_FREEZE1203.json');cfg=next(c for c in f['designs']if c['name']==name);di=f['order'].index(name);lang,book=('EN',140)if z%2==0 else('FI',13768);seed=1203600000+10000*di+z;tag=f'tail_{name}_{z:03d}'
 p=plant(cfg,seed,lang,book,tag);ct=read(ROOT/p['packet']['path'])['ct'];o=call(dict(config=cfg,ct=ct),1800,tag,heartbeat=lambda:print(json.dumps(dict(tail=name,sample=z,language=lang,utc=utc())),flush=True))
 assert o['status']!='UNSAT','FAILED_CONTROL: legal planted puzzle rejected'
 a=read(ROOT/p['answer']['path']);q,s=select(o,cfg,ct);g=grade(q,cfg,a);g.update(name=name,sample=z,seed=seed,book=book,language=lang,seconds=o.get('seconds'),selection=s,cap=1800,gate_credit=False)
 if q['status']=='SAT':write(G/f'outputs/selected_{tag}.json',q)
 p=R/'TAIL1203.json';rows=read(p)['rows']if p.exists()else[];assert not any(r['name']==name and r['sample']==z for r in rows);rows.append(g);dump('TAIL1203',dict(rows=rows,rule='Fresh exposed1800sRcalls, original frozen settings; no gate credit, no retry. CAPPED right-censored, no exclusion; reported solve-time distributions conditional on source/key prior and shared-machine load.'))
 checkpoint('absorbing tail '+name+' sample'+str(z)+' '+o['status']);return g
if __name__=='__main__':one(sys.argv[1],int(sys.argv[2]))
