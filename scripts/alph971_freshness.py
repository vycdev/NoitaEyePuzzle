"""Independent public fetch of M66 books; no M66 generated files or scripts."""
from alph971_common import *
import urllib.request
OLD=ROOT/'results/alphabet2_969_20261103'
MASK=(1<<64)-1
def body(raw):
 a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
 return raw[a.end():z.start()]
def roll(text,n):
 vals=text.encode('utf-32le');codes=memoryview(vals).cast('I');h=0;power=pow(257,n-1,1<<64)
 for x in codes[:n]:h=(257*h+x)&MASK
 if len(codes)>=n:yield 0,h
 for i in range(n,len(codes)):
  h=((h-codes[i-n]*power)*257+codes[i])&MASK;yield i-n+1,h
def overlaps(left,right,n=200):
 # Every 200-character common window contains one 100-character anchor at
 # a multiple of 100 in the left text. Scan every right position, then
 # compare actual characters and extend both sides; hashes cannot create hits.
 k=n//2;anchors={}
 for i in range(0,len(left)-k+1,k):
  part=left[i:i+k];h=next(roll(part,k))[1];anchors.setdefault(h,[]).append(i)
 for j,h in roll(right,k):
  for i in anchors.get(h,()):
   if left[i:i+k]!=right[j:j+k]:continue
   a=0
   while a<k and i-a-1>=0 and j-a-1>=0 and left[i-a-1]==right[j-a-1]:a+=1
   b=k
   while a+b<n and i+b<len(left)and j+b<len(right)and left[i+b]==right[j+b]:b+=1
   if a+b>=n:return dict(left_offset=i-a,right_offset=j-a,length_at_least=a+b,window_sha256=hashlib.sha256(left[i-a:i-a+n].encode()).hexdigest())
 return None
def main():
 clock('stage0_checkpoint',pins='PASS',checks=991,Eye_access=False);clock('stage1_before')
 assert read(R/'PINS971.json')['label']=='PASS'
 pub=ROOT/'results/marathon66_20261103/SOURCES.json';m66=read(pub);own=read(OLD/'SOURCES.json');rows=[];texts={}
 for r in m66['books']:
  bid=r['book'];p=G/'books'/f'm66_pg{bid}.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(r['url'],timeout=40).read())
  assert sha(p)==r['raw_sha256'],('PUBLIC_RAW_CHANGED',bid)
  text=body(p.read_text(encoding='utf-8-sig'));norm={a:strip(text,a)for a in ALPH};canontext=strip(text,'A29');texts[bid]=canontext
  rows.append(dict(book=bid,url=r['url'],raw_sha256=sha(p),published_normalized_sha256=r['normalized_sha256'],normalized_sha256={a:hashlib.sha256(t.encode()).hexdigest()for a,t in norm.items()},scan_characters=len(canontext)))
 checks=[]
 for r in own['books']:
  if 'normalized'not in r:continue
  bid=r['book'];p=OLD/'generated/books'/f'pg{bid}.txt';assert sha(p)==r['raw_sha256'];text=body(p.read_text(encoding='utf-8-sig'));left=strip(text,'A29')
  shas=set()
  for a,v in r['normalized'].items():
   h=hashlib.sha256(strip(text,a).encode()).hexdigest();assert h==v['sha256'];shas.add(h)
  for s in rows:
   hit=overlaps(left,texts[s['book']]);checks.append(dict(own_book=bid,M66_book=s['book'],id_overlap=bid==s['book'],normalized_sha_overlap=bool(shas.intersection(set(s['normalized_sha256'].values())|{s['published_normalized_sha256']})),window200_overlap=hit))
  clock('freshness_book_checkpoint',book=bid,comparisons=len(rows))
 failed=[r for r in checks if r['id_overlap']or r['normalized_sha_overlap']or r['window200_overlap']]
 out=dict(label='FRESHNESS_PASS'if not failed else'OVERLAP_FOUND',own_books=own['chosen'],M66_books=[r['book']for r in rows],M66_source_sha256=sha(pub),public_books=rows,comparisons=checks,affected_books=sorted({r['own_book']for r in failed}),scan='All 200-character windows in lowercased letters-only a-z/äöå book bodies; 100-character aligned anchor proof plus exact extension, complete scan over every right offset. Gutenberg framing removed; stricter than individual alphabets.',Eye_access=False)
 write(R/'FRESHNESS971.json',out);clock('stage1_checkpoint',label=out['label'],pairs=len(checks));assert not failed,'Replace affected books and gates before authorization'
if __name__=='__main__':stage('freshness',main)
