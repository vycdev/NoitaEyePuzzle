"""Pre-plant supplement: discard verse/drama roles and reserve prose only."""
from tp1168_common import *
import urllib.request,unicodedata

def main():
    res=read(R/'RESERVATIONS1168.json');fresh=read(G/'freshness.json');ids=set(fresh['ids']);hashes=set(fresh['hashes']);books=res['books'];new=[];reject=[]
    # Known titles are prose; verse/drama stay preserved but unused.
    chosen=[b for b in books if b['book'] in (30502,30503,30507)]
    for bid in range(30508,30550):
        if len(chosen)>=6:break
        if bid in ids:continue
        url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
        try:
            raw=urllib.request.urlopen(url,timeout=12).read();text=raw.decode('utf-8-sig');assert re.search(r'(?m)^Language:\s*English',text),'NON_ENGLISH'
            title=re.search(r'(?m)^Title:\s*(.*)',text)[1].strip();assert not re.search(r'poem|poetr|verse|drama|traged|comedy|play|song',title,re.I),'VERSE_DRAMA_TITLE'
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',text);hi=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert lo and hi
            body=unicodedata.normalize('NFC',text[lo.end():hi.start()].lower());norm=''.join(c for c in body if c in ABC);collapsed=' '.join(re.sub('[^a-z ]+',' ',body).split());assert len(norm)>40000
            hs=[hashlib.sha256(z).hexdigest() for z in (raw,norm.encode(),collapsed.encode())];assert not set(hs)&hashes,'HISTORICAL_HASH_OVERLAP'
            (G/f'books/pg{bid}.txt').write_bytes(raw);(G/f'books/A27_{bid}.txt').write_text(norm)
            row=dict(book=bid,url=url,title=title,characters=len(norm),raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2]);chosen.append(row);new.append(row)
        except Exception as e:reject.append(dict(book=bid,reason=str(e)))
    assert len(chosen)==6
    write(R/'PROSE_SUPPLEMENT1168.json',dict(before_plants=True,excluded_books=[30501,30504,30505],reason='Verse/drama titles excluded from natural-prose roles before generation.',new=new,rejected=reject,roles=dict(pilot=[b['book'] for b in chosen[:2]],gate=[b['book'] for b in chosen[2:]])))
    res.update(books=books+new,reserved_ids=[b['book'] for b in books+new],roles=dict(pilot=[b['book'] for b in chosen[:2]],gate=[b['book'] for b in chosen[2:]]));write(R/'RESERVATIONS1168.json',res)
if __name__=='__main__':main()
