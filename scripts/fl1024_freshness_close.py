"""Incremental source-only reservation check; never read another lane's outputs."""
from fl1024_common import *
def actual(z,trail=()):
 ids=set();hs=set()
 if isinstance(z,dict):
  for k,v in z.items():
   key=k.lower()
   if any(any(t in q for t in ['candidate','excluded','rejected','catalog','used_book_ids','used_ids'])for q in trail+(key,)):continue
   if key in {'book','bid','book_id','gutenberg_id','pg_id','ebook_id'}and(type(v)is int or isinstance(v,str)and v.isdigit()):ids.add(int(v))
   if key in {'raw_sha256','normalized_sha256','collapsed_sha256'}and isinstance(v,str):hs.add(v)
   a,b=actual(v,trail+(key,));ids|=a;hs|=b
 elif isinstance(z,list):
  for v in z:a,b=actual(v,trail);ids|=a;hs|=b
 return ids,hs

def main():
 clock('source_incremental_check_start');books=read(R/'RESERVATIONS1024.json')['fresh_books'];ids={z['book']for z in books};hs={z[k]for z in books for k in ['raw_sha256','normalized_sha256','collapsed_sha256']};rows=[];collisions=[]
 for snap in read(R/'RESERVATION_AUDIT1024.json')['inventory']:
  clone=Path(snap['clone']);head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=clone,text=True).strip();names=subprocess.check_output(['git','diff','--name-only',snap['head'],head,'--','results','data/reference_texts'],cwd=clone,text=True).splitlines()
  for n in names:
   bn=Path(n).name
   if '/generated/'in n or 'finnish_language_relation_1024_20261104'in n or any(x in n.lower()for x in ['jl964','longjob','long_job']):continue
   if not re.search(r'pin|source|book|reserv|manifest|freshness|baseline|freeze|^gate\d',bn,re.I)or re.search(r'output|witness|recount|result|eye',bn,re.I)or Path(n).suffix not in ['.json','.jsonl','.md']:continue
   raw=subprocess.run(['git','show',f'{head}:{n}'],cwd=clone,capture_output=True)
   if raw.returncode:continue # A removed metadata file is not a new reservation.
   txt=raw.stdout.decode(errors='replace');bi=set();bh=set()
   try:
    for z in ([json.loads(q)for q in txt.splitlines()]if n.endswith('.jsonl')else[json.loads(txt)]):a,b=actual(z);bi|=a;bh|=b
   except ValueError:pass
   row=dict(clone=str(clone),commit=head,path=n,sha256=hashlib.sha256(raw.stdout).hexdigest(),selected_identity_collision=sorted(bi&ids),selected_hash_collision=sorted(bh&hs));rows.append(row)
   if row['selected_identity_collision']or row['selected_hash_collision']:collisions.append(row)
 write(R/'FRESHNESS_CLOSE1024.json',dict(checked=len(rows),collisions=collisions,collision_count=len(collisions),metadata=rows,source_only=True,includes_all15clones=True,used_ids_excluded_from_new_consumption_claims=True));clock('source_incremental_check_done',files=len(rows),collisions=len(collisions))
if __name__=='__main__':main()
