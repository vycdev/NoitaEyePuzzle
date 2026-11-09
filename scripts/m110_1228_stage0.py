"""Prospective pins and disjoint public-book reservations; no Eye byte access."""
from m110_1228_common import *
import urllib.request, unicodedata, html
def norm(x):
    return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(x).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def fetch(url,p):
    disk('fetch:'+p.name)
    if not p.exists():
        p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch1228 public books'}),timeout=30).read())
    return p.read_bytes().decode('utf-8-sig')
def main():
    setup();clock('stage0_start');disk('stage0_start')
    # Hash only scientific code and public committed protocols. Eye/parent pins
    # are inherited metadata until the pushed Stage2 screen.
    names=['scripts/efrt959_nulls.py','scripts/m62_null_kernel.cpp','scripts/m62_null_detect.cpp',
           'results/eye_framing_redteam_959_20261103/NULL_FRESH.json',
           'results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','scripts/ud1100_screen.py',
           'scripts/ic1219_stat.py','scripts/ac1217_stage2.py',
           'results/marathon108_1216_20261109/ADMISSION_FREEZE1216.json',
           'results/isocopy_1219_20261109/PINS1219.json',
           'results/coreskel3_1225_20261109/SKELETON1225.json',
           'scripts/m74g_1014_v3.py','scripts/fs1076_readability.py',
           'results/small_key_longjob_20261102/READABILITY_V3.md']
    pins=[pin(ROOT/p) for p in names]
    sk=ROOT/names[10]
    expected=subprocess.check_output(['git','show','02816852c:results/coreskel3_1225_20261109/SKELETON1225.json'])
    assert sk.read_bytes()==expected
    parentmeta=read(ROOT/'results/relabeljoin_1224_20261109/PINS1224.json')
    dump('PINS1228',dict(utc=utc(),origin=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),pins=pins,
        S3_commit='02816852c',S3_git_blob=subprocess.check_output(['git','rev-parse','02816852c:results/coreskel3_1225_20261109/SKELETON1225.json'],text=True).strip(),
        Eye_metadata_only=parentmeta['Eye_metadata_only'],parents_metadata_only=parentmeta['parents_metadata_only'],
        geometry=dict(path='data/derived/messages.json',git_blob=subprocess.check_output(['git','rev-parse','HEAD:data/derived/messages.json'],text=True).strip(),
                      schema_evidence='scripts/tier1_alternating_rows.py: verify_packet uses rows, trigrams[].coordinates, digits and values; canonical reading order is trigrams[].index. Defer all bytes to Stage2.'),
        no_Eye_or_parent_or_geometry_bytes=True,threads=1))
    inherited=Path('/Users/vycdev/code/NoitaEyePuzzle/generated/ic1219/reservation_audit.json')
    audit=read(inherited);nums=set(audit['numeric_union']);strings=set(audit['strings']);titles=set(audit['titles']);metadata=[pin(inherited)]
    # Exact committed source metadata supplied by published reservations. The
    # 1227 boundary permits ONLY its reservation file; do not follow its paths.
    allow=['results/coreskel3_1225_20261109/RESERVATIONS1225.json','results/coreskel3_1225_20261109/SOURCES1225.json',
           'results/relabeljoin_1224_20261109/RESERVATIONS1224.json','results/relabeljoin_1224_20261109/SOURCES1224.json',
           'results/marathon109_1222_20261109/RESERVATIONS1222.json','results/marathon109_1222_20261109/RESERVATIONS_REFRESH1222.json',
           'results/marathon109_1222_20261109/SOURCES_REFRESH1222.json',
           'results/copyspan_1221_20261109/RESERVATIONS1221.json','results/copyspan_1221_20261109/SOURCES1221.json',
           'results/cribjob_1218_20261109/RESERVATIONS1218.json','results/cribjob_1218_20261109/SOURCES1218.json',
           'results/isocopy_1219_20261109/RESERVATIONS1219.json','results/isocopy_1219_20261109/SOURCES1219.json',
           'results/nearcopy_1227_20261109/RESERVATIONS1227.json']
    def visit(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items():visit(b,a)
        elif isinstance(x,list):
            for y in x:visit(y,k)
        elif type(x)==int and 0<x<100000 and any(w in k.lower() for w in ('book','spare','ids','union','reserved','english','finnish')):nums.add(x)
        elif isinstance(x,str):
            strings.add(x)
            if 'title' in k.lower():titles.add(norm(x))
            for m in re.finditer(r'(?:PG|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,5})',x,re.I):nums.add(int(m[1]))
    for p in allow:
        p=ROOT/p
        if p.exists():
            # 1227 is read as the committed reservation, never its generated data.
            x=json.loads(subprocess.check_output(['git','show','HEAD:'+str(p.relative_to(ROOT))]))
            visit(x);metadata.append(pin(p))
    write(G/'reservation_audit.json',dict(numeric_union=sorted(nums),strings=sorted(strings),titles=sorted(titles),metadata=metadata))
    res=dict(utc=utc(),metadata=metadata,audit=pin(G/'reservation_audit.json'),selected=[],no_plants=True,
             scope='Inherited1204-1220 exact public-book audit, permitted1221-1225metadata,1227committedreservations including its published1226book selections. No blocked generated/implementation path opened.',
             seeds={k:[1228000000+i*100000,1228099999+i*100000] for i,k in enumerate(['admission','root','pilot','gate','null','tail','controls'])})
    dump('RESERVATIONS1228',res)
    cat=fetch('https://runeberg.org/katalog.html',G/'books/catalog.html');fi=[]
    for row in re.findall(r'<tr\b.*?</tr>',cat,re.S):
        if 'alt="fi"' not in row or 'alt="Book"' not in row:continue
        m=re.search(r'<a href="/([^".]+?)/">([^<]+)</a>',row)
        if m and 'RB:'+m[1] not in strings and norm(m[2]) not in titles and m[1] not in ('biblia-fi','tekasana'):
            fi.append('RB:'+m[1])
    # The catalogue's old stand-alone works are exhausted. Distinct published
    # annual volumes are separate source works, as in1225/1227; reserve each.
    # All catalogued PG Finnish IDs are already reserved by earlier work.
    # These three unreserved Runeberg publications have distinct public IDs;
    # source-language counts below, rather than catalogue flags alone, qualify.
    fi = [x for x in ['RB:suomala-46','RB:asiamies','RB:biblia-fi'] if x not in strings]
    books=[];attempts=[]
    for lang,candidates in [('EN',[n for n in range(73410,73700) if n not in nums]),('FI',fi)]:
        roles=['panel','panel','pilot','gate','contrast'] if lang=='EN' else ['panel','panel','pilot']
        n=0
        for b in candidates:
            assert clock('source_fetch')<1200,'STAGE0_20MIN_LIMIT'
            e=dict(book=b,language=lang,role=roles[n],url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt' if isinstance(b,int) else 'https://runeberg.org/'+b[3:]+'/')
            res['selected'].append(e);dump('RESERVATIONS1228',res)
            try:
                stem='PG'+str(b) if isinstance(b,int) else b[3:].replace('/','_');raw=G/f'books/{stem}.raw.txt';body=G/f'books/{stem}.body.txt'
                if isinstance(b,int):
                    s=fetch(e['url'],raw);a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z
                    h=s[:a.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()==('English' if lang=='EN' else 'Finnish')
                    title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();text=s[a.end():z.start()]
                else:
                    idx=fetch(e['url'],G/f'books/{stem}.index.html');assert 'lang="fi"' in idx
                    title=html.unescape(re.search('<title>(.*?)</title>',idx,re.S)[1])
                    s=fetch('https://runeberg.org/download.pl?mode=ocrtext&work='+b[3:],raw);assert '<html' not in s[:500].lower();text=html.unescape(re.sub('<[^>]+>',' ',s))
                assert len(text)>20000 and norm(title) not in titles and norm(title) not in [norm(x['title']) for x in books]
                tok=collections.Counter(re.findall('[a-zåäö]+',text.lower()));counts={k:tok[k] for k in ('ja','että','och','det','the','and')}
                assert (counts['ja']>=20 and counts['että']>=2 and counts['ja']>4*(counts['och']+1)) if lang=='FI' else counts['the']>30 and counts['and']>30
                body.write_text(text);books.append(e|dict(title=title,raw=pin(raw),body=pin(body),content_counts=counts));n+=1
                dump('SOURCES1228',dict(books=books,attempts=attempts));print(lang,b,title,counts,flush=True)
                if n==len(roles):break
            except Exception as ex:
                attempts.append(dict(book=b,error=repr(ex)));e['role']='rejected'
                dump('SOURCE_ATTEMPTS1228',dict(attempts=attempts))
        assert n==len(roles),(lang,n)
    res.update(validated_books=[x['book'] for x in books],complete=True,zero_ID_title_overlap=True,
               Finnish_scope='Two fresh source publications for admission, a third for pilot; gate/contrast use fresh offsets in the reserved FI pool. No cross-book gate replication claim. Exhausted prior PG/Runeberg reservation ranges are not reused.')
    dump('RESERVATIONS1228',res);dump('SOURCES1228',dict(utc=utc(),status='CONTENT_VERIFIED',books=books,attempts=attempts))
    dump('STAGE0_1228',dict(utc=utc(),seconds=clock('stage0_complete'),free_bytes=disk('stage0_complete'),Eye_bytes=0))
    checkpoint('stage0 pins geometry provenance and disjoint public books')
if __name__=='__main__':main()
