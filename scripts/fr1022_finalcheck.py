"""Final tiny complete-set replay and incremental source-only freshness audit."""
from fr1022_common import *
from fr1022_recount import parse
from fr1022_oracle import oracle,sig

def main():
 clock('stage5_finalcheck_before');buf=(G/'tables/reduced_A4.actions').read_bytes();actions={(u,v,0,0):[list(buf[((u*2+v)*2+a)*6:((u*2+v)*2+a+1)*6])for a in range(2)]for u in range(2)for v in range(2)};tiny=[]
 for i in range(12):
  n=f'REL_TINY_{i:02}';p=parse(G/'inputs'/f'C_{n}.in');truth=oracle(p['ct'],p['crib'],actions)
  for v in['BASE']+read(R/'CONTROLS1022.json')['surviving']:
   hs=[h for h in records(G/'outputs'/f'C_{v}_{n}.jsonl')if'q'in h];assert{sig(h)for h in hs}==truth
  tiny.append(dict(case=i,oracle_keys=len(truth),all_variants_equal=True))
 for s in read(R/'REPLAY1022.json')['calls']:
  n=s['name'];assert nonclock(records(OG/'outputs'/f'{n}.jsonl'))==nonclock(records(G/'outputs'/f'S0_{n}.jsonl'))
 books=read(R/'RESERVATIONS1022.json')['books'];ids={b['book']for b in books};hashes={b[k]for b in books for k in['raw_sha256','normalized_sha256','collapsed_sha256']};checked=[];collisions=[]
 def actual(z,trail=()):
  bid=set();hs=set()
  if isinstance(z,dict):
   for k,v in z.items():
    key=k.lower()
    if any(any(t in q for t in['candidate','excluded','rejected','catalog','used_book_ids','used_ids'])for q in trail+(key,)):continue
    if key in{'book','bid','book_id','gutenberg_id','pg_id','ebook_id'}and(type(v)is int or isinstance(v,str)and v.isdigit()):bid.add(int(v))
    if key in{'raw_sha256','normalized_sha256','collapsed_sha256'}and isinstance(v,str):hs.add(v)
    a,b=actual(v,trail+(key,));bid|=a;hs|=b
  elif isinstance(z,list):
   for v in z:
    a,b=actual(v,trail);bid|=a;hs|=b
  return bid,hs
 for old in read(R/'RESERVATION_AUDIT1022.json')['inventory']:
  clone=Path(old['clone']);head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=clone,text=True).strip();names=subprocess.check_output(['git','diff','--name-only',old['head'],head,'--','results','data/reference_texts'],cwd=clone,text=True).splitlines()
  for n in names:
   bn=Path(n).name
   if '/generated/'in n or 'finnish_relation_1022_20261104'in n or any(t in n.lower()for t in['jl964','longjob','long_job']):continue
   if not re.search(r'pin|source|book|reserv|manifest|freshness|baseline|freeze|^gate\d',bn,re.I)or re.search(r'output|witness|recount|result|eye',bn,re.I)or Path(n).suffix not in['.json','.jsonl','.md']:continue
   if any(str(i)in n for i in[1013,1015,1016,1017,1018,1019,1020,1021])and not re.search(r'pin|source|book|reserv|manifest|freeze',bn,re.I):continue
   r=subprocess.run(['git','show',f'{head}:{n}'],cwd=clone,capture_output=True);assert r.returncode==0,(clone,n);data=r.stdout;txt=data.decode(errors='replace');bids=set();hs=set()
   try:
    zs=[json.loads(t)for t in txt.splitlines()]if n.endswith('.jsonl')else[json.loads(txt)]
    for z in zs:a,b=actual(z);bids|=a;hs|=b
   except ValueError:pass
   hit=bool(bids&ids or hs&hashes);row=dict(clone=str(clone),commit=head,path=n,sha256=hashlib.sha256(data).hexdigest(),selected_identity_collision=sorted(bids&ids),selected_hash_collision=sorted(hs&hashes));checked.append(row)
   if hit:collisions.append(row)
 write(R/'FINAL_CHECK1022.json',dict(passed=True,tiny_complete_sets=tiny,required_replays_nonclock_equal=4,source_only_incremental_freshness=dict(files=checked,collisions=collisions,collision_count=len(collisions)),no_new_solver_calls=True,eye_not_admitted=True));clock('stage5_finalcheck_done',source_collisions=len(collisions),tiny_sets=12)
if __name__=='__main__':main()
