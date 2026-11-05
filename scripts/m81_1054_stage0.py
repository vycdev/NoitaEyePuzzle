"""Read permitted committed source metadata, reserve fresh public prose, pin scope."""
import sys;sys.dont_write_bytecode=True
from m81_1054_common import *
import urllib.request, unicodedata
clock('stage0_start')
head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
subprocess.run(['git','fetch','origin','main'],check=True)
excluded=['joint_long','jl964','tt1015','tolerant_windows_1015','longjob','long_job','1045','1047','1050']
spec=[':(glob)results/*/*.json']+[':(exclude,icase)results/*'+s+'*' for s in excluded]
steps={1004,*range(1006,1054)};ids=set();hashes=set();records=[];blobs={};coverage=set();heads=[]
def scan(z,trail=''):
    if isinstance(z,dict):
        for k,v in z.items():
            low=k.lower()
            if low in {'book','bid','book_id','gutenberg_id','pg_id','pg','ebook_id','text_id'} and str(v).isdigit():ids.add(int(v))
            if low=='id' and 'book' in trail.lower() and str(v).isdigit():ids.add(int(v))
            if low=='books' or ('ids' in low and any(s in low for s in ['used','reserv','book','source','gutenberg','forbidden'])):
                if isinstance(v,list):ids.update(int(t) for t in v if str(t).isdigit())
            scan(v,trail+'/'+k)
    elif isinstance(z,list):
        for v in z:scan(v,trail)
    elif isinstance(z,str):
        if re.fullmatch('[a-fA-F0-9]{64}',z):hashes.add(z.lower())
        ids.update(map(int,re.findall(r'(?:gutenberg\.org/(?:ebooks|cache/epub)/|\bPG|\bpg|A27_|A30_)(\d{2,6})',z)))
for lane in range(1,16):
    clone=ROOT.with_name('NoitaEyePuzzle'+('' if lane==1 else '-lane'+str(lane)))
    if not (clone/'.git').exists():continue
    for ref in ['HEAD','origin/main'] if lane==1 else ['HEAD']:
        h=subprocess.check_output(['git','rev-parse',ref],cwd=clone,text=True).strip();heads.append(dict(lane=lane,ref=ref,head=h))
        paths=subprocess.check_output(['git','ls-files','--',*spec],cwd=clone,text=True).splitlines()
        if ref!='HEAD':paths+=subprocess.check_output(['git','diff','--name-only','--diff-filter=AM','HEAD',h,'--',*spec],cwd=clone,text=True).splitlines()
        allow=[p for p in sorted(set(paths)) if len(Path(p).parts)==3 and not any(s in p.lower() for s in excluded)
          and any(re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p) for s in steps)
          and re.search('RESERV|SOURCE|BOOK|FRESH|MODEL|CORPUS|FREEZE|PROTOCOL|USAGE',Path(p).name,re.I)
          and not re.search('EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT',Path(p).name,re.I)]
        for p in allow:
            got=subprocess.run(['git','rev-parse','--verify',h+':'+p],cwd=clone,capture_output=True,text=True)
            if got.returncode:continue
            oid=got.stdout.strip();coverage.update(s for s in steps if re.search(r'(?<!\d)'+str(s)+r'(?!\d)',p))
            if oid not in blobs:
                raw=subprocess.check_output(['git','cat-file','blob',oid],cwd=clone)
                blobs[oid]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
                try:scan(json.loads(raw))
                except (ValueError,UnicodeError):pass
            records.append(dict(lane=lane,ref=ref,path=p,blob=oid,**blobs[oid]))
# Inherited conservative unions cover protected metadata without following aliases.
inherited=[]
for rel in ['results/root_prior_1048_20261105/RESERVATIONS1048.json','results/a4_short_naming_1051_20261105/RESERVATIONS1051.json','results/redteam_p1_anneal_1052_20261105/RESERVATIONS1052.json']:
    p=ROOT/rel
    if p.exists():scan(read(p));inherited.append(pin(p))
write(G/'reservation_inventory.json',dict(heads=heads,records=records,used_or_reserved_ids=sorted(ids),hashes=sorted(hashes)))
available=[n for n in [1095,430,3217,57620,57621,57622,57623,57810,57811,57812,57813,58110,58111,58112,58113] if n not in ids]
books=[]
for bid in available:
    if len(books)==4:break
    url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
    try:
        raw=urllib.request.urlopen(url,timeout=25).read();text=raw.decode('utf-8-sig')
        title=re.search(r'^Title:\s*(.+)',text,re.M)
        start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',text)
        end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',text)
        assert start and end
        body=text[start.end():end.start()].lower();body=unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode()
        norm=re.sub('[^a-z]+',' ',body).strip();assert len(norm)>25000
        hs=[hashlib.sha256(s).hexdigest() for s in [raw,norm.encode(),norm.replace(' ','').encode()]]
        assert not set(hs)&hashes,('SOURCE_HASH_COLLISION',bid)
        (G/f'books/pg{bid}.txt').write_bytes(raw);(G/f'books/A27_{bid}.txt').write_text(norm)
        books.append(dict(book=bid,title=title[1].strip() if title else 'title absent',url=url,raw_sha256=hs[0],normalized_sha256=hs[1],collapsed_sha256=hs[2],normalized_characters=len(norm),status='RESERVED_UNPLANTED'))
    except Exception as e:print('source_attempt',bid,type(e).__name__,str(e)[:150],flush=True)
assert len(books)==4,'Four fresh public source books required'
notes=[];review=[]
for p in sorted((ROOT/'notes').glob('*MARATHON*')):
    m=re.search(r'MARATHON(\d+)',p.name)
    if m and 61<=int(m[1])<=80:
        txt=p.read_text();notes.append(pin(p));ls=txt.splitlines()
        review.append('\nFILE '+str(p.relative_to(ROOT))+'\n'+'\n'.join(l for l in ls if 'persona' in l.lower() or 'duplicate' in l.lower() or l.startswith('|')))
(G/'prior_marathon_review.txt').write_text('\n'.join(review))
files=notes+[pin(ROOT/p) for p in ['AGENTS.md','notes/IDEAS.md','data/research-map.json','README.md','scripts/cl1035_sources.py','scripts/cl1035_hash_audit.py','scripts/m80_1049_stage0.py','scripts/m80_1049_common.py','scripts/m80_1049_proposals.py','scripts/m79_1044_stage0.py','scripts/build_research_map.py','results/cl_short_1035_20261104/SCOPE_AUDIT1035.json']]
write(R/'PINS1054.json',dict(repo_head=head,start_utc=START.isoformat(),files_read=files,prior_marathon_notes=len(notes),review=pin(G/'prior_marathon_review.txt'),workers=1,threads=1,awake_minutes=210,machine_minutes=190,closeout_minutes=20,eye_reads=0,owned=['scripts/m81_1054_*','results/marathon81_1054_20261105','notes/MARATHON81_20261105.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html','notes/pending/*_IDEAS_ROWS.md']))
write(R/'RESERVATIONS1054.json',dict(status='FRESH_BOOKS_RESERVED_BEFORE_PLANTS',books=books,records=len(records),unique_blobs=len(blobs),direct_coverage=sorted(coverage),missing_direct_metadata=sorted(steps-coverage),inherited=inherited,forbidden_union=sorted(ids),hash_union_count=len(hashes),inventory=pin(G/'reservation_inventory.json'),protected='Excluded before path output or content access; covered only by inherited conservative source unions. No protected job tree accessed.',freshness_limits='No metadata exists for some steps; inherited union is conservative. Refresh before owner gate.',plants_generated=0))
write(R/'SCOPE_AUDIT1054.json',dict(initial_filename_discovery='Initial rg --files results command displayed protected names. No protected content opened or hashed. Corrected Git exclusions applied before all subsequent metadata discovery.',protected_content_reads=0,eye_payload_reads=0,private_fixture_access=False,other_clone_writes=0,python='Generic python absent; use owner venv executable'))
clock('stage0_complete',books=[b['book'] for b in books],records=len(records),unique_blobs=len(blobs))
checkpoint('stage0 source reservations and pins before synthetic plants')
