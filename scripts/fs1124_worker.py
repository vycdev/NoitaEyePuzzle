"""Child boundary: no scientific assertion can discard a solver receipt."""
from fs1124_common import *
def main():
 request=read(sys.argv[1]);out=Path(sys.argv[2]);start=time.monotonic();p=request['params'];cap=request['cap'];action=request['action']
 try:
  if action=='legacy_z3':
   from fs1124_independent import verify_z3
   data=read(ROOT/p.pop('packet'));sup=dict(q=data['q'],X=[data['naming'].index(g) for g in range(83)],D=data['D'])
   result=verify_z3(data['model'],p.pop('rung','R0'),data['ciphertext'],supplied=sup,cap=cap,**p)
  else:raise ValueError(action)
 except BaseException as e:
  import traceback
  result=dict(status='ERROR',reason=repr(e),traceback=traceback.format_exc())
 result.setdefault('keys',[]);result.setdefault('reason',None);result['child_total_seconds']=time.monotonic()-start;result.setdefault('seconds',result['child_total_seconds']);write(out,result)
if __name__=='__main__':main()
