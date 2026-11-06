"""Child boundary: no scientific assertion can discard a solver receipt."""
from fs1124_common import *
def main():
 request=read(sys.argv[1]);out=Path(sys.argv[2]);start=time.monotonic();p=request['params'];cap=request['cap'];action=request['action']
 try:
  if action=='legacy_z3':
   from fs1124_independent import legacy_verify_z3 as verify_z3
   data=read(ROOT/p.pop('packet'));sup=dict(q=data['q'],X=[data['naming'].index(g) for g in range(83)],D=data['D'])
   result=verify_z3(data['model'],p.pop('rung','R0'),data['ciphertext'],supplied=sup,cap=cap,**p)
  elif action=='z3':
   from fs1124_independent import verify_z3
   result=verify_z3(cap=cap,**p)
  elif action=='cp':
   from fs1124_solver import solve
   select=p.pop('select',False)
   result,call=solve(label=request['label'],cap=cap,**p);result['call']=call
   if select:
    from fs1124_select import select_complete
    result=select_complete(result,p['rung'],request['label'],start+cap)
  elif action=='exhaustive':
   from fs1124_independent import exhaustive
   keys=exhaustive(**p);kp=G/f'outputs/{request["label"]}.exhaustive.jsonl'
   with kp.open('w') as f:
    for (q,sigma,D),pt in keys.items():f.write(json.dumps(dict(key=q,naming=sigma,D=D,text=pt))+'\n')
   result=dict(status='COMPLETE',keys=len(keys),all_keys=pin(kp))
  elif action=='hybrid':
   from fs1124_hybrid import hybrid
   result=hybrid(label=request['label'],cap=cap,**p)
  elif action=='literal':
   from fs1124_hybrid import literal_union
   result=literal_union(cap=cap,**p)
  elif action=='sleep_probe':
   time.sleep(cap+30);result=dict(status='ERROR',reason='watchdog did not stop probe')
  else:raise ValueError(action)
 except BaseException as e:
  import traceback
  result=dict(status='ERROR',reason=repr(e),traceback=traceback.format_exc())
 result.setdefault('keys',[]);result.setdefault('reason',None);result['child_total_seconds']=time.monotonic()-start;result.setdefault('seconds',result['child_total_seconds']);write(out,result)
if __name__=='__main__':main()
