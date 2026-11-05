"""Two steps have pins, not reservation/source-named manifests; audit those pins."""
from tp1057_common import *
def main():
 ids=set();hashes=set();rows=[]
 def scan(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():scan(v,k.lower())
  elif isinstance(x,list):
   if any(z in key for z in ['book','reserved','used_ids','source_ids']):ids.update(int(v)for v in x if type(v)is int)
   for v in x:scan(v,key)
  elif type(x)is int and key in ['book','bid','book_id','pg_id','pg','gutenberg_id']:ids.add(x)
  elif isinstance(x,str):
   ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bpg|\bPG|A27_|A30_)(\d{3,6})',x)));hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
 for lane in range(1,16):
  b=ROOT if lane==1 else ROOT.with_name('NoitaEyePuzzle-lane'+str(lane))
  if not(b/'.git').exists():continue
  head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=b,text=True).strip()
  for rel in ['results/finnish_wordstart_1009_20261104/PINS1009.json','results/jobqueue_1056_20261105/PINS1056.json']:
   z=subprocess.run(['git','show',head+':'+rel],cwd=b,capture_output=True)
   if z.returncode:continue
   scan(json.loads(z.stdout));rows.append(dict(lane=lane,head=head,path=rel,sha256=hashlib.sha256(z.stdout).hexdigest(),bytes=len(z.stdout)))
 books=[]
 for role in ['DEVELOPMENT','PILOT']:
  books+=read(R/f'SOURCES_{role}1057.json')['books']
 assert not({b['book']for b in books}&ids)
 assert not({b[k]for b in books for k in ['raw_sha256','normalized_sha256','collapsed_sha256']}&hashes)
 write(R/'FRESHNESS_SUPPLEMENT1057.json',dict(status='PASS',before_first_decoder=True,files=rows,source_ids=sorted(ids),source_hash_count=len(hashes),selected_books_disjoint_by_id_and_three_hashes=True,scope='1009and1056publishPINSmetadata, noreservation/sourcefilename. Explicitcommittedpinsreadwithoutinputs/outputs/jobtree. Protected1045/1050remaininaccessible. This supplements the initial filenameallowlist before decoder use; plants already serialized, none discarded or redrawn.'))
 clock('freshness_supplement_checkpoint',manifests=len(rows))
if __name__=='__main__':main()
