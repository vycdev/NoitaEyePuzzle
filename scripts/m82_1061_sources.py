"""Preflight reserved public prose; never generate puzzle plants."""
from m82_1061_common import *
import urllib.request, unicodedata
def fetch(bid):
    url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
    path=G/f'books/pg{bid}.txt'
    raw=path.read_bytes() if path.exists() else urllib.request.urlopen(url,timeout=25).read()
    path.write_bytes(raw);text=raw.decode('utf-8-sig')
    title=re.search(r'^Title:\s*(.+)',text,re.M);language=re.search(r'^Language:\s*(.+)',text,re.M)
    start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',text)
    end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',text)
    assert start and end
    body=unicodedata.normalize('NFKD',text[start.end():end.start()].lower()).encode('ascii','ignore').decode()
    norm=re.sub('[^a-z]+',' ',body).strip();assert len(norm)>25000
    np=G/f'books/A27_{bid}.txt';np.write_text(norm)
    return dict(book=bid,title=title[1].strip() if title else None,language=language[1].strip() if language else None,
       url=url,raw_sha256=sha(path),normalized_sha256=sha(np),collapsed_sha256=hashlib.sha256(norm.replace(' ','').encode()).hexdigest(),characters=len(norm))
def main():
    clock('stage2_source_preflight_start');f=read(R/'RESERVATIONS1061.json');old=set(read(G/'reservation_inventory.json')['hashes']);books=[];errors=[]
    for bid in f['candidate_books']:
        try:
            b=fetch(bid);b['hash_fresh']=not bool({b[k] for k in ['raw_sha256','normalized_sha256','collapsed_sha256']}&old)
            books.append(b);print(b['book'],b['language'],b['title'],b['hash_fresh'],flush=True)
        except Exception as e:
            errors.append(dict(book=bid,error=type(e).__name__,message=str(e)[:200]));print('source_failed',bid,str(e)[:150],flush=True)
    write(R/'SOURCE_PREFLIGHT1061.json',dict(books=books,errors=errors,plants_generated=0,requires_manual_prose_selection=True))
    clock('stage2_source_preflight_complete',fetched=len(books))
if __name__=='__main__':main()
