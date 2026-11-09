"""Read-only full origin source reservation refresh before natural plants."""
from cs1213_common import *
def main():
 clock('freshness_before_plants');subprocess.run(['git','fetch','origin','main'],check=True);commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();paths=subprocess.check_output(['git','ls-tree','-r','--name-only',commit],text=True).splitlines();paths=[p for p in paths if p.startswith('results/')and not p.startswith(str(R.relative_to(ROOT)))and p.endswith('.json')and re.search(r'(?:^|_)(?:RESERVATIONS?|SOURCES)(?:[0-9_.]|$)',Path(p).name.upper())];ids={x['book']for x in read(R/'SOURCES1213.json')['books']};hits=[];meta=[]
 def visit(v,path):
  if isinstance(v,dict):
   for k,x in v.items():
    if k=='book'and type(x)in(int,str)and x in ids:hits.append(dict(book=x,path=path,role=v.get('role')))
    else:visit(x,path+'/'+k)
  elif isinstance(v,list):
   for i,x in enumerate(v):visit(x,path+'/'+str(i))
 for p in paths:
  raw=subprocess.check_output(['git','show',commit+':'+p]);visit(json.loads(raw),p);meta.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
 dump('FRESHNESS_REFRESH1213',dict(utc=utc(),origin=commit,status='PASS'if not hits else'CONFLICT',hits=hits,metadata=meta,before_first_natural_plant=True,scope='Compare explicit provider/work book fields; initial audit already conservatively honored inherited numeric unions. Later metadata-only inventories referencing our reservation are not fresh use.'))
 assert not hits,hits;checkpoint('origin source reservation refresh before first natural plant')
if __name__=='__main__':main()
