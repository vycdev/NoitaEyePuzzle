"""Public-source identity reservations; metadata-only across the three clones."""
from m75_1018_common import *
import urllib.request
CLONES=[Path('/Users/vycdev/code/NoitaEyePuzzle'),ROOT,Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')]
def metadata(tag=''):
    used=set();hashes=set();rows=[]
    def walk(z,key='',trail=()):
        if isinstance(z,dict):
            for k,v in z.items():walk(v,k.lower(),trail+(key,))
        elif isinstance(z,list):
            excluded=any(any(t in k for t in ['candidate','rejected','catalog'])for k in trail+(key,))
            if not excluded and any('reserv'in k or k in {'books','book_ids','source_books','used_books','used_ids','reserved_ids','excluded_book_ids'}for k in trail+(key,)):
                used.update(int(v)for v in z if(type(v)is int or isinstance(v,str)and v.isdigit())and 0<int(v)<100000)
            for v in z:walk(v,key,trail)
        elif key in {'book','bid','book_id','gutenberg_id','pg_id','ebook_id'}and(type(z)is int or isinstance(z,str)and z.isdigit()):used.add(int(z))
        elif isinstance(z,str):hashes.update(re.findall(r'\b[a-f0-9]{64}\b',z))
    for clone in CLONES:
        names=subprocess.check_output(['git','ls-files','results','data/reference_texts'],cwd=clone,text=True).splitlines()
        for name in names:
            bn=Path(name).name
            if '/generated/'in name or any(t in name.lower()for t in ['jl964','longjob','long_job']):continue
            if 'marathon75_1018_'in name:continue
            if not re.search(r'pin|source|book|reserv|manifest|freshness|baseline|freeze|proposals|^gate\d',bn,re.I):continue
            if re.search(r'output|witness|recount|result|eye',bn,re.I)or Path(name).suffix not in ['.json','.jsonl','.md']:continue
            if ('1013'in name or'1015'in name)and not re.search(r'reserv|source|freshness|book',bn,re.I):continue
            p=clone/name
            if not p.is_file():continue
            txt=p.read_text(errors='replace');before=set(used)
            try:
                if p.suffix=='.jsonl':
                    for line in txt.splitlines():walk(json.loads(line))
                else:walk(json.loads(txt))
            except ValueError:used.update(map(int,re.findall(r'(?i)\bPG\s*[_-]?(\d{1,6})\b',txt)))
            hashes.update(re.findall(r'\b[a-f0-9]{64}\b',txt));rows.append(dict(path=str(p),sha256=sha(p),new_book_ids=sorted(used-before)))
    stem=(tag+'_'if tag else'')
    write(G/(stem+'SOURCE_METADATA1018.json'),rows)
    write(R/(stem+'SOURCE_AUDIT1018.json'),dict(clones=[str(c)for c in CLONES],files=len(rows),used_ids=sorted(used),hash_count=len(hashes),manifest_sha256=sha(G/(stem+'SOURCE_METADATA1018.json')),concurrent_reservations=[r for r in rows if any(str(n)in r['path']for n in [1013,1015,1017])],metadata_only=True))
    return used,hashes
def main():
    clock('stage2_sources_before');used,hashes=metadata();books=[];catalogs=[]
    for A,url in [(27,'https://www.gutenberg.org/ebooks/subject/2514?sort_order=release_date'),(30,'https://www.gutenberg.org/browse/languages/fi')]:
        check(40,7200);raw=urllib.request.urlopen(url,timeout=40).read();ids=list(dict.fromkeys(map(int,re.findall(r'href="/ebooks/(\d+)"',raw.decode()))));random.Random(1018010000+A).shuffle(ids)
        write(G/f'CATALOG_A{A}.json',dict(url=url,seed=1018010000+A,raw_sha256=hashlib.sha256(raw).hexdigest(),ids=ids));catalogs.append(dict(A=A,url=url,sha256=sha(G/f'CATALOG_A{A}.json')))
        for bid in ids:
            if bid in used or bid in [10,100,29622]:continue
            try:
                p=G/'books'/f'pg{bid}.txt';p.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=30).read());raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'(?m)^Language:\s*(.*)',raw)
                if not lang or('English'if A==27 else'Finnish')not in lang[1]:continue
                a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);b=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and b
                source=unicodedata.normalize('NFC',raw[a.end():b.start()].lower());source=''.join(c for c in re.sub(r'\s+',' ',source)if c in ABC[A]).strip();assert len(source)>20000
            except(OSError,UnicodeError,AssertionError)as exc:
                append(G/'SOURCE_REJECTS1018.jsonl',dict(A=A,book=bid,reason=str(exc)));continue
            hs=[sha(p),hashlib.sha256(source.encode()).hexdigest(),hashlib.sha256(source.replace(' ','').encode()).hexdigest()]
            if any(h in hashes for h in hs):continue
            q=G/'books'/f'A{A}_{bid}.txt';q.write_text(source);title=re.search(r'(?m)^Title:\s*(.*)',raw)
            book=dict(A=A,book=bid,title=title[1]if title else'',url=f'https://www.gutenberg.org/ebooks/{bid}',raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],characters=len(source),path=str(q.relative_to(ROOT)),role='power',status='reserved')
            books.append(book);used.add(bid);hashes.update(hs);print('power book',A,bid,book['title'],flush=True)
            write(R/'POWER_BOOKS1018.json',dict(books=books,metadata_sha256=sha(G/'SOURCE_METADATA1018.json'),catalogs=catalogs,before_plants=True))
            if sum(b['A']==A for b in books)==2:break
        assert sum(b['A']==A for b in books)==2,('NO_FRESH_PUBLIC_POWER_BOOKS',A)
    clock('stage2_sources_done',books=[b['book']for b in books])
if __name__=='__main__':main()
