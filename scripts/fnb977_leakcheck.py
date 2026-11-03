"""Supplement H-book disjointness using published hash metadata only."""
from fnb977_common import *
def main():
 p=ROOT/'results/finnish_readability_v4_20261102/GENERATED_MANIFEST.json';x=read(p);rows=[]
 def walk(v):
  if isinstance(v,dict):
   path=v.get('path','')
   if any(path.endswith(f'/text{bid}.txt')for bid in [10927,13850,13919,11296]):rows.append(v)
   for z in v.values():walk(z)
  elif isinstance(v,list):
   for z in v:walk(z)
 walk(x);assert len(rows)==4
 models=read(R/'MODELS.json');training_hashes={h for b in models['books']for h in b['comparison_hashes']}
 assert not training_hashes.intersection(r['sha256']for r in rows),'FAILED_CONTROL_H_BOOK_HASH_OVERLAP'
 assert not {10927,13850,13919,11296}.intersection(b['book']for b in models['books'])
 for m in models['models']:assert sha(ROOT/m['path'])==m['sha256']
 write(R/'H_BOOK_LEAK_CHECK.json',dict(label='PASS',metadata_path=str(p.relative_to(ROOT)),metadata_sha256=sha(p),H_books=rows,training_normalized_hashes=sorted(training_hashes),overlap=False,H_contents_read=False,models_unchanged=True,timing='Supplementary normalized-hash comparison during the reused development pilot. H IDs were excluded before training; model bytes remain the original pre-decode freeze. No H book is trained, decoded, scored or opened.'))
if __name__=='__main__':main()
