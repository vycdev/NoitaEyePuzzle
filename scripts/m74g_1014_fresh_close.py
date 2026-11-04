"""Fetch-only late committed metadata audit, without other runs' results."""
from m74g_1014_common import *
import ast

def main():
 clock('stage4_late_reservations_before');subprocess.run(['git','fetch','origin','main'],check=True)
 old={r['path']:r for r in read(G/'RESERVATION_METADATA1014.json')};chosen={b['book']for b in read(R/'RESERVATIONS1014.json')['books']}
 tree=ast.parse((ROOT/'scripts/tq1011_source.py').read_text());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='metadata');ns={'re':re};exec(compile(ast.Module(body=[fn],type_ignores=[]),'readonly_metadata1011','exec'),ns)
 baseline=read(R/'PINS1014.json')['source_head'];names=subprocess.check_output(['git','diff','--name-only',baseline,'origin/main','--','results','data/reference_texts'],text=True).splitlines();changed=[];qual=[]
 for name in names:
  p=Path(name);bn=p.name
  if name.startswith(str(R.relative_to(ROOT)))or'/generated/'in name or any(x in name.lower()for x in ['jl964','longjob','long_job']):continue
  if not re.search(r'pin|source|book|reserv|manifest|freshness|baseline|freeze',bn,re.I)or re.search(r'output|witness|recount|result|eye',bn,re.I)or p.suffix not in ['.json','.jsonl','.md']:continue
  raw=subprocess.check_output(['git','show','origin/main:'+name]);txt=raw.decode(errors='replace');ids=set()
  try:
   if p.suffix=='.jsonl':
    for line in txt.splitlines():u,h=ns['metadata'](json.loads(line));ids.update(u)
   else:ids,h=ns['metadata'](json.loads(txt))
  except ValueError:ids.update(int(x)for x in re.findall(r'(?i)\bPG\s*[_-]?(\d{1,6})\b',txt))
  row=dict(path=name,sha256=hashlib.sha256(raw).hexdigest(),book_ids=sorted(ids),collisions=sorted(ids&chosen));changed.append(row)
  if row['collisions']:qual.append(row)
 write(R/'FRESHNESS_CLOSE1014.json',dict(remote_head=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),new_or_changed_metadata=len(changed),metadata=changed,late_qualifications=qual,earlier_crosscheck=sha(R/'FRESHNESS_CROSSCHECK1014.json'),qualification_rule='Later1011/1013 book reservations qualify but do not fail or regrade frozen1014 gates. Every other later reservation is reported; no fresh credit is invented.'))
 clock('stage4_late_reservations_done',qualifications=len(qual))
if __name__=='__main__':main()
