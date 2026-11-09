"""Metadata-only pins and content-checked fresh public source reservations."""
from rj1224_common import *
import html
import unicodedata
import urllib.request
def norm(s):return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def fetch(url,p):
    disk('fetch:'+p.name)
    if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch1224 public corpus'}),timeout=25).read())
    return p.read_bytes().decode('utf-8-sig')
def main():
    clock('stage0_start');disk('stage0_start')
    origin=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    paths=['notes/TCDEC3_20261107.md','notes/TC2DEC_20261107.md','notes/TCPATH_20261107.md','notes/TCRED_20261107.md','notes/K0COUNT_20261106.md','scripts/tc2_1165_models.py','scripts/kc1152_models.py','scripts/tp1168_native.cpp','scripts/rt1171_model.py','scripts/mixing_dial_flatness_20261029.cjs','results/finite_m_refine_20261029/worker.cjs','results/small_key_longjob_20261102/READABILITY_V3.md','scripts/m74g_1014_v3.py','results/marathon109_1222_20261109/ISOTARGET1222.json']
    inherited=read(ROOT/'results/marathon109_1222_20261109/PINS1222.json')['Eye_inherited_pin']
    parents=read(ROOT/'results/marathon109_1222_20261109/PARENTS1222.json')
    dump('PINS1224',dict(utc=utc(),origin=origin,pins=[pin(ROOT/p) for p in paths],Eye_metadata_only=inherited,parents_metadata_only=parents['sealed'],closure_blob=subprocess.check_output(['git','rev-parse',origin+':results/marathon109_1222_20261109/CLOSURE_QA1222.json'],text=True).strip(),definitions='TC2/TC4 fixed cycle, reader3a,T0=id,free naming,emit then right action U_a=S o T_a; no-double U_a(R) excludes r_a. Finite-m8/12/16/20/24 common-frame right actions included in universal law.',no_Eye_bytes=True))
    notes=['notes/IDEAS.md','data/research-map.json','notes/MARATHON16_20261029.md','notes/COMMUTE_20261107.md','notes/AFFNAME_20261107.md','notes/JOINT_PASSAGES_V2_20261102.md','notes/JOINT_LONGRUN_PRICE_20261103.md','notes/JOINT_PASSAGE_20261106.md','notes/B2EYE_JOINTLONG_20261103.md','notes/TC_JOINT_TAIL_DEPTH_20261029.md','notes/TC_JOINT_TAIL_DEPTH_V2_20261029.md']
    terms=['IM16-HC','curvature-square','1164','COMMUTE','1158','1161','AFFCOORD','198','490','relabell','920','962','964','segment','conjuga']
    matches=[]
    for path in notes:
        for i,line in enumerate((ROOT/path).read_text().splitlines(),1):
            hits=[t for t in terms if t.lower() in line.lower()]
            if hits:matches.append(dict(path=path,line=i,terms=hits,excerpt=line[:380]))
    write(G/'novelty_hits.json',matches)
    dump('NOVELTY1224',dict(utc=utc(),searched=terms,documents=[pin(ROOT/p) for p in notes],hits=pin(G/'novelty_hits.json'),finding='Fixed copy relabelling and entering-state transport are old (IM16-HC,198/490,1088). 920/962/964 address delayed-reader I_ARC, not TC2. No exact segment-word/cycle constraint in the inspected TC1159/1165/1168/1171 decoders. New work: explicit noncommuting segment/closure law and TC source-contract audit; do not claim the relabelling identity itself new.',correction='Initial filename-only discovery used broad results globs; no scratch content, private fixture, forbidden implementation, Eye payload or historical answer was opened. Subsequent content reads exact-allowlisted.'))
    nums=set();strings=set();titles=set();meta=[]
    def visit(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items():visit(b,a)
        elif isinstance(x,list):
            for a in x:visit(a,k)
        elif type(x)==int and 0<x<100000 and any(z in k.lower() for z in ('book','spare','ids','union','reserved','english','finnish')):nums.add(x)
        elif isinstance(x,str):
            strings.add(x)
            if 'title' in k.lower():titles.add(norm(x))
            for m in re.finditer(r'(?:PG|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,5})',x,re.I):nums.add(int(m[1]))
    inherited_audit=Path('/Users/vycdev/code/NoitaEyePuzzle/generated/ic1219/reservation_audit.json')
    if inherited_audit.exists():
        a=read(inherited_audit);visit(a);nums.update(a.get('numeric_union',[]));strings.update(a.get('strings',[]));titles.update(a.get('titles',[]));meta.append(pin(inherited_audit))
    inventory=subprocess.check_output(['git','ls-tree','-r','--name-only',origin,'--','results'],text=True).splitlines()
    selected=[p for p in inventory if re.search(r'/(?:RESERVATION[^/]*|SOURCES[^/]*|SOURCE_REPLAY1220)\.json$',p) and any(str(n) in Path(p).name for n in range(1204,1224))]
    # The task explicitly requires the 1223 book reservation audit. Read only
    # that committed metadata object, never its implementation or generated path.
    for path in selected:
        b=subprocess.check_output(['git','show',origin+':'+path]);visit(json.loads(b));meta.append(dict(path=path,git_object_only=True,bytes=len(b),sha256=sha(b)))
    res=dict(utc=utc(),origin=origin,metadata=meta,numeric_union_count=len(nums),selected=[],complete=False,scope='Exact committed public book reservation/source metadata1204-1223 plus inherited audit;1220 reuse metadata only;1223 reservation is the task-required book-only exception. No forbidden code/generated/job paths.',seeds={'law':[1224100000,1224100199],'pilot':[1224200000,1224200003],'gate':[1224300000,1224300007]})
    dump('RESERVATIONS1224',res)
    cat=fetch('https://runeberg.org/katalog.html',G/'books/catalog.html');fi=[]
    for row in re.findall(r'<tr\b.*?</tr>',cat,re.S):
        if 'alt="fi"' not in row or 'alt="Book"' not in row:continue
        m=re.search(r'<a href="/([^".]+?)/">([^<]+)</a>',row)
        if m and 'RB:'+m[1] not in strings and norm(m[2]) not in titles and m[1] not in ('tekasana','fisv1968','fiet1971','biblia-fi','raamattu','kalevala','pieni'):fi.append('RB:'+m[1])
    books=[];attempts=[];roles=['panel','pilot','gate','contrast']
    for lang,candidates in [('EN',[n for n in range(44000,80000) if n not in nums]),('FI',fi)]:
        n=0
        for bid in candidates:
            assert clock('stage0_source')<1200,'STAGE0_20MIN_LIMIT'
            entry=dict(book=bid,language=lang,role=roles[n],url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt' if lang=='EN' else 'https://runeberg.org/'+bid[3:]+'/')
            res['selected'].append(entry);dump('RESERVATIONS1224',res)
            try:
                stem='PG'+str(bid) if lang=='EN' else bid[3:].replace('/','_');raw=G/f'books/{stem}.raw.txt'
                if lang=='EN':
                    s=fetch(entry['url'],raw);a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z
                    header=s[:a.start()];assert re.search(r'^Language:\s*(.+)',header,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',header,re.M)[1].strip();body=s[a.end():z.start()]
                else:
                    idx=fetch(entry['url'],G/f'books/{stem}.index.html');assert 'lang="fi"' in idx;title=html.unescape(re.search('<title>(.*?)</title>',idx,re.S)[1]);s=fetch('https://runeberg.org/download.pl?mode=ocrtext&work='+bid[3:],raw);assert '<html' not in s[:500].lower();body=html.unescape(re.sub('<[^>]+>',' ',s))
                assert len(body)>20000 and norm(title) not in titles and norm(title) not in [norm(b['title']) for b in books]
                normalized=norm(body);hashes=[sha(raw.read_bytes()),sha(body.encode()),sha(normalized.encode()),sha(normalized.replace(' ','').encode())]
                assert not set(hashes)&strings,'PRIOR_CONTENT_HASH'
                counts=collections.Counter(re.findall('[a-zåäö]+',body.lower()));checks={k:counts[k] for k in ('ja','että','och','det','the','and')}
                assert (checks['ja']>=20 and checks['että']>=2 and checks['ja']>4*(checks['och']+1)) if lang=='FI' else checks['the']>30 and checks['and']>30
                dst=G/f'books/{stem}.body.txt';dst.write_text(body)
                books.append(entry|dict(title=title,raw=pin(raw),body=pin(dst),content_hashes=hashes,content_counts=checks));n+=1
                dump('SOURCES1224',dict(books=books,attempts=attempts));print(lang,bid,title,flush=True)
                if n==4:break
            except Exception as ex:
                entry['role']='rejected';attempts.append(dict(book=bid,error=repr(ex)))
                dump('SOURCES1224',dict(books=books,attempts=attempts))
        assert n>=2,(lang,n)
    res.update(complete=True,validated_books=[b['book'] for b in books],zero_id_title_hash_overlap=True)
    dump('RESERVATIONS1224',res);dump('SOURCES1224',dict(utc=utc(),books=books,attempts=attempts,status='CONTENT_VERIFIED',role_fallback='Missing gate/contrast role uses pilot book with fresh frozen seeds; no independent-book replication claim.'))
    dump('STAGE0_1224',dict(utc=utc(),awake_seconds=clock('stage0_complete'),Eye_bytes=0,free_bytes=disk('stage0_complete')))
    checkpoint('stage0 pins novelty and fresh book reservations')
if __name__=='__main__':main()
