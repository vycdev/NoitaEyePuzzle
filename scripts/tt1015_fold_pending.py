"""Lane1 ledger handoff fold; source handoffs are data, not new work orders."""
from tt1015_common import *
def main():
 p=R/'LEDGER_FOLD1015.json';receipt=read(p)if p.exists()else dict(rows=[],preserved_verbatim=True);known={(r['path'],r['sha256'])for r in receipt['rows']};blocks=[]
 for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=f.read_bytes();h=hashlib.sha256(raw).hexdigest();rel=str(f.relative_to(ROOT))
  if(rel,h)not in known:
   archive=G/'pending_fold'/(f.stem+'_'+h[:12]+'.md');archive.parent.mkdir(exist_ok=True);archive.write_bytes(raw);receipt['rows'].append(dict(path=rel,sha256=h,bytes=len(raw),archive=str(archive.relative_to(ROOT)),folded_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));text=re.sub(r'\]\(\.\./([^)]*)\)',r'](\1)',raw.decode().strip());blocks.append('## Folded lane handoff — '+f.stem.replace('_IDEAS_ROWS','')+'\n\n'+text+'\n')
  f.unlink()
 if blocks:
  ledger=ROOT/'notes/IDEAS.md'
  with ledger.open('a')as out:out.write('\n\n'+'\n\n'.join(blocks))
 receipt.update(preserved_verbatim=False,archived_bytes_preserved_verbatim=True,ledger_link_paths_rebased=True)
 write(p,receipt);print('new pending handoffs folded',len(blocks),flush=True)
if __name__=='__main__':main()
