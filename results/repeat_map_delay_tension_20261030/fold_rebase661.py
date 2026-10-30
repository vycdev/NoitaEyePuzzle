"""Administrative-only byte fold after concurrent upstream changes. No research use."""
from study661 import *
def main():
 clock('rebase_administrative_fold_before',True);p=ROOT/'notes/IDEAS.md';text=p.read_text();pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));receipt=[]
 if pending:text+='\n\n## Incoming lane amendments folded administratively after step 661 rebase\n\nThese bytes arrived after the research seal. Earlier imported versions remain marked by their old hashes; amended versions below are preserved without interpreting or using their research.\n'
 for q in pending:
  b=q.read_bytes();h=hashlib.sha256(b).hexdigest();marker='<!-- step661 administrative sha256:'+h+' path:'+str(q.relative_to(ROOT))+' -->';already=marker in text
  if not already:text+='\n'+marker+'\n\n'+b.decode()+'\n<!-- /step661 administrative -->\n'
  receipt.append(dict(path=str(q.relative_to(ROOT)),bytes=len(b),sha256=h,already_present=already))
 p.write_text(text)
 for q in pending:q.unlink()
 for r in load(D/'NUMERICAL_SEAL.json')['files']:assert pin(ROOT/r['path'])==r
 for r in load(D/'PRE_FRESH_SEAL.json')['files']:assert pin(ROOT/r['path'])==r
 save('REBASE_LEDGER_FOLD.json',dict(administrative_only=True,research_already_sealed=True,files=receipt,prior_versions_preserved=True,frozen_scientific_pins_unchanged=True))
 manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()];save('GENERATED_MANIFEST.json',dict(files=manifest,bytes=sum(r['bytes'] for r in manifest),all_log_writers_closed=True))
 clock('rebase_administrative_fold_checkpoint',True);print({'pending_amendments_folded':len(receipt)})
if __name__=='__main__':main()
