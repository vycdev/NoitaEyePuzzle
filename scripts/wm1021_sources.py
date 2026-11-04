"""Reserve fresh public-book identities before any puzzle plant."""
from wm1021_common import *
import urllib.request,unicodedata

def main():
    clock('stage1_sources_before')
    f=read(R/'FRESHNESS1021.json');ids=set(f['excluded_ids']);hashes=set(f['excluded_hashes'])
    rng=random.Random(1021010000);candidates={}
    for A,lang in [(27,'en'),(30,'fi')]:
        url='https://www.gutenberg.org/browse/languages/'+lang
        raw=urllib.request.urlopen(url,timeout=30).read();(G/f'books/catalog_{lang}.html').write_bytes(raw)
        choices=sorted(set(map(int,re.findall(rb'/(?:ebooks|etext)/(\d+)',raw)))-ids)
        if A==27:
            # The English catalogue is an index of letter pages, not books.
            # Recent public IDs have an explicit language/header check below.
            choices=sorted(set(range(77000,79500))-ids)
        rng.shuffle(choices);candidates[A]=choices
    write(R/'RESERVATIONS1021.json',dict(seed=1021010000,candidate_order=candidates,
          before_any_plant=True,source_policy='First2 valid unseen public books per alphabet; additional gate books require a separate preplant freeze.',
          freshness_sha256=sha(R/'FRESHNESS1021.json'),gate_books_drawn=False))
    selected=[];rejected=[]
    for A in [27,30]:
        for bid in candidates[A]:
            guard(35,deadline=3600)
            try:
                url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
                p=G/f'books/pg{bid}.txt'
                if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
                raw=p.read_text(encoding='utf-8-sig')
                start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
                lang=re.search(r'^Language:\s*(.*)',raw,re.M)
                assert start and end and lang and lang[1].strip()==('English'if A==27 else'Finnish'),'wrong language/header'
                body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower())
                text=' '.join(re.sub('[^'+ABC[A][:-1]+']+',' ',body).split())
                literal=''.join(c for c in body if c in ABC[A])
                assert len(text)>50000,'source too short'
                hs={sha(p),hashlib.sha256(text.encode()).hexdigest(),hashlib.sha256(literal.encode()).hexdigest()}
                assert not hs&hashes,'source hash collision'
                out=G/f'books/A{A}_{bid}.txt';out.write_text(text)
                row=dict(A=A,book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),
                    raw_sha256=sha(p),normalized_sha256=sha(out),literal_sha256=hashlib.sha256(literal.encode()).hexdigest(),
                    characters=len(text),path=str(out.relative_to(ROOT)),role='natural-pair-rate and power')
                selected.append(row);ids.add(bid);hashes|=hs;print('reserved',A,bid,flush=True)
            except Exception as e:rejected.append(dict(A=A,book=bid,reason=str(e)))
            if sum(x['A']==A for x in selected)==2:break
        assert sum(x['A']==A for x in selected)==2,'PUBLIC_SOURCE_LIMIT'
    write(R/'SOURCES1021.json',dict(books=selected,rejected=rejected,before_plants=True,
          normalization='NFC lower; nonalphabet runs become one SPACE; collapse whitespace',
          disjoint_by_identity_and_available_hashes=True,metadata_scope=f['scope']))
    clock('stage1_sources_checkpoint',books=[b['book']for b in selected])
if __name__=='__main__':main()
