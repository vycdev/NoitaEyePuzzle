"""Fresh gate source-only reservations, independent of solver output."""
from sk1205_common import *
import urllib.request

def audit():
 paths=[p for p in subprocess.check_output(['git','ls-files','*RESERVATIONS*.json'],text=True).splitlines()if re.search(r'RESERVATIONS(?:_SUPPLEMENT)?(?:11(?:8\d|9\d)|120[0-4])\.json$',p)];used=set()
 def gather(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if 'book'in k.lower():
     if type(v)==int:used.add(v)
     if isinstance(v,list):used.update(y for y in v if type(y)==int)
    gather(v)
  elif isinstance(x,list):
   for y in x:gather(y)
 for p in paths:gather(read(ROOT/p))
 return paths,used

def reserve():
 clock('gate_sources_reserve_start');paths,used=audit();books=[dict(book=b,language=l,role='gate')for b,l in[(203,'EN'),(135,'EN'),(10868,'FI'),(13596,'FI')]];assert not used&{x['book']for x in books}
 write(R/'RESERVATIONS1205.json',dict(books=books,excluded_books=sorted(used),metadata=[pin(p)for p in paths],scope='Disjoint every explicit book field, including excluded/candidate IDs, in committed1180-1204 reservation metadata; fresh audit before gate freeze. No global unseen-book claim.',gate_plants=list(range(1205400000,1205400004)),gate_nulls=list(range(1205450000,1205450004)),Eye_parents=list(range(1205500000,1205500004)),no_plants_generated=True));checkpoint('reserve gate books disjoint from1180-1204 metadata')

def fetch():
 clock('gate_sources_fetch_start');rows=[];fail=[]
 for x in read(R/'RESERVATIONS1205.json')['books']:
  bid=x['book'];url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/f'books/PG{bid}.gate.raw.txt'
  try:
   if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=45).read())
   raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z;head=raw[:a.start()];lang=re.search(r'^Language:\s*(.+)',head,re.M)[1];assert ('English'if x['language']=='EN'else'Finnish')in lang,(bid,lang)
   bp=G/f'books/PG{bid}.gate.body.txt';bp.write_text(raw[a.end():z.start()]);assert len(bp.read_text())>10000;rows.append(x|dict(raw=pin(p),body=pin(bp),title=re.search(r'^Title:\s*(.+)',head,re.M)[1],url=url))
  except Exception as e:fail.append(dict(book=bid,error=str(e)))
 write(R/'GATE_SOURCES1205.json',dict(status='PASS'if not fail else'PREPLANT_SOURCE_FAILURE',books=rows,failures=fail,no_gate_plants_generated=True));clock('gate_sources_fetch_complete',books=len(rows),failures=fail)
if __name__=='__main__':{'reserve':reserve,'fetch':fetch}[sys.argv[1]]()
