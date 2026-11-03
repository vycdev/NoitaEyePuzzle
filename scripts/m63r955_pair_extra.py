"""Complete pairwise witnesses for the pilot-failed digraph model too."""
from m63r955_common import *
from m63r955_gxsearch import solve,compare
from m63r955_search import solve as oldsolve,compare as oldcompare
from m63r955_run import account

def main():
 clock('stage3c_supplement_before');pr=read(R/'GX_PROPOSALS.json');models=[r['id']for r in pr['rows']];base=read(R/'GX_PAIRWISE_INEQUIVALENCE.json')['rows'];covered={tuple(sorted(r['models']))for r in base};targets=['G1','G2']+models;missing=[(a,b)for i,a in enumerate(targets)for b in targets[i+1:]if not(a in['G1','G2']and b in['G1','G2'])and tuple(sorted([a,b]))not in covered]
 write(R/'GX_PAIR_SUPPLEMENT_FREEZE.json',dict(missing_pairs=missing,script_sha256=sha(ROOT/'scripts/m63r955_pair_extra.py'),before_supplement_search=True,reason='Complete the requested pairwise checks for a pilot-failed model as well as every gate survivor. Models, sources, budget and admission are unchanged.'))
 for a,b in missing:
  witnesses=[]
  for src,target in[(b,a),(a,b)]:
   if src not in models:continue
   for i in range(4):
    inp=dict(model=target,ciphertext=read(G/'inputs'/f'HARD_{src}_{i}.json')['ciphertext']);ss,cc=(oldsolve,oldcompare)if target in['G1','G2']else(solve,compare);name=f'EXTRA_INEQ_{src}_{i}_TO_{target}';write(G/'inputs'/f'{name}.json',inp);out=ss(inp);write(G/'outputs'/f'{name}.json',out);audit=cc(inp,out);witnesses.append(dict(source=src,target=target,case=i,source_key=read(G/'answers'/f'HARD_{src}_{i}.json')['key'],ciphertext_sha256=digest(inp['ciphertext']),target_legal=out['legal'],audit=audit))
    if out['legal']==0:break
   if any(w['target_legal']==0 for w in witnesses):break
  base.append(dict(models=[a,b],label='PROVABLY_INEQUIVALENT'if any(w['target_legal']==0 for w in witnesses)else'NOT_PROVED',witnesses=witnesses))
  write(R/'GX_PAIRWISE_ALL.json',dict(rows=base,all_five_variants_including_pilot_failure=True));clock('stage3c_supplement_pair_checkpoint',models=[a,b])
 assert len(base)==20 and all(r['label']=='PROVABLY_INEQUIVALENT'for r in base)
 clock('stage3c_supplement_checkpoint')
if __name__=='__main__':account('gx_pair_supplement',main)
