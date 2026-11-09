"""Pinned puzzle hosts, exact permitted metadata and fresh public books."""
from ck1225_common import *
import html, unicodedata, urllib.request
def norm(s):
    return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def fetch(url,p):
    clock('fetch:'+p.name); disk('fetch',True)
    if not p.exists():p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch/1225 public text'}),timeout=25).read())
    return p.read_bytes().decode('utf-8-sig')
def main():
    clock('stage0'); disk('stage0_launch',True)
    scripts=['ic1219_models.py','ic1219_engine.py','ic1219_solver.cpp','ic1219_replay.cpp','ac1217_models.py','ac1217_solver.cpp','cs1221_engine.py','cs1221_legacy.py','cs1221_tail.py','sk1205_model.py','sk1205_host.cpp','sk1205_m16.cpp','sk1208_run.py','fs1076_readability.py','m74g_1014_v3.py','m108_1216_models.py']
    pins=[cache('scripts/'+p) for p in scripts]
    for p in ['results/isocopy_1219_20261109/ISOCOPY1219.json','results/atlascarry_1217_20261109/HYBRIDS1217.json','results/skelr_1205_20261108/SKELETON1205.json','results/skelr_1205_20261108/READABILITY1205.json','results/skelr3_1208_20261108/DECODER_FREEZE1208.json','results/copyspan_1221_20261109/CORE7511221.json','results/copyspan_1221_20261109/SKELETON1221.json','results/copyspan_1221_20261109/TIE_PROVENANCE1221.json','results/copyspan_1221_20261109/DIRECT_PARENTS1221.json','results/marathon109_1222_20261109/ISOTARGET_RESULT1222.json','results/marathon109_1222_20261109/CLOSURE_QA1222.json']:
        b=gitread(p,'origin/main'); assert (ROOT/p).read_bytes()==b
        pins.append(pin(ROOT/p)|dict(git_revision='origin/main'))
    eye=read(ROOT/'results/marathon109_1222_20261109/PINS1222.json')['Eye_inherited_pin']; assert pin(eye['path'])==eye
    parents=read(ROOT/'results/copyspan_1221_20261109/DIRECT_PARENTS1221.json')['rows']
    for p in parents:assert pin(ROOT/p['packet']['path'])==p['packet']
    dump('PINS1225',dict(utc=utc(),pins=pins,Eye=eye,Eye_hash_only=True,raw_Eye_parses=0,parents=[p['packet'] for p in parents],A27_v3=read(ROOT/'results/skelr_1205_20261108/READABILITY1205.json'),origin=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),AGENTS=pin(ROOT/'AGENTS.md'),python=PY,PATH_python_missing=True))
    inherited=read(ROOT/'generated/cs1221/reservation_audit.json')
    nums=set(inherited['numeric_union']); strings=set(inherited['strings']); titles=set(inherited['titles']); metadata=[]
    def visit(x,field=''):
        if isinstance(x,dict):
            for k,v in x.items():visit(v,k)
        elif isinstance(x,list):
            for v in x:visit(v,field)
        elif type(x)==int and 0<x<100000 and any(w in field.lower() for w in ('book','spare','ids','union','reserved','english','finnish')): nums.add(x)
        elif isinstance(x,str):
            strings.add(x)
            if 'title' in field.lower(): titles.add(norm(x))
            for m in re.finditer(r'(?:PG|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,5})',x,re.I):nums.add(int(m[1]))
    exact=['results/copyspan_1221_20261109/RESERVATIONS1221.json','results/copyspan_1221_20261109/SOURCES1221.json','results/marathon109_1222_20261109/RESERVATIONS1222.json','results/marathon109_1222_20261109/RESERVATIONS_REFRESH1222.json','results/marathon109_1222_20261109/SOURCES1222.json','results/s2chost_1223_20261109/RESERVATIONS1223.json','results/relabeljoin_1224_20261109/RESERVATIONS1224.json']
    for p in exact:
        b=gitread(p,'origin/main');visit(json.loads(b));metadata.append(dict(path=p,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),git_object_only=True))
    write(G/'reservation_audit.json',dict(numeric_union=sorted(nums),strings=sorted(strings),titles=sorted(titles),metadata=metadata,inherited=pin(ROOT/'generated/cs1221/reservation_audit.json')))
    catalog=(ROOT/'generated/ac1217/books/all_catalog.html').read_text(); fi=[]
    for row in re.findall(r'<tr\b.*?</tr>',catalog,re.S):
        if 'alt="fi"' not in row or 'alt="Book"' not in row:continue
        m=re.search(r'<a href="/([^"./]+)/">([^<]+)</a>',row)
        if m and m[1] not in ('tekasana','fisv1968','fiet1971','biblia-fi','raamattu','kalevala','pieni') and 'RB:'+m[1] not in strings and norm(m[2]) not in titles:fi.append('RB:'+m[1])
    # Separately published Finnish annual volumes, not previously reserved works.
    # The book-only cached catalogue omits these children of the calendar index.
    fi += [b for b in ['RB:eapiirrok','RB:tilhi/1886','RB:kirjapaino/1889','RB:kirjapaino/1890','RB:kirlehti/1908','RB:typografi']+['RB:kansankal/'+str(y) for y in range(1881,1891)] if b not in strings]
    selected=[];books=[];attempts=[];roles=['panel','panel','pilot','gate','gate','contrast']
    res=dict(utc=utc(),selected=selected,provisional=True,no_plants=True,metadata=metadata,audit=pin(G/'reservation_audit.json'),scope='Inherited1204-1220 union plus exact1221-1224 public reservations; no1223/1224 implementation or plant reads.',seeds=dict(skeleton=[1262500000,1262500199],transport=[1262510000,1262519999],fault=[1262520000,1262529999],controls=[1262530000,1262539999],pilot=[1262540000,1262549999],gate=[1262550000,1262559999],tail=[1262560000,1262569999]))
    dump('RESERVATIONS1225',res)
    for lang,candidates in [('EN',[n for n in range(60000,70000) if n not in nums]),('FI',fi)]:
        n=0
        for b in candidates:
            assert clock('stage0_source')<1100,'STAGE0_20MIN'
            e=dict(book=b,language=lang,role=roles[n],url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt' if lang=='EN' else 'https://runeberg.org/'+b[3:]+'/');selected.append(e);dump('RESERVATIONS1225',res)
            try:
                stem='PG'+str(b) if lang=='EN' else b[3:].replace('/','_');raw=G/f'books/{stem}.raw.txt';body=G/f'books/{stem}.body.txt'
                if lang=='EN':
                    s=fetch(e['url'],raw);a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z
                    h=s[:a.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();text=s[a.end():z.start()]
                else:
                    idx=fetch(e['url'],G/f'books/{stem}.index.html')
                    if '/' in b:
                        parent,year=b[3:].split('/');parenttext=(G/f'books/{parent}.index.html').read_text()
                        assert 'lang="fi"' in parenttext
                        title=html.unescape(re.search('<title>(.*?)</title>',parenttext,re.S)[1])+' '+year
                    else:
                        assert 'lang="fi"' in idx;title=html.unescape(re.search('<title>(.*?)</title>',idx,re.S)[1])
                    s=fetch('https://runeberg.org/download.pl?mode=ocrtext&work='+b[3:],raw);assert '<html' not in s[:500].lower();text=html.unescape(re.sub('<[^>]+>',' ',s))
                assert len(text)>20000;assert norm(title) not in titles and norm(title) not in [norm(x['title']) for x in books]
                tok=collections.Counter(re.findall('[a-zåäö]+',text.lower()));counts={k:tok[k] for k in ('ja','että','och','det','the','and')}
                assert (counts['ja']>=20 and counts['että']>=2 and counts['ja']>4*(counts['och']+1)) if lang=='FI' else counts['the']>30 and counts['and']>30
                body.write_text(text);books.append(e|dict(title=title,raw=pin(raw),body=pin(body),language_content_counts=counts,roles=['panel','pilot','gate','contrast'] if lang=='FI' else [e['role']]));n+=1;dump('SOURCES1225',dict(books=books,attempts=attempts,no_plants=True));print(lang,b,title,flush=True)
                if n==(6 if lang=='EN' else 2):break
            except Exception as ex:
                attempts.append(dict(book=b,error=repr(ex)));e['role']='rejected_candidate'
                dump('SOURCES1225',dict(books=books,attempts=attempts,no_plants=True));print('REJECTED',b,repr(ex),flush=True)
        assert n==(6 if lang=='EN' else 2),(lang,n)
    res.update(provisional=False,validated_books=[x['book'] for x in books],source_prior='Six English works and two fresh Finnish works (one translated illustrated collection, one separately published annual). Finnish roles share this two-work pool; no across-book replication claim. All choices precede plants.');dump('RESERVATIONS1225',res);dump('SOURCES1225',dict(utc=utc(),status='CONTENT_VERIFIED',books=books,attempts=attempts,no_plants=True))
    dump('NOVELTY1225',dict(nearest=['S2','S2c','ISOTARGET1222','CORE7511221','V_FREE1223','CLOSURE_QA1222/new2165'],difference='S2/S2c use old aligned starts. ISOTARGET/core751 certify individual glyph bijections, not literal source equality. S3 freezes their actual-coordinate equality hypothesis and joint source closure with explicit variants. V_FREE frees variant plaintext cells on S2c hosts; it does not give an independent keyed transport to each certified window. CLOSURE_QA lifts maps to source positions;1225 does not assume that lift, and tests window-level family membership under common free naming.',no_new_primitive_claim=True,no_decoder_yet=True))
    from ck1225_ledger import stage0
    stage0();dump('STAGE0_1225',dict(utc=utc(),seconds=clock('stage0_done'),sources=len(books),free_bytes=disk('stage0_done'),forbidden_paths_untouched=True));checkpoint('stage0 pins fresh reservations and closure ledger',True)
if __name__=='__main__':main()
