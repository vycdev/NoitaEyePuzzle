"""Exact948 specialization when actions, labels and relative bank are supplied."""
from jlr962_common import *
from jlr962_forecast import summarize
import subprocess,random

def run(p,fixed,cap):
 tic=time.monotonic();cfg=p['forecast'];deck=fixed.get('D')
 if deck is None:deck=[fixed['D_partial'][str(q)]for q in range(83)]
 flatT=sum([fixed['actions_partial'][str(a)]for a in range(27)],[]);rel=fixed['relative_read'];work=G/'native_calibration';work.mkdir(exist_ok=True)
 eq=[]
 for i,j,f in p['tree']:eq.extend((i,t,j,t)for t in range(f))
 for h in p['passages']:eq.extend((h['i'],h['start']+t,h['j'],h['other_start']+t)for t in range(h['length']))
 def phase(ids,label):
  rows=[];t0=time.monotonic()
  for origin in ids:
   if time.monotonic()-tic>=cap-1:break
   check_start=time.monotonic();bank=[(origin+x)%83 for x in rel]
   X=set(sorted(bank)[:14]);Y=set(sorted(set(range(83))-set(bank))[:13])
   valid=all(q==v or ((q in X and v in X)or(q in Y and v in Y)) for row in fixed['actions_partial'].values()for q,v in enumerate(row))
   if not valid:
    rows.append(dict(origin=origin,status='UNSAT',seconds=time.monotonic()-check_start,proof='supplied action has edge outside legal support pools'));continue
   ip=work/f'{p["id"]}_{label}_{origin}.txt';op=ip.with_suffix('.json');lines=[f'83 27 9 {cfg["cube_cap"]} {p["solver_seed"]} 3 -1',' '.join(map(str,bank)),' '.join(map(str,deck)),' '.join(map(str,flatT))]
   lines +=[str(len(b))+' '+' '.join(map(str,b))for b in p['cipher']];lines +=[f'1 {len(eq)} 0 0 0']+[' '.join(map(str,e))for e in eq];ip.write_text('\n'.join(lines)+'\n');t1=time.monotonic();z=subprocess.run([str(G/'native'),str(ip),str(op)],capture_output=True,text=True,timeout=cfg['cube_cap']+1);assert z.returncode==0,z.stderr;out=read(op)
   rows.append(dict(origin=origin,status=out['status'],seconds=time.monotonic()-t1))
  return rows,time.monotonic()-t0
 sample,st=phase(random.Random(cfg['seed']).sample(range(83),4),'sample');fc=summarize(sample,0);full,ft=phase(range(83),'full');ratio=max(fc['estimate_seconds']/ft,ft/fc['estimate_seconds']);fraction=st/ft
 return dict(status='FORECAST',engine='byte-identical948 native, exact supplied-component specialization',sample=sample,seed=cfg['seed'],forecast=fc,full=full,seconds=time.monotonic()-tic,measured_full_seconds=ft,factor_error=ratio,sampled_cube_fraction=len(sample)/83,sampled_measured_work_fraction=fraction,finished=len(full)==83 and all(x['status']!='UNKNOWN'for x in full),calibrated=len(sample)==4 and len(full)==83 and all(x['status']!='UNKNOWN'for x in full) and ratio<=3 and fraction<=.10)
