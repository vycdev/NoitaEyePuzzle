"""Pin safe committed reservation metadata, reserve books, fold ready handoffs."""
from tc1154_common import *
import urllib.request, unicodedata
def main():
    clock('stage0_before')
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],cwd=ROOT,check=True)
    head=subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip()
    paths=subprocess.check_output(['git','ls-tree','-r','--name-only',head,'--','results'],cwd=ROOT,text=True).splitlines()
    # Filename metadata only, followed by exact committed reservation paths.
    chosen=[]
    for p in paths:
        if len(Path(p).parts)!=3 or not re.fullmatch(r'RESERVATIONS?\w*\.json',Path(p).name,re.I): continue
        if any(s in p.lower() for s in ('/generated/','/truth/','/raw/','/answers/','long_job','joint_long')): continue
        steps={int(x) for x in re.findall(r'(?<!\d)(1\d{3})(?!\d)',p)}
        if steps & ({1004}|set(range(1006,1155))): chosen.append(p)
    ids=set(); hashes=set(); rows=[]; covered=set()
    def walk(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items(): walk(b,a.lower())
        elif isinstance(x,list):
            if any(a in k for a in ('book','used_ids','reserved_ids','source_ids','reserved_or_used')):
                ids.update(v for v in x if type(v) is int and 10<v<100000)
            for a in x: walk(a,k)
        elif type(x) is int and k in ('book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'): ids.add(x)
        elif isinstance(x,str):
            ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)))
            hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
    for p in chosen:
        raw=subprocess.check_output(['git','show',head+':'+p],cwd=ROOT)
        walk(json.loads(raw)); covered.update(int(s) for s in re.findall(r'(?<!\d)(1\d{3})(?!\d)',p))
        rows.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    write(G/'freshness.json',dict(rows=rows,ids=sorted(ids),hashes=sorted(hashes)))
    reserved=[bid for bid in range(71600,71900) if bid not in ids][:80]
    write(R/'RESERVATIONS1154.json',dict(status='RESERVED_BEFORE_ACQUISITION',origin_main=head,start=START.isoformat(),reserved_ids=reserved,roles='Final eight English books selected in candidate order; roles train2/pilot2/gate4.',freshness_metadata=rows,unavailable_uncommitted_pins='UNKNOWN'))
    books=[]; rejected=[]
    for bid in range(71600,71900):
        if bid in ids: continue
        if len(books)>=8: break
        clock('book_precheck',book=bid)
        url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
        try:
            raw=urllib.request.urlopen(url,timeout=12).read(); text=raw.decode('utf-8-sig')
            assert re.search(r'(?m)^Language:\s*English',text), 'NON_ENGLISH'
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',text); hi=re.search(r'\*\*\* END OF .*?\*\*\*',text)
            assert lo and hi
            body=unicodedata.normalize('NFC',text[lo.end():hi.start()].lower())
            norm=''.join(c for c in body if c in ABC); collapsed=' '.join(re.sub('[^a-z ]+',' ',body).split())
            assert len(norm)>30000
            hs=[hashlib.sha256(x).hexdigest() for x in (raw,norm.encode(),collapsed.encode())]
            assert not set(hs)&hashes
            (G/f'books/pg{bid}.txt').write_bytes(raw); (G/f'books/A27_{bid}.txt').write_text(norm)
            books.append(dict(book=bid,title=re.search(r'(?m)^Title:\s*(.*)',text)[1],url=url,raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],characters=len(norm)))
            ids.add(bid); hashes.update(hs)
        except Exception as e: rejected.append(dict(book=bid,reason=str(e)))
    assert len(books)==8, ('PUBLIC_BOOK_POOL_INCOMPLETE',len(books))
    write(R/'RESERVATIONS1154.json',dict(status='RESERVED_BEFORE_PLANTS',origin_main=head,resume_start=START.isoformat(),cap_minutes=210,step=1154,lane=1,books=books,reserved_ids=[b['book'] for b in books],used_ids=[],roles=dict(train=[b['book'] for b in books[:2]],pilot=[b['book'] for b in books[2:4]],gate=[b['book'] for b in books[4:]]),source_builder='Committed n1x995_source.packet, unmodified AST definitions with owned IO; no greedy source builder.',freshness=dict(metadata_files=len(rows),coverage=sorted(covered),missing_steps=sorted(({1004}|set(range(1006,1155)))-covered),inventory=pin(G/'freshness.json'),scope='Safe committed reservation metadata at pinned origin/main; missing steps and uncommitted/in-flight reservations are not certified.'),rejected=rejected))
    ledger=(ROOT/'notes/IDEAS.md').read_text()
    for name in ('step1150_IDEAS_ROWS.md',):
        p=ROOT/'notes/pending'/name
        if p.exists():
            content=p.read_text().replace('(../FAMDIV3_', '(FAMDIV3_')
            ledger+='\n\n<!-- FOLDED_'+name+' -->\n'+content
            p.unlink()
    (ROOT/'notes/IDEAS.md').write_text(ledger)
    clock('stage0_checkpoint',books=len(books),reservation_metadata=len(rows))
if __name__=='__main__': main()
