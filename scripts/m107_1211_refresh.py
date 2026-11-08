"""Full origin reservation refresh before natural plants, own roles excluded."""
from m107_1211_common import *
def main():
 subprocess.run(['git','fetch','origin','main'],check=True);commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();paths=subprocess.check_output(['git','ls-tree','-r','--name-only',commit],text=True).splitlines();paths=[p for p in paths if p.startswith('results/')and not p.startswith('results/marathon107_1211_')and Path(p).name.upper().startswith(('RESERVATION','SOURCES'))and p.endswith('.json')];ids={b['book']for b in read(R/'SOURCES1211.json')['books']};hits=[];meta=[]
 def visit(v,path,field=''):
  if isinstance(v,dict):
   for k,x in v.items():visit(x,path+'/'+k,k)
  elif isinstance(v,list):
   for i,x in enumerate(v):visit(x,path+'/'+str(i),field)
  elif type(v)in(int,str)and v in ids:hits.append(dict(book=v,path=path,field=field))
 for p in paths:
  raw=subprocess.check_output(['git','show',commit+':'+p]);visit(json.loads(raw),p);meta.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
 dump('FRESHNESS_REFRESH1211',dict(utc=utc(),origin=commit,metadata=meta,hits=hits,status='PASS'if not hits else'CONFLICT',before_first_natural_plant=True));assert not hits,hits
 checkpoint('origin freshness refresh before natural admission')
if __name__=='__main__':main()
