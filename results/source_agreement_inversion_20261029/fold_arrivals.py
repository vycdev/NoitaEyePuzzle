"""Integrate finished handoffs arriving at publication rebase; keep old receipts."""
from common import *
from ledger import EXCLUDE,research_row,canonical
import re,subprocess
def main():
 clock('Publication rebase before finished-handoff arrival fold')
 name=sys.argv[1] if len(sys.argv)>1 else 'POST_REBASE_FOLD.json'
 assert not(OUT/name).exists();ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();entries=[];blocks=[];excluded=[]
 known={canonical(s) for s in old.splitlines() if s.startswith('|')}
 for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  m=re.fullmatch(r'step(\d+)_IDEAS_ROWS.md',f.name)
  if not m or int(m[1]) in EXCLUDE:excluded.append(f.name);continue
  relative=str(f.relative_to(ROOT));b=f.read_bytes();assert subprocess.check_output(['git','show','HEAD:'+relative],cwd=ROOT)==b
  t=b.decode().replace('](../../results/','](../results/').replace('](../notes/','](')
  t=re.sub(r'\]\(\.\./([^/)]+\.md)\)',r'](\1)',t);t=re.sub(r'^#{1,2} ','### ',t,flags=re.M).strip()
  rs=[s for s in t.splitlines() if research_row(s)];fresh=[s for s in rs if canonical(s) not in known];already='sha256:'+sha(b) in old or t in old
  integrated='' if already else t
  if integrated:blocks.append(f'<!-- step252-fold sha256:{sha(b)} step:{m[1]} -->\n\n{integrated}\n\n<!-- /step252-fold -->')
  entries.append(dict(step=int(m[1]),path=relative,sha256=sha(b),bytes=len(b),new_rows=len(fresh) if not already else 0,integrated_text=integrated,source_commit=subprocess.check_output(['git','log','-1','--format=%H','--',relative],cwd=ROOT,text=True).strip()))
  known.update(canonical(s) for s in rs)
 if entries:
  first,rest=old.split('\n\n',1);section=f'## Step252 publication-rebase handoff arrivals — October 29, 2026\n\n{len(entries)} additional finished handoff files and {sum(e["new_rows"] for e in entries)} rows integrated after rebase; listed running steps remain excluded. [Receipt](../results/source_agreement_inversion_20261029/{name}).\n\n'+'\n\n'.join(blocks)
  ledger.write_text(first+'\n\n'+section+'\n\n'+rest)
  for e in entries:(ROOT/e['path']).unlink()
 save(name,dict(status='PASS',snapshot_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),entries=entries,excluded_steps=sorted(EXCLUDE),excluded_files=excluded,new_rows=sum(e['new_rows'] for e in entries),ledger_before_sha256=sha(old.encode()),ledger_after_sha256=sha(ledger.read_bytes())))
 if entries:
  mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
  for e in entries:
   for path in sorted(set(re.findall(r'notes/[A-Z0-9_]+\.md',e['integrated_text']))):
    if (ROOT/path).is_file() and path not in {x['path'] for x in node['evidence']}:node['evidence'].append(dict(path=path,label=f'Step{e["step"]} publication-rebase handoff folded by252; original qualifications preserved'))
  mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 clock('Publication rebase finished-handoff fold checkpoint')
if __name__=='__main__':main()
