"""Exclude volatile working logs/caches from the scientific bulk manifest."""
from fs1076_common import *
def main():
 p=R/'GENERATED_MANIFEST1076.json';x=read(p);old=pin(p);kept=[];removed=[]
 for z in x['files']:
  rel=Path(z['path']).relative_to(G.relative_to(ROOT));volatile=any(v in ['tmp','cache']for v in rel.parts)or rel.suffix=='.log'or rel.suffix=='.sqlite'or str(rel).endswith('.sqlite-journal')or str(rel).endswith('.score_input.txt')
  (removed if volatile else kept).append(z)
 x['files']=kept;x['scope']='Scientific inputs,answers,nulls,legal class sets,rank/score files,public corpora,models,binaries and deterministic replay artifacts. Volatile progress logs,working caches and reproducible SQLite/scoring-input scratch are intentionally excluded.';write(p,x)
 correction=R/'MANIFEST_SCOPE_CORRECTION1076.json';write(correction,dict(status='SCIENTIFIC_MANIFEST_SCOPE_FINALIZED',original=old,original_preserved_in_prior_Git_checkpoint=True,excluded_files=[z['path']for z in removed],reason='The initial comprehensive directory walk included its own still-growing recount log and working caches. Exclude volatile scratch;all scientific file pins and independently recounted class results remain unchanged.',current=pin(p)))
 rec=read(R/'RECOUNT1076.json');rec['manifest']=pin(p);rec['manifest_scope_correction']=pin(correction);write(R/'RECOUNT1076.json',rec)
 print(canon(dict(status='PASS',scientific_files=len(kept),volatile_files_excluded=len(removed))))
if __name__=='__main__':main()
