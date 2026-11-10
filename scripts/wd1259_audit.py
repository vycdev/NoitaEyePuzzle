"""Metadata-only source independence and immutable-byte audits for TCWIDE."""
from wd1259_common import *
import html,urllib.parse,unicodedata

def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(urllib.parse.unquote(str(s)))).lower().encode('ascii','ignore').decode()).strip()
def main():
 clock('metadata_source_recheck',True);rev=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip();paths=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines()if re.search(r'(^|_)(?:RESERVATIONS?|SOURCES?)(?=\d|_|\.|$)',Path(p).name,re.I)and Path(p).suffix in ('.json','.jsonl','.md')and '/tcwide_1259_'not in p];titles=set();nums=set();strings=set();files=[]
 def visit(x,k=''):
  if isinstance(x,dict):
   for kk,v in x.items():
    if kk not in ('audit','metadata','pins','files','attempts'):visit(v,kk)
  elif isinstance(x,list):
   for v in x:visit(v,k)
  elif isinstance(x,str):
   strings.add(norm(x))
   if 'title'in k.lower():titles.add(norm(x))
   nums.update(map(int,re.findall(r'(?:gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)|PG[:_ -]?)(\d+)',x,re.I)))
   if x.isdigit():nums.add(int(x))
  elif type(x)==int:nums.add(x)
 queries=''.join(rev+':'+p+'\n'for p in paths).encode();blob=subprocess.check_output(['git','cat-file','--batch'],input=queries);cursor=0
 for p in paths:
  end=blob.index(b'\n',cursor);header=blob[cursor:end].split();size=int(header[2]);cursor=end+1;b=blob[cursor:cursor+size];cursor+=size+1;files.append(dict(path=p,sha256=sha(b)))
  if p.endswith('.json'):visit(json.loads(b))
  elif p.endswith('.jsonl'):
   for line in b.decode().splitlines():visit(json.loads(line))
  else:visit(b.decode())
 write(G/'metadata_source_index.json',dict(revision=rev,numeric=sorted(nums),titles=sorted(titles),strings=sorted(strings)))
 books=read(R/'SOURCES1259.json')['books'];rows=[]
 for b in books:
  conflicts=[]
  if norm(b['title'])in titles or norm(b['title'])in strings:conflicts.append('TITLE')
  if b['id'].startswith('PG:')and int(b['id'].split(':')[1])in nums:conflicts.append('PG_ID')
  if set(b.get('PG_aliases',[]))&nums:conflicts.append('LINKED_PG_ALIAS')
  for u in b.get('provider_links',[]):
   if norm(u)in strings:conflicts.append('PROVIDER_LINK')
  if b.get('metadata'):
   mh=(ROOT/b['metadata']['path']).read_text();links=[html.unescape(v)for v in re.findall(r'href="([^"]+)"',mh)if any(z in v for z in ('runeberg.org','wikisource.org'))]
   for u in links:
    if norm(u)in strings:conflicts.append('METADATA_PROVIDER_ALIAS')
  rows.append(dict(id=b['id'],role=b['role'],conflicts=conflicts))
 pins=read(R/'PINS1259.json')['pins']
 for p in pins:assert pin(ROOT/p['local']['path'])==p['local'];assert sha(subprocess.check_output(['git','show',p['commit']+':'+p['original']]))==p['sha256']
 out=dict(utc=utc(),revision=rev,metadata_files=files,books=rows,pins_unchanged=True,status='PASS'if all(not x['conflicts']for x in rows)else'CONFLICT',scope='Explicit committed SOURCES/RESERVATIONS metadata only, including all available pushed work through1258; no truth, answer, scratch or Eye ciphertext files opened. Whole normalized work titles, exact IDs and metadata provider links; no author/anthology independence claim.')
 initial=R/'SOURCE_RECHECK1259.json'
 if initial.exists() and not (R/'SOURCE_RECHECK_INITIAL1259.json').exists():(R/'SOURCE_RECHECK_INITIAL1259.json').write_bytes(initial.read_bytes())
 out['correction']='Initial broader inventory flags all three refer only to rejected fetch/prose candidates:1258 SOURCES attempts (both Finnish titles),1243 SOURCES attempts PG75734. Failed attempts are not used/reserved works; retained initial receipt, no source replacement.'
 dump('SOURCE_RECHECK1259',out);assert out['status']=='PASS',rows;print('SOURCE_RECHECK_PASS',len(files),len(rows),flush=True)
if __name__=='__main__':main()
