"""Bounded source-only feasibility hunt; no fitted naming or Eye access."""
from nt1113_sources import *
APPROVED=[1937,2559,9268,9671,9702,15238,17150,20600,21255,21327,22436,22787,23489,24898,25070,25564,25581,25771,25779,26061,26287,26465,26610,27476,27680,27681,27711,27780,28462,28837,28943,39293,42796,44798,45410]
def main():
 clock('opening_hunt_before');write(R/'NATURAL_SOURCE_PREFLIGHT1113.json',dict(status='PROSPECTIVE_PROSE_TITLE_APPROVAL_BEFORE_ADDITIONAL_SOURCE_READS',approved_ids=APPROVED,used_ids=PILOT_BOOKS,search='All word-boundary repeated24prefixes with three next-character choices; exact literal49cipher equality mask. One complete continuous window per body. No naming search results involved.',max_seconds=900))
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/nt1113_opening_scan.cpp'),'-o',str(G/'opening_scan')],check=True)
 members=read(ROOT/'results/multicard_1109_20261106/MEMBERS1109.json');models=[next(m for m in members if m['name']==name)for name in ['CREVASSE_LADDER_01','CREVASSE_LADDER_00','MATRIX_EJECT_01']];rows=[];books=[];start=time.monotonic()
 for b in PILOT_BOOKS+APPROVED:
  if time.monotonic()-start>900:break
  try:
   rec=fetch(b);books.append(rec);s=(G/f'books/A27_{b}.txt').read_text();inp=str(len(models))+'\n'+'\n'.join(' '.join(map(str,u))for m in models for u in m['actions'])+'\n'+s.replace(' ','_')+'\n'
   out=json.loads(subprocess.check_output([str(G/'opening_scan')],input=inp,text=True,timeout=120));row=dict(book=b,**out);rows.append(row);print('NATURAL49',row,flush=True)
  except Exception as ex:rows.append(dict(book=b,error=repr(ex)));print('SOURCE_SKIP',b,repr(ex),flush=True)
  write(G/'opening_hunt_progress.json',dict(rows=rows,books=books))
 write(R/'NATURAL_SOURCE_FEASIBILITY1113.json',dict(rows=rows,books=[{k:v for k,v in q.items()if k!='source_hashes'}for q in books],used_ids=[q['book']for q in books],seconds=time.monotonic()-start,exact_mask_pair_total=sum(len(r.get('matches',[]))for r in rows),qualification='Finite source-menu feasibility, not a proof over natural language. Corpus choices fixed before search; absence of exact mask windows does not authorize replacing the frozen mask in a qualifying pilot.'))
 clock('opening_hunt_complete')
if __name__=='__main__':main()
