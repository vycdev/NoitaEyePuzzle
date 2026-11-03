"""Read only published M66 note summaries, never any prohibited968 task path."""
from alph969_common import *
def main():
 head=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();names=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','--','notes'],text=True).splitlines();matches=[p for p in names if Path(p).parent==Path('notes') and re.search(r'(?:marathon66|step968)',Path(p).name,re.I)]
 rows=[]
 for p in matches:
  data=subprocess.check_output(['git','show','origin/main:'+p]);text=data.decode();ids=set()
  for match in re.finditer(r'PG\s*(\d+(?:\s*[,/]\s*\d+)*)',text,re.I):ids.update(map(int,re.findall(r'\d+',match[1])))
  rows.append(dict(path=p,sha256=hashlib.sha256(data).hexdigest(),PG_ids=sorted(ids)));(G/'cache'/Path(p).name).write_bytes(data)
 own=flatten(list(read(R/'SOURCES.json')['chosen'].values()));result=dict(label='PUBLISHED_NOTE_REQUIRES_REVIEW'if rows else'BLOCKED_M66_SOURCE_INVENTORY',origin_commit=head,own_books=own,published_M66_notes=rows,forbidden_paths_accessed=False,reason='No published M66/968 note summary exists in current origin/main, and user forbids access to m66_968_* and marathon66_20261103/. M66 disjoint-book condition cannot be proved from available allowed sources. This prevents Eye authorization even if numerical gates pass.'if not rows else'Review complete M66 source list and compare with own frozen IDs before certifying freshness.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 ledger=subprocess.check_output(['git','show','origin/main:notes/IDEAS.md']);hits=[line for line in ledger.decode().splitlines()if re.search(r'marathon.?66|m66_968|step.?968',line,re.I)];result['allowed_ledger_probe']=dict(path='notes/IDEAS.md',sha256=hashlib.sha256(ledger).hexdigest(),matches=len(hits),matching_lines=hits);write(R/'FRESHNESS_FINAL.json',result);print(canon(result))
if __name__=='__main__':main()
