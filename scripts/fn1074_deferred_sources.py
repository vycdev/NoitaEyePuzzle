from fn1074_stage0 import *
from fn1074_sources import fetch

def main():
 clock('deferred_sources_before');old=read(R/'RESERVATIONS1074.json');node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit');src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'");exec(compile(src,'corrected1066_filter1074_deferred','exec'),globals());inv=globals()['audit']('1074_deferred');used=set(inv['ids'])|set(old['reserved_ids']);candidates=[];cats=[]
 for offset in [3401,3426,3451,3476,3501]:
  url=f'https://www.gutenberg.org/ebooks/search/?query=l.english&sort_order=downloads&start_index={offset}';p=G/f'catalogue_{offset}.html';p.write_bytes(urllib.request.urlopen(url,timeout=40).read());candidates.extend(map(int,re.findall(r'/ebooks/(\d+)',p.read_text())));cats.append(dict(url=url,pin=pin(p)))
 ids=sorted(set(candidates)-used);random.Random(1074500000).shuffle(ids);ids=ids[:90];assert len(ids)>=48
 write(R/'DEFERRED_RESERVATIONS1074.json',dict(reserved_ids=ids,used_ids=[],books=[dict(book=b,A=27,language='en',role='deferred_prose')for b in ids],audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},before_deferred_plants=True,catalogues=cats));checkpoint('reserve fresh books for eight deferred recipes')
 rows=[];good=[]
 for book in ids:
  if len(good)>=64:break
  try:r=fetch(book)
  except Exception as e:r=dict(book=book,status='FETCH_FAILED',error=repr(e))
  rows.append(r)
  if r['status']=='PASS':good.append(book)
  write(R/'DEFERRED_SOURCES1074.json',dict(rows=rows,used_ids=[],before_plants=True));print('DEFERRED_SOURCE',book,r['status'],flush=True)
 assert len(good)>=64,len(good)
 models=['BITRANK','BEATTY','RUNFLIP','TWOHOLE','ODDSKIP','GRAYCLOCK','WALSHSTEP','CARRY13'];alloc={m:dict(pilot=good[8*j:8*j+4],gate=good[8*j+4:8*j+8])for j,m in enumerate(models)}
 write(R/'DEFERRED_SOURCES1074.json',dict(rows=rows,allocation=alloc,used_ids=[],before_plants=True));clock('deferred_sources_complete',books=len(good));checkpoint('freeze public prose allocation for deferred recipes')
if __name__=='__main__':main()
