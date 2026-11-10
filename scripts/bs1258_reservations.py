"""Exact committed reservations and cross-provider narrative source preflight."""
from bs1258_common import *
import html, urllib.request, urllib.parse, unicodedata
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(urllib.parse.unquote(str(s)))).lower().encode('ascii','ignore').decode()).strip()
def audit():
 rev=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();paths=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines()if re.search(r'(^|_)RESERVATIONS?(?=\d|_|\.|$)',Path(p).name,re.I)and '/basesoft_1258_' not in p and Path(p).suffix in ('.json','.jsonl','.md')];nums=set();titles=set();strings=set();files=[]
 def visit(x,k=''):
  if isinstance(x,dict):
   for kk,v in x.items():
    if kk not in ('audit','metadata','pins','files'):visit(v,kk)
  elif isinstance(x,list):
   for v in x:visit(v,k)
  elif type(x)==int:nums.add(x)
  elif isinstance(x,str):
   strings.add(norm(x));strings.add(norm(re.sub(r'^WS:(fi:)?','',x)))
   if 'title'in k.lower():titles.add(norm(x))
   nums.update(map(int,re.findall(r'(?:gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)|PG[:_ -]?)(\d+)',x,re.I)))
   if x.isdigit():nums.add(int(x))
 for p in paths:
  b=subprocess.check_output(['git','show',rev+':'+p]);files.append(dict(path=p,sha256=sha(b)))
  if p.endswith('.json'):visit(json.loads(b))
  elif p.endswith('.jsonl'):
   for line in b.decode().splitlines():visit(json.loads(line))
  else:visit(b.decode())
 return dict(revision=rev,numeric=sorted(nums),titles=sorted(titles),strings=sorted(strings),files=files)
def main():
 clock('reservation_recheck_before_fresh_plants');a=audit();books=read(R/'SOURCES1258.json')['books']
 for b in books:
  assert norm(b['title']) not in a['titles'] and norm(b['title']) not in a['strings']
  if b['id'].startswith('PG:'):assert int(b['id'].split(':')[1]) not in a['numeric']
  assert not set(b.get('PG_aliases',[])) & set(a['numeric'])
  assert all(norm(v) not in a['strings'] for v in b.get('provider_links',[]))
 dump('RESERVATION_RECHECK1258',dict(utc=utc(),revision=a['revision'],files=a['files'],all_pass=True,
  reservation1256=[v for v in a['files'] if '1256' in v['path']],
  reservation1257=[v for v in a['files'] if '1257' in v['path']],
  missing1257='No1257reservation exists in pushed history at this checkpoint; cannot certify independence from an unpublished reservation. Recheck during closeout.',
  scope='Committed reservation metadata only; exact whole-title, IDs and linked PG/Runeberg aliases. No forbidden runtime/result content.'))
 print('RESERVATIONS_PASS',len(a['files']),flush=True)
if __name__=='__main__':main()
