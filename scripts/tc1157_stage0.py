"""Reserve public puzzle sources against all safe committed reservation versions."""
from tc1157_common import *
import urllib.request, unicodedata

def main():
    clock('stage0_before'); memory('stage0')
    head='9328f760b'
    head=subprocess.check_output(['git','rev-parse',head],text=True).strip()
    data=subprocess.check_output(['git','log','--raw','--no-abbrev','--format=%H',head,'--',':(glob)results/*/RESERVATION*.json'],text=True)
    blobs={}; commit=None
    for line in data.splitlines():
        if re.fullmatch('[0-9a-f]{40}',line):commit=line;continue
        if not line.startswith(':'):continue
        fields=line.split('\t');path=fields[-1]
        if len(Path(path).parts)!=3 or not re.fullmatch(r'RESERVATIONS?\w*\.json',Path(path).name,re.I):continue
        if any(x in path.lower() for x in ('/generated/','/truth/','/raw/','/answers/','long_job','joint_long')):continue
        sha=fields[0].split()[3]
        if sha!='0'*40:blobs.setdefault(sha,[]).append(dict(commit=commit,path=path))
    write(G/'reservation_inventory.json',dict(origin_main=head,blobs=blobs))
    proc=subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    payload,_=proc.communicate(('\n'.join(blobs)+'\n').encode(),timeout=90)
    assert proc.returncode==0
    ids=set();hashes=set();offset=0
    def walk(x,k=''):
        if isinstance(x,dict):
            for kk,v in x.items():walk(v,kk.lower())
        elif isinstance(x,list):
            if re.search(r'book|(?:^|_)(?:reserved|used|selected|source|gutenberg|pg)(?:_ids?)?$',k):ids.update(v for v in x if type(v)is int and 10<v<100000)
            for v in x:walk(v,k)
        elif type(x)is int and k in ('book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'):ids.add(x)
        elif isinstance(x,str):
            ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|\bPG|\bpg|A27_|A30_)(\d{3,6})',x)))
            hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x))
    for expected in blobs:
        end=payload.index(b'\n',offset);hdr=payload[offset:end].decode().split();assert hdr[:2]==[expected,'blob']
        size=int(hdr[2]);raw=payload[end+1:end+size+1];offset=end+size+2
        walk(json.loads(raw))
    assert offset==len(payload)
    write(G/'freshness.json',dict(ids=sorted(ids),hashes=sorted(hashes),blobs=blobs))
    candidates=[bid for bid in range(72000,73000) if bid not in ids][:80]
    initial=dict(status='RESERVED_BEFORE_ACQUISITION',origin_main=head,start=START.isoformat(),step=1157,lane=1,reserved_ids=candidates,roles='eight books in accepted candidate order: train2,pilot2,gate4',metadata_blobs=len(blobs),metadata_inventory=pin(G/'reservation_inventory.json'),freshness_scope='All safe committed reservation versions reachable at the start origin pin. Uncommitted/in-flight reservations remain unavailable.')
    write(R/'RESERVATIONS1157.json',initial)
    books=[];rejected=[]
    for bid in candidates:
        if len(books)==8:break
        url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
        try:
            raw=urllib.request.urlopen(url,timeout=12).read();text=raw.decode('utf-8-sig')
            assert re.search(r'(?m)^Language:\s*English',text),'NON_ENGLISH'
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',text);hi=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert lo and hi
            body=unicodedata.normalize('NFC',text[lo.end():hi.start()].lower())
            norm=''.join(c for c in body if c in ABC);collapsed=' '.join(re.sub('[^a-z ]+',' ',body).split());assert len(norm)>30000
            hs=[hashlib.sha256(x).hexdigest() for x in (raw,norm.encode(),collapsed.encode())];assert not set(hs)&hashes,'HISTORICAL_HASH_OVERLAP'
            (G/f'books/pg{bid}.txt').write_bytes(raw);(G/f'books/A27_{bid}.txt').write_text(norm)
            books.append(dict(book=bid,title=re.search(r'(?m)^Title:\s*(.*)',text)[1],url=url,raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],characters=len(norm)))
        except Exception as exc:rejected.append(dict(book=bid,reason=str(exc)))
    assert len(books)==8,('PUBLIC_BOOK_POOL_INCOMPLETE',len(books))
    write(R/'RESERVATIONS1157.json',dict(initial,status='RESERVED_BEFORE_PLANTS',books=books,reserved_ids=[b['book'] for b in books],used_ids=[],roles=dict(train=[b['book'] for b in books[:2]],pilot=[b['book'] for b in books[2:4]],gate=[b['book'] for b in books[4:]]),rejected=rejected,freshness=dict(metadata_blobs=len(blobs),book_ids=len(ids),hashes=len(hashes),selected_overlaps=0)))
    ledger=(ROOT/'notes/IDEAS.md').read_text();folded=[]
    # 1151's close is on the start pin; 1156 has only an in-progress stage2.
    for name in ('step1151_IDEAS_ROWS.md','step1153_IDEAS_ROWS.md','step1155_IDEAS_ROWS.md'):
        p=ROOT/'notes/pending'/name
        if p.exists():
            content=p.read_text().replace('(../../results/','(../results/').replace('(../','(')
            # Result links are rooted one level above notes, unlike pending.
            content=content.replace('(results/','(../results/')
            ledger+='\n\n<!-- FOLDED_'+name+' -->\n'+content;p.unlink();folded.append(name)
    summary='''<!-- BEGIN_DAILY_STEP1157 -->
## Daily summary — November 7, 2026, step 1157

We are testing a card puzzle search that stores each clock state separately.
The new search will first be checked against complete small examples and a practice message.
Fresh artificial messages will measure how many supplied opening letters are needed if that practice search succeeds.
No readable Eye text has appeared in this run, and the real messages remain unopened until the final freeze.
The next step is to check the search and measure its memory use before releasing any recovery test.
<!-- END_DAILY_STEP1157 -->

'''
    (ROOT/'notes/IDEAS.md').write_text(summary+ledger)
    write(R/'STAGE0_1157.json',dict(status='PASS',folded=folded,left_1156='No close commit/pending handoff at the start origin pin; left untouched.',book_ids=[b['book'] for b in books],history_metadata_blobs=len(blobs),historical_pins=[pin(ROOT/p) for p in ['scripts/tc1154_native.cpp','scripts/tc1154_models.py','scripts/tc1154_source.py','results/tcdec_1154_20261106/RECOUNT1154.json','scripts/m96_1141_countgate.py','results/tcdec_1154_20261106/CONTROLS1154.json']]))
    clock('stage0_checkpoint',books=8,folded=folded)

if __name__=='__main__':main()
