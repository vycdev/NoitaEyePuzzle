"""Recheck sampled dead entries and all surviving pairs using physical origins."""
from sc1034_common import *
from sc1034_independent import roots

def main():
 clock('stage2_independent_start');check(600,6600);f=read(R/'CENSUS_PROTOCOL1034.json');c=read(R/'CENSUS1034.json');assert sha(ROOT/'scripts/sc1034_independent.py')==f['physical_checker']['sha256'];parent=read(G/'EYE_INPUT1034.json')['ciphertext'];checks=[];total=0
 for a in c['arms']:
  A=a['A'];rung=a['rung'];rr=records(a['rows']['path']);rng=random.Random(1034920000+100*A+['F3','F1','F3S'].index(rung));menu=read(G/f'MENU_A{A}_{rung}.json');chosen=[]
  for kind in['Eye','null']:
   dead=[r for r in rr if r['kind']==kind and r['status']=='COMPLETE'and not r['survivor_ids']];chosen +=[(r,None)for r in rng.sample(dead,min(50,len(dead)))]
  chosen +=[(r,set(r['survivor_ids']))for r in rr if r['survivor_ids']]
  for row,only in chosen:
   check(1,6600);j=row['j'];ct=parent if row['kind']=='Eye'else read(G/f'eye_null_{j}.json')['ciphertext'];p=packet(ct,menu[row['entry']],A);start=time.monotonic();live,dead=roots(p,only);assert live==row['survivor_ids'],('FAILED_CONTROL',row['call_name'],live,row['survivor_ids']);total+=len(live)+len(dead)
   out=G/'outputs'/f'independent_{row["kind"]}_{j}.json';write(out,dict(live=live,dead=dead));rec=dict(A=A,rung=rung,j=j,entry=row['entry'],kind=row['kind'],all_keywords=only is None,checked_roots=len(live)+len(dead),survivor_ids=live,exact_root_set_agreement=True,output=pin(out),seconds=time.monotonic()-start);checks.append(rec);append(G/'INDEPENDENT_JOURNAL1034.jsonl',rec)
   if len(checks)%25==0:clock('stage2_independent_progress',entries=len(checks),roots=total)
  clock('stage2_independent_rung_complete',A=A,rung=rung,entries=len(chosen))
 write(R/'INDEPENDENT1034.json',dict(status='PASS',entries=len(checks),roots=total,checks=checks,independent_physics='Separate physical_key encrypter, initial physical origins and forward card destinations; no primary pull table, deck propagation, S/J or language. Parent-only action construction cached by alphabet/keyword. All selected roots checked in full.',all_surviving_pairs_rechecked=True))
 clock('stage2_complete',independent_entries=len(checks),independent_roots=total)
if __name__=='__main__':main()
