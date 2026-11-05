"""Corrected safe metadata delta before any1070 plant."""
from ec1070_stage0 import *
# 'tolerant' was too broad in1066: ordinary1006/1011/1016 metadata is allowed.
DENY.remove('tolerant');DENY.append('tolerant_windows_1015')
def main():
 clock('stage0_freshness_delta_before_plants')
 inv=audit('1070_delta');owned=str(R.relative_to(ROOT))+'/'
 x=read(G/'freshness_1070_delta_inventory.json');foreign=[];collision=[]
 for row in x['files']:
  if row['path'].startswith(owned):continue
  foreign.append(row)
 # Reconstruct the foreign union from the audited committed blobs only.
 prior_ids=set();prior_hashes=set()
 def scan(x,k=''):
  if isinstance(x,dict):
   for k,v in x.items():scan(v,k.lower())
  elif isinstance(x,list):
   if any(z in k for z in ['book','used_ids','reserved_ids','source_ids','reserved_or_used','reserved_gate','candidate_ids','retired_used']):prior_ids.update(int(v)for v in x if isinstance(v,(str,int))and str(v).isdigit())
   for v in x:scan(v,k)
  elif isinstance(x,int)and k in ['book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id']:prior_ids.add(x)
  elif isinstance(x,str):
   prior_ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)));prior_hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
 seen=set()
 for row in foreign:
  if row['sha256']in seen:continue
  seen.add(row['sha256']);clone=ROOT.with_name('NoitaEyePuzzle'if row['lane']==1 else f'NoitaEyePuzzle-lane{row["lane"]}')
  raw=subprocess.check_output(['git','show',row['head']+':'+row['path']],cwd=clone);assert hashlib.sha256(raw).hexdigest()==row['sha256'];scan(json.loads(raw))
 reserved=read(R/'RESERVATIONS1070.json')['reserved_ids'];collision=sorted(set(reserved)&prior_ids)
 write(R/'FRESHNESS_DELTA1070.json',dict(before_plants=True,correction='Initial broad tolerant namespace filter omitted allowed1006/1011/1016 metadata. Restrict it to protected tolerant_windows_1015; freezes/reservations unchanged. Delta includes own1070 reservation and accessible1067-1069. Protected1045/1050/1015 aliases remain excluded.',audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},foreign_reserved_collision=collision,own_ids_excluded_from_foreign_union=True,all_reservations_disjoint=not collision))
 write(G/'foreign_union1070.json',dict(ids=sorted(prior_ids),hashes=sorted(prior_hashes)))
 assert not collision,collision
 clock('stage0_freshness_delta_complete');checkpoint('push corrected1006-1070 reservation delta before any plant')
if __name__=='__main__':main()
