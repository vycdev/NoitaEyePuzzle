"""Read-only origin freshness refresh immediately before book plants exist."""
from pfx1209_common import *
def main():
 clock('prepilot_origin_reservations_refresh');subprocess.run(['git','fetch','origin','main'],check=True);commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();f=read(R/'RESERVATIONS1209.json');selected=[x for l in ('English','Finnish')for x in f[l]if x['role']!='panel'];ids={x['book']for x in selected};sources=read(R/'SOURCES1209.json')['books'];titles={str(x['book']):x.get('title','')for x in sources if x['book']in ids}
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only',commit],text=True).splitlines();paths=[p for p in paths if p.startswith('results/')and p.endswith('.json')and('RESERVATION'in Path(p).name.upper()or p in ['results/basepre_1206_20261108/SOURCES1206.json','results/skelr3_1208_20261108/SOURCES1208.json'])and not p.startswith('results/pfxsplit_1209_')]
 hits=[];meta=[]
 def visit(v,path):
  if isinstance(v,dict):
   for k,x in v.items():visit(x,path+'/'+k)
  elif isinstance(v,list):
   for i,x in enumerate(v):visit(x,path+'/'+str(i))
  elif isinstance(v,(str,int)):
   for book in ids:
    match=v==book or(isinstance(v,str)and isinstance(book,str)and book.startswith('RB:')and('runeberg.org/'+book[3:]+'/')in v)
    if match and not any(w in path.lower()for w in ('excluded','prior_ids','previous','inherited'))and'marathon106_1204_'not in path:hits.append(dict(book=book,path=path))
 for p in paths:
  raw=subprocess.check_output(['git','show',commit+':'+p]);meta.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()));visit(json.loads(raw),p)
 assert not hits,hits
 dump('FRESHNESS_REFRESH1209',dict(utc=utc(),origin_commit=commit,metadata=meta,selected=selected,title_identity_inherited_from1204V2=titles,conflicts=hits,all_before_pilot_plants=True,step1206_1208_checked=True,provider_work_URLs_checked=True,own_inherited1204reservation_transfer_explicit=True));checkpoint('prepilot origin freshness refresh')
if __name__=='__main__':main()
