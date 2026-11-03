"""Read committed book metadata only; reserve fresh public plant books."""
from m70_990_common import *
import html, urllib.request, unicodedata

def metadata(x):
    ids=set();hashes=set()
    def walk(v):
        if isinstance(v,dict):
            for k,z in v.items():
                if str(k).isdigit() and 100<int(k)<100000:ids.add(int(k))
                walk(z)
        elif isinstance(v,list):
            for z in v:walk(z)
        elif type(v)is int and 10<v<100000:ids.add(v)
        elif isinstance(v,str):
            hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',v))
            ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|(?:text|pg|A27_|A30_))(\d{3,6})',v)))
    walk(x);return ids,hashes

def inventory():
    subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
    paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results'],text=True).splitlines()
    inherited=read(ROOT/'results/fn_beam_977_20261103/SOURCE_FREEZE.json')
    selected={r['path']for r in inherited['registries']if r['path'].startswith('results/')and'/generated/'not in r['path']}
    for p in paths:
        task=bool(re.search(r'_(?:95[89]|96\d|97\d|98\d)_20261103/',p))or p.startswith('results/marathon66_20261103/')
        if task and re.search(r'/[^/]*(?:SOURCE|BOOK|FRESHNESS|MODEL_FREEZE|PILOT_FREEZE|RUN_FREEZE|FREEZE982)[^/]*\.json$',p):selected.add(p)
    forbidden=['joint_long_964','jl964']
    selected={p for p in selected if p in paths and not any(z in p for z in forbidden)}
    write(G/'source_allowlist.json',dict(paths=sorted(selected),before_reads=True,excluded=forbidden,transitive='982 and977 inventories retain excluded long-job source metadata without opening its paths.'))
    ids=set();hashes=set();rows=[]
    for p in sorted(selected):
        raw=subprocess.check_output(['git','show','origin/main:'+p]);a,b=metadata(json.loads(raw));ids|=a;hashes|=b
        rows.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
    return ids,hashes,rows

def main(close=False):
    clock('sources close before'if close else 'sources before')
    ids,hashes,rows=inventory()
    if close:
        collisions=[]
        for row in read(R/'SOURCES990.json')['books']:
            if row['book']in ids or row['normalized_sha256']in hashes or row['collapsed_sha256']in hashes:collisions.append(row['book'])
        write(R/'FRESHNESS_CLOSE990.json',dict(source_lists=len(rows),audit=rows,collisions=collisions,credited=not collisions,rule='Any later source collision makes affected owner gates uncredited; no replacement after reveal.'))
        clock('sources close checkpoint',collisions=collisions);return
    raw=urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=30).read()
    (G/'books/catalogue_fi.html').write_bytes(raw)
    fi=[]
    for bid,title in re.findall(r'<a href="/ebooks/(\d+)"[^>]*>(.*?)</a>',raw.decode(),re.S):
        if re.search('kertom|romaani|tarina',html.unescape(re.sub('<.*?>','',title)),re.I):fi.append(int(bid))
    fi=list(dict.fromkeys(fi))
    candidates={27:list(range(62001,62081)),30:fi[::-1]}
    write(R/'SOURCE_FREEZE990.json',dict(candidate_order={str(k):v for k,v in candidates.items()},selection='First six per alphabet: first2 pilot books, last4 owner-gate books. Matching English/Finnish Language header; at least30000 retained characters; disjoint IDs and exact/collapsed normalized hashes against conservative committed inventory, including reservations. No plants before pushed proposal freeze.',source_lists=len(rows),audit=rows,excluded_ids=sorted(ids),excluded_hashes=sorted(hashes),catalogue_sha256=sha(G/'books/catalogue_fi.html')))
    books=[];rejected=[]
    for A in [27,30]:
        chosen=0
        for bid in candidates[A]:
            if bid in ids:continue
            try:
                url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/'books'/f'pg{bid}.txt'
                if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
                text=p.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.*)',text,re.M);start=re.search(r'\*\*\* START OF .*?\*\*\*',text);end=re.search(r'\*\*\* END OF .*?\*\*\*',text)
                assert lang and lang[1].strip()==('English'if A==27 else 'Finnish')and start and end,'Language/header'
                body=unicodedata.normalize('NFC',text[start.end():end.start()].lower());norm=''.join(c for c in body if c in abc(A));assert len(norm)>30000,'Short'
                h=hashlib.sha256(norm.encode()).hexdigest();hc=hashlib.sha256(' '.join(norm.split()).encode()).hexdigest();assert h not in hashes and hc not in hashes,'Hash collision'
                np=G/'books'/f'A{A}_{bid}.txt';np.write_text(norm)
                books.append(dict(A=A,book=bid,url=url,language=lang[1].strip(),title=re.search(r'^Title:\s*(.*)',text,re.M)[1].strip(),raw_sha256=sha(p),normalized_sha256=h,collapsed_sha256=hc,characters=len(norm),path=str(np.relative_to(ROOT))))
                chosen+=1;print('fresh',A,bid,flush=True)
            except Exception as e:rejected.append(dict(A=A,book=bid,reason=str(e)))
            if chosen==6:break
        assert chosen==6,('External public-book retrieval blocker',A,rejected)
    write(R/'SOURCES990.json',dict(books=books,rejected=rejected,fresh=True,source_freeze_sha256=sha(R/'SOURCE_FREEZE990.json'),checked_before_plants=True))
    clock('sources checkpoint',books=[b['book']for b in books])
if __name__=='__main__':main('--close'in sys.argv)
