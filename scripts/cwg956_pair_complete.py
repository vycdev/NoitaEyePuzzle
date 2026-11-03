"""Complete GB's witnesses and gate all mechanically eligible frozen models."""
from cwg956_pairs import *
def main():
 clock('pair_completion_before');doc=read(R/'INEQUIVALENCE.json');rows=doc['rows'];targets=OLDIDS+IDS
 for ai,a in enumerate(targets):
  for b in targets[ai+1:]:
   if a in OLDIDS and b in OLDIDS:continue
   if any(set(r['models'])=={a,b}for r in rows):continue
   witnesses=[]
   for src,target in [(b,a),(a,b)]:
    if src not in IDS:continue
    for i in range(4):
     name=f'INEQ_{src}_{i}_TO_{target}';assert not(G/'outputs'/f'{name}.json').exists();inp=dict(model=target,ciphertext=read(G/'inputs'/f'HARD_{src}_{i}.json')['ciphertext']);ss,cc=(bs,bc)if target in['G1','G2']else(xs,xc)if target in OLDIDS else(solve,compare);out=ss(inp);write(G/'inputs'/f'{name}.json',inp);write(G/'outputs'/f'{name}.json',out);audit=cc(inp,out);ans=read(G/'answers'/f'HARD_{src}_{i}.json');assert encode(src,ans['key'],ans['source']['plaintext'])==inp['ciphertext'];witnesses.append(dict(label=name,source=src,target=target,case=i,source_key=ans['key'],ciphertext_sha256=digest(inp['ciphertext']),target_legal=out['legal'],audit=audit))
     if out['legal']==0:break
    if any(w['target_legal']==0 for w in witnesses):break
   ok=any(w['target_legal']==0 for w in witnesses);rows.append(dict(models=[a,b],label='PROVABLY_INEQUIVALENT'if ok else'NOT_PROVED',witnesses=witnesses));write(R/'INEQUIVALENCE.json',dict(rows=rows));clock('pair_completion_checkpoint',models=[a,b],proved=ok)
 ready={r['model']for r in read(R/'COST.json')['rows']if r['label']=='COST_READY'};eligible=[m for m in IDS if m in ready and all(r['label']=='PROVABLY_INEQUIVALENT'for r in rows if m in r['models'])];write(R/'INEQUIVALENCE.json',dict(rows=rows,eligible=eligible,old_models=OLDIDS,scope='All mechanically/cost eligible geometries receive fresh gates as explicitly requested; original pilot outcomes retained. Concrete full-size zero-preimage witnesses.'))
 early=[]
 for m in IDS:
  if m=='BW':early.append(dict(model=m,label='KEEPS_G1_EARLY',proof='For all125 G1 charts, phases0..4 and everym/q, rate1 through t23; therefore first24 languages exactly equal.'));continue
  rr=next(r for r in rows if set(r['models'])=={'G1',m});w=next(w for w in rr['witnesses']if w['target']=='G1'and min(w['audit']['depths'])<24);depth=w['audit']['depths'];assert min(depth)<24,('EARLY_NOT_PROVED',m,depth);early.append(dict(model=m,label='CHANGES_EARLY',witness=w['label'],G1_whole_domain_max_depths=depth,proof='At least one body has no G1 legal24-symbol prefix under ANY G1 key, while the source geometry has a complete legal key.'))
 write(R/'EARLY_CONSTRAINT_WITNESSES.json',dict(rows=early));write(R/'ADMISSION_PILOT_DECISION.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),models=eligible,reason='Task requests gate each new geometry; only MECH_INCOMPATIBLE or TOO_BIG explicitly ends a Stage3 geometry. GB retains PILOT_FAILS1/2 and gets its independently frozen fresh4-plant owner gate without changing any model/solver/scorer/source/budget/success rule.',pilot_regrading=False,gate_quota=8,reservations_released=True,remaining_machine_seconds=9000-used()))
if __name__=='__main__':account('pair_completion',main)
