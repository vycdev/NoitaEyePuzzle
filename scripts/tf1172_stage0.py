"""Administrative reservations and public source acquisition; no Eye reads."""
from tf1172_common import *
import urllib.request,unicodedata

def main():
 clock('stage0_reservations_before')
 prior_ids=set();prior_hashes=set();inventory=[]
 def collect(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():collect(v,k.lower())
  elif isinstance(x,list):
   if any(t in key for t in ('used_ids','reserved_ids','candidate_ids','book_ids','source_ids','books')):prior_ids.update(v for v in x if isinstance(v,int))
   for v in x:collect(v,key)
  elif isinstance(x,int)and key in ('book','bid','book_id','gutenberg_id'):prior_ids.add(x)
  elif isinstance(x,str):
   prior_ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|A27_)(\d{2,6})',x)));prior_hashes.update(re.findall(r'\b[a-f0-9]{64}\b',x))
 metadata=subprocess.check_output(['git','ls-files','results/*/RESERV*.json','results/*/SOURCES*.json','results/*/FRESH*.json'],text=True).splitlines()
 metadata=[p for p in metadata if len(Path(p).parts)==3 and not any(t in p.lower()for t in ('em1170','emdec_1170','rt1171','tcred_1171','toffcrib_1172'))]
 objects=subprocess.check_output(['git','rev-list','--objects','--all','--',*metadata],text=True).splitlines();seen=set()
 for line in objects:
  if ' 'not in line:continue
  blob,path=line.split(' ',1)
  if path not in metadata or blob in seen:continue
  seen.add(blob);raw=subprocess.check_output(['git','cat-file','blob',blob])
  try:collect(json.loads(raw))
  except(ValueError,TypeError):continue
  inventory.append(dict(path=path,git_blob=blob,sha256=hashlib.sha256(raw).hexdigest()))
 write(G/'reservation_inventory.json',dict(rows=inventory,ids=sorted(prior_ids),hashes=sorted(prior_hashes)))
 books=[];attempts=[]
 for bid in range(70000,75000):
  if bid in prior_ids:continue
  if len(books)==8:break
  assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()<1200
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
  try:
   raw=urllib.request.urlopen(url,timeout=12).read();s=raw.decode('utf-8-sig')
   title=re.search(r'^Title:\s*(.+)$',s,re.M);lang=re.search(r'^Language:\s*(.+)$',s,re.M)
   title=title.group(1).strip()if title else'?';lang=lang.group(1).strip()if lang else'?'
   if lang!='English':attempts.append(dict(book=bid,status='SOURCE_SKIP',title=title,language=lang));continue
   a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I)
   if not(a and z):continue
   body=s[a.end():z.start()];norm=unicodedata.normalize('NFKD',body.lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip()
   if len(norm)<50000:continue
   rh=hashlib.sha256(raw).hexdigest();nh=hashlib.sha256(norm.encode()).hexdigest()
   if rh in prior_hashes or nh in prior_hashes:attempts.append(dict(book=bid,status='HASH_ALREADY_USED'));continue
   rp=G/f'books/PG{bid}.raw.txt';np=G/f'books/PG{bid}.txt';bp=G/f'books/PG{bid}.body.txt';rp.write_bytes(raw);np.write_text(norm);bp.write_text(body)
   books.append(dict(book=bid,title=title,language=lang,url=url,raw=pin(rp),normalized=pin(np),body=pin(bp)));print('BOOK',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,status='FETCH_ERROR',error=str(e)))
 write(G/'source_attempts.json',dict(books=books,attempts=attempts))
 assert len(books)==8
 write(R/'SOURCES1172.json',dict(books=books,attempts=attempts,normalization='Gutenberg body; NFKD ASCII lowercase a-z, other runs to space; strip'))
 write(R/'RESERVATIONS1172.json',dict(books=[b['book']for b in books],book_hashes=[b['normalized']['sha256']for b in books],prior_metadata_blobs=len(inventory),inventory=pin(G/'reservation_inventory.json'),scope='All accessible committed reservation/source/fresh metadata revisions; protected1170/1171 paths excluded by explicit no-read rule. No assurance against protected or uncommitted reservations.',seeds=dict(plants=[1172100000,1172100001],nulls=[1172150000,1172150001],decoy=1172500000,eye_parent_null=list(range(1172300000,1172300004)))))
 clock('stage0_reservations_complete',books=[b['book']for b in books])
if __name__=='__main__':main()
