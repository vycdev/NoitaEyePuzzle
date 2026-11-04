"""Reserve fresh public books before seed-generated first-symbol plants."""
from fs1020_common import *
import urllib.request,re,unicodedata
ABC={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
def get(url):
    with urllib.request.urlopen(url,timeout=30)as f:return f.read()
def main():
    if (R/'SOURCES1020.json').exists():raise SystemExit('Frozen source selection exists; use the offline reproduction script, never replace its catalogue draw.')
    checkpoint('stage2_sources_before')
    freshness=read(R/'FRESHNESS1020.json');mentioned=set();hashes=set()
    for r in freshness['reservation_fields']:
        vals=r['value']if isinstance(r['value'],list)else[r['value']]
        for v in vals:
            try:mentioned.add(int(v))
            except(TypeError,ValueError):pass
    books=[];rng=random.Random(1020003000)
    for A,lang in [(27,'English'),(30,'Finnish')]:
        url='https://www.gutenberg.org/ebooks/search/?query=l.'+lang.lower()+'&sort_order=release_date'
        html=''
        for page in [1,26,51]:
            blob=get(url+('&start_index='+str(page) if page>1 else '')).decode('utf-8');(G/f'catalogue_A{A}_{page}.html').write_text(blob);html+=blob
        ids=list(dict.fromkeys(map(int,re.findall(r'href="/ebooks/(\d+)"',html))))
        rng.shuffle(ids);selected=[]
        for bid in ids:
            if bid in mentioned:continue
            rp=G/f'book_{bid}.raw'
            raw=rp.read_bytes()if rp.exists()else get(f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8');text=raw.decode('utf-8-sig')
            if not re.search(r'Language:\s*'+lang,text):continue
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',text)
            hi=re.search(r'\*\*\* END OF .*?\*\*\*',text)
            body=text[lo.end()if lo else 0:hi.start()if hi else len(text)]
            body=unicodedata.normalize('NFC',body).lower()
            normalized=re.sub(' +',' ',''.join(c if c in ABC[A]else' 'for c in body)).strip()
            if len(normalized)<20000:continue
            (G/f'book_{bid}.raw').write_bytes(raw);(G/f'book_{bid}_A{A}.txt').write_text(normalized)
            row=dict(A=A,id=bid,url=f'https://www.gutenberg.org/ebooks/{bid}',download=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8',raw_sha256=hashlib.sha256(raw).hexdigest(),normalized_sha256=hashlib.sha256(normalized.encode()).hexdigest(),characters=len(normalized),purpose='pilot'if len(selected)<2 else'gate',language=lang)
            selected.append(row);mentioned.add(bid)
            if len(selected)==6:break
        assert len(selected)==6,('public candidate page exhausted',A,selected,ids)
        books.extend(selected)
    write(R/'SOURCES1020.json',dict(seed=1020003000,books=books,fresh_vs_committed_book_id_mentions=True,natural_body_rule='A separately sampled verbatim window supplies each unconditioned suffix after the synthetic synchronized opening/fork witness. No copied-passage requirement. These are header-conditioned plants, not continuous whole books.',header_source='Pure synthetic A4 geometry witnesses from stage1; never Eye arrays.'))
    r=read(R/'RESERVATIONS1020.json');r.update(new_book_ids=[b['id']for b in books],new_text_hashes=[b['normalized_sha256']for b in books],source_sha256=sha(R/'SOURCES1020.json'),source_freeze_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());write(R/'RESERVATIONS1020.json',r)
    checkpoint('stage2_sources_complete',books=len(books))
if __name__=='__main__':main()
