"""Source-metadata-only provenance audit across the three requested clones.

No prohibited task directory, private fixture, scratch, raw answer or job copy
is traversed. Catalogues and book sources are public; all writes are step1012.
"""
from m74g_1014_common import *
import urllib.request
CLONES=[Path('/Users/vycdev/code/NoitaEyePuzzle'),ROOT,Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')]
BAD=['tq1011_','tolerant_gate98_1011_','fw1009_','finnish_wordstart_1009_','jl964','longjob','long_job_copy']
def forbidden(s):return any(b in str(s).lower()for b in BAD)
def inventory():
 entries=[];ids=set();hashes=set();skipped=[]
 for clone in CLONES:
  names=subprocess.check_output(['git','ls-files','notes','results','data/reference_texts'],cwd=clone,text=True).splitlines()
  for name in names:
   if forbidden(name):
    if re.search(r'freeze|gate|source|book|reserv|manifest',name,re.I):skipped.append(str(clone/name))
    continue
   if '/generated/'in name or not re.search(r'(book|source|corpus|reserv|freeze|manifest|gate|baseline|freshness|proposals|input.*seal)',Path(name).name,re.I):continue
   p=clone/name
   if p.suffix not in ['.json','.md','.jsonl']or not p.is_file():continue
   text=p.read_text(errors='replace');found=set()
   for pat in [r'(?i)\bpg\s*[_-]?(\d{1,6})\b',r'(?i)gutenberg[^\s"<>]*?/(?:epub/|ebooks/|files/)?(\d{1,6})',r'(?i)"(?:book|book_id|bid|pg_id|gutenberg_id)"\s*:\s*"?(\d{1,6})']:
    found.update(int(x)for x in re.findall(pat,text))
   try:
    data=json.loads(text)
    def walk(x,context=''):
     if isinstance(x,dict):
      for k,v in x.items():
       if re.search('book|reserv|excluded|used_ids|gutenberg|candidate',k,re.I):walk(v,k)
       else:walk(v,'')
     elif isinstance(x,list):
      for v in x:walk(v,context)
     elif context and isinstance(x,int)and 1<=x<=100000:found.add(x)
    walk(data)
   except (ValueError,TypeError):pass
   ids.update(found);hashes.update(re.findall(r'\b[a-f0-9]{64}\b',text));entries.append(dict(path=str(p),sha256=sha(p),book_ids=sorted(found)))
 write(G/'SOURCE_METADATA_AUDIT1012.json',entries)
 write(G/'SOURCE_BASELINE_FULL1012.json',dict(clones=[str(x)for x in CLONES],files=len(entries),book_ids=sorted(ids),hashes=sorted(hashes),manifest_sha256=sha(G/'SOURCE_METADATA_AUDIT1012.json'),prohibited_metadata_not_read=skipped,scope='every tracked metadata manifest selected by source/book/corpus/reservation/freeze/gate/baseline/freshness/proposal names, including permitted notes; ignored data not scanned',cannot_certify_forbidden_reservations=any('1011'in s or'1009'in s for s in skipped)))
 return ids,hashes

def catalog(url):
 text=urllib.request.urlopen(url,timeout=40).read().decode();return list(dict.fromkeys(int(x)for x in re.findall(r'href="/ebooks/(\d+)"',text)))
def fetch(bid):
 p=G/'books'/f'pg{bid}.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=40).read())
 return p

def strip(p,A):
 raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);b=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and b
 s=raw[a.end():b.start()];s=unicodedata.normalize('NFC',s.lower());s=re.sub(r'\s+',' ',s);s=''.join(c for c in s if c in ALPH[A]).strip();assert len(s)>20000
 return s

def main():
 clock('stage2_source_audit_before');ids,hashes=inventory();books=[]
 urls={27:'https://www.gutenberg.org/ebooks/subject/2514?sort_order=release_date',30:'https://www.gutenberg.org/ebooks/subject/26874?sort_order=release_date'}
 for A in [27,30]:
  candidates=list(dict.fromkeys(sum((catalog(urls[A]+f'&start_index={k}')for k in [1,26,51,76,101,126,151,176]),[])));write(G/f'PUBLIC_CANDIDATES_A{A}.json',dict(url=urls[A],ids=candidates))
  for bid in candidates:
   if bid in ids or bid==29622:continue
   p=fetch(bid);raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'(?m)^Language:\s*(.*)',raw)
   if not lang or ('English'if A==27 else'Finnish')not in lang[1]:continue
   s=strip(p,A);variants=[sha(p),hashlib.sha256(s.encode()).hexdigest(),hashlib.sha256(s.replace(' ','').encode()).hexdigest()]
   if any(h in hashes for h in variants):continue
   q=G/'books'/f'A{A}_{bid}.txt';q.write_text(s)
   title=re.search(r'(?m)^Title:\s*(.*)',raw)
   books.append(dict(A=A,book=bid,title=title[1]if title else'',url=f'https://www.gutenberg.org/ebooks/{bid}',raw_sha256=sha(p),normalized_sha256=sha(q),collapsed_sha256=variants[-1],characters=len(s),role='power',path=str(q.relative_to(ROOT))))
   ids.add(bid)
   if len([b for b in books if b['A']==A])==2:break
  assert len([b for b in books if b['A']==A])==2,('FRESH_PUBLIC_SOURCE_SHORTAGE',A)
 write(R/'POWER_BOOKS1012.json',dict(books=books,baseline_sha256=sha(G/'SOURCE_BASELINE_FULL1012.json'),power_source_conditioning='literal natural prose outside the form prefixes and disclosed copy/fork seams',freshness_scope='disjoint from allowed tracked source metadata; forbidden reservation coverage separately qualified; no final owner-gate credit asserted'))
 clock('stage2_power_books_ready',books=[b['book']for b in books])
if __name__=='__main__':main()
