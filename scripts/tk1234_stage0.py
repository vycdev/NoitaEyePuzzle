"""Exact-token committed source reservations. No puzzle-target input."""
from tk1234_common import *
import html,unicodedata,urllib.request
from urllib.parse import unquote
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(unquote(s)).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def reservations():
    rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    paths=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines() if re.search(r'(^|_)RESERVATIONS?(?=\d|_|\.|$)',Path(p).name,re.I) and Path(p).suffix in ('.json','.jsonl','.md') and not p.startswith(str(R.relative_to(ROOT)))]
    nums=set();strings=set();titles=set();intervals=[];metadata=[]
    def visit(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items():visit(b,a)
        elif isinstance(x,list):
            if len(x)==2 and all(type(v)==int for v in x) and min(x)>100000:intervals.append(x)
            for a in x:visit(a,k)
        elif type(x)==int and 0<x<100000:nums.add(x)
        elif isinstance(x,str):
            strings.update((x,unquote(x)))
            if 'title' in k.lower():titles.add(norm(x))
            for z in re.findall(r'(?:/ebooks/|/epub/|PG)(\d+)',x):nums.add(int(z))
    for p in paths:
        raw=subprocess.check_output(['git','show',rev+':'+p])
        if p.endswith('.json'):visit(json.loads(raw))
        elif p.endswith('.jsonl'):
            for s in raw.decode().splitlines():visit(json.loads(s))
        else:visit(raw.decode())
        metadata.append(dict(path=p,bytes=len(raw),sha256=sha(raw)))
    return dict(revision=rev,metadata=metadata,numeric_union=sorted(nums),strings=sorted(strings),titles=sorted(titles),seed_intervals=intervals)
def main():
    clock('stage0',True);a=reservations();write(G/'reservation_audit.json',a);nums=set(a['numeric_union']);strings=set(a['strings']);titles=set(a['titles']);books=[];attempts=[]
    for b in read(ROOT/'results/tknear_1229_20261109/SOURCE_POOL1229.json')['candidates']:
        if b['book'] in strings or b['url'] in strings or norm(b['title']) in titles:continue
        bp=ROOT/b['body']['path'];rp=ROOT/b['raw']['path']
        if not bp.exists() or not rp.exists():continue
        body=bp.read_text();raw=rp.read_bytes();assert sha(raw)==b['raw']['sha256'] and sha(body.encode())==b['body']['sha256']
        tok=collections.Counter(re.findall('[a-zåäö]+',body.lower()));counts={k:tok[k] for k in ('ja','että','och','att')}
        assert counts['ja']>4*(counts['och']+1) and counts['että']>0 and len(body)>2000
        bp=G/f'books/FI{len(books)}.body.txt';rp=G/f'books/FI{len(books)}.html';bp.write_text(body);rp.write_bytes(raw)
        books.append(b|dict(body=pin(bp),raw=pin(rp),language_counts=counts,role='panel' if len(books)<2 else 'gate'))
        if len(books)==4:break
    assert len(books)==4,('FRESH_FI_POOL',len(books))
    for bid in range(75200,75900):
        if bid in nums:continue
        try:
            clock('public_source_'+str(bid),True);rp=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
            raw=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 Noita public puzzle research'}),timeout=20).read();rp.write_bytes(raw);s=raw.decode('utf-8-sig')
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi
            h=s[:lo.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English'
            title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();assert norm(title) not in titles
            bp=G/f'books/PG{bid}.body.txt';bp.write_text(s[lo.end():hi.start()]);assert bp.stat().st_size>20000
            books.append(dict(book=bid,title=title,url=url,language='EN',body=pin(bp),raw=pin(rp),unreserved=True,role='panel' if len(books)<6 else 'gate'));print(bid,title,flush=True)
            if len(books)==8:break
        except Exception as e:attempts.append(dict(book=bid,error=repr(e)))
    assert len(books)==8
    seeds={k:[1234000000000+i*1000000,1234000000000+(i+1)*1000000-1] for i,k in enumerate(('oracle','pilot','panel','partial','null','gate','tail'))}
    a2=reservations();assert all(b['book'] not in (set(a2['numeric_union']) if type(b['book'])==int else set(a2['strings'])) and norm(b['title']) not in set(a2['titles']) for b in books)
    assert all(b<x or y<a for a,b in seeds.values() for x,y in a2['seed_intervals'])
    write(G/'reservation_recheck.json',a2)
    dump('SOURCES1234',dict(books=books,attempts=attempts))
    dump('RESERVATIONS1234',dict(utc=utc(),books=books,seeds=seeds,audit=pin(G/'reservation_recheck.json'),metadata=a2['metadata'],no_plants=True,scope='Exact-token RESERVATION/RESERVATIONS files in committed Git tree through1233; forbidden running-task content limited to their committed reservation metadata. SOURCE_POOL1229 candidates are not prior reservations.'))
    old=read(ROOT/'results/tknear2_1231_20261109/PINS1231.json');pins=[]
    groups=[('33bfa483d',['scripts/tk1231_decoder.py','scripts/tk1231_components.py','scripts/tk1231_model.py','scripts/tk1231_closure.py']),('dbb58bf22',['scripts/rj1224_joint.cpp','scripts/rj1224_law.py','scripts/rj1224_models.py','scripts/rj1224_reproduce.py']),('02816852c',['results/coreskel3_1225_20261109/SKELETON1225.json'])]
    for commit,paths in groups:
        for p in paths:
            raw=subprocess.check_output(['git','show',commit+':'+p]);pins.append(dict(commit=commit,path=p,bytes=len(raw),sha256=sha(raw),current_equal=(ROOT/p).read_bytes()==raw))
    for p in old['A27_v3']:assert pin(ROOT/p['path'])==p
    dump('PINS1234',dict(utc=utc(),start=START.isoformat(),deadline=DEADLINE.isoformat(),pins=pins,A27_v3=old['A27_v3'],Eye_metadata_only=old['Eye_metadata_only'],parents_metadata_only=old['parents_metadata_only'],Eye_parent_bytes_read=0))
    s=(ROOT/'notes/IDEAS.md').read_text();fold=[]
    for p in subprocess.check_output(['git','ls-tree','-r','--name-only',a2['revision'],'notes/pending'],text=True).splitlines():
        if p.endswith('_IDEAS_ROWS.md'):
            raw=subprocess.check_output(['git','show',a2['revision']+':'+p]);s+='\n\n<!-- FOLDED1234 '+p+' '+sha(raw)+' -->\n'+raw.decode();(ROOT/p).unlink();fold.append(p)
    s+='\n\n| step1230 map / TCKEY1234 | 1 | Continuing transport under S3; closed atlas-host line. | 34 hosts excluded under S3 with4896orientation certificates; SWAP T1 R_S3 UNSAT; seven gated variants closed. Spiral release>=5; Saddle full-host release infinite. Rest the1216atlas-host line; no reopened host fit. [Report](S3CONT_20261109.md). |\n'
    s='<!-- BEGIN_DAILY_STEP1234 -->\n## Daily summary — November 9, 2026, step 1234\n\nWe are building a faster way to solve the card puzzle when some practice text is supplied.\nWe reserved separate new English and Finnish books before making practice messages.\nThe solver will first have to pass small exhaustive checks and full practice puzzles.\nReal-message decoding remains behind the required fresh recovery test.\nNo readable Eye text has appeared in this step.\n<!-- END_DAILY_STEP1234 -->\n\n'+s
    (ROOT/'notes/IDEAS.md').write_text(s);dump('LEDGER_FOLD1234',dict(paths=fold))
    (ROOT/'notes/TCKEY_20261109.md').write_text('# TCKEY — step 1234, lane 1\n\nStart2026-11-09T19:56:02Z; deadline2026-11-09T23:56:02Z. Every UTC second is charged as awake time on the owner-declared nonsleeping Mac. At most two numerical workers. Initial free about40GiB, launch6GiB/stop3GiB. All new temporary/cache/bulk files are under ignored generated/tk1234. No Eye or parent bytes have been opened. Stage0 reserves2EN+2FI panel books and a separate2EN+2FI gate pool; seeds and source commitments precede every plant.\n')
    subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    dump('STAGE0_1234',dict(utc=utc(),elapsed=clock('stage0_done'),free_bytes=shutil.disk_usage(ROOT).free,Eye_parent_bytes_read=0))
    checkpoint('stage0 pins sources seeds and ledger',True)
if __name__=='__main__':main()
