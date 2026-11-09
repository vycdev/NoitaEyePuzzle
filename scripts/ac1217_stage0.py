"""Metadata-only reservation audit, sealed-byte pins and fresh public sources."""
from ac1217_common import *
import urllib.request, html, unicodedata
def norm(s): return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()
def fetch(url,p):
    disk('fetch:'+p.name)
    if not p.exists():
        req=urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch/1217 public text download'})
        p.write_bytes(urllib.request.urlopen(req,timeout=20).read())
    return p.read_bytes().decode('utf-8-sig')
def main():
    clock('stage0'); initial=disk('start')
    subprocess.run(['git','fetch','origin','main'],check=True)
    commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
    namespaces=['marathon106_1204_20261108','skelr_1205_20261108','basepre_1206_20261108','skelr2_1207_20261108','skelr3_1208_20261108','pfxsplit_1209_20261108','m1red_1210_20261108','marathon107_1211_20261108','carrygate_1212_20261108','chartsplit_1213_20261109','rootcore_1214_20261109','jobcontrast_1215_20261109','marathon108_1216_20261109']
    names=subprocess.check_output(['git','ls-tree','-r','--name-only',commit,*['results/'+n+'/'for n in namespaces]],text=True).splitlines()
    # Only reservation metadata is inspected, including the explicitly requested
    # 1204..1215 reservation audit. No prohibited lane implementation/input is read.
    paths=[p for p in names if p.startswith('results/') and p.endswith('.json') and (re.search(r'(?:^|_)RESERVATIONS?(?:\d|_|\.)',Path(p).name,re.I) or p in ('results/skelr3_1208_20261108/SOURCES1208.json'))]
    nums=set(); strings=set(); titles=set(); meta=[]
    def visit(x,field=''):
        if isinstance(x,dict):
            for k,v in x.items():visit(v,k)
        elif isinstance(x,list):
            for v in x:visit(v,field)
        elif type(x)==int and 0<x<100000 and any(w in field.lower() for w in ('book','spare','ids','union','reserved','english','finnish')):nums.add(x)
        elif isinstance(x,str):
            strings.add(x)
            if 'title' in field.lower():titles.add(norm(x))
            for m in re.finditer(r'(?:PG|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,5})',x,re.I):nums.add(int(m[1]))
    for p in paths:
        raw=subprocess.check_output(['git','show',commit+':'+p]); visit(json.loads(raw))
        meta.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    required={str(n):[m for m in meta if re.search(r'(?<!\d)'+str(n)+r'(?!\d)',m['path'])] for n in range(1204,1217)}
    write(G/'reservation_audit.json',dict(numeric_union=sorted(nums),strings=sorted(strings),titles=sorted(titles),metadata=meta))
    # Hash sealed bytes only; do not parse their content before the Stage2 freeze.
    old=ROOT/'results/pfxsplit_1209_20261108'; pins=[]
    frozen=read(ROOT/'results/skelr3_1208_20261108/DECODER_FREEZE1208.json')
    for p in frozen['pins']:
        assert pin(ROOT/p['path'])==p,('PIN_CHANGED',p['path']);pins.append(p)
    ep=Path(frozen['Eye']['packet_source']);eye_pin=pin(ep);assert eye_pin['sha256']==frozen['Eye']['expected_sha256']
    pins.append(eye_pin)
    for name in ['Eye_PFXWORD7']+[f'Eye_{d}_parent{i}' for d in ('PFXWORD7','PFXCOUNT7') for i in range(4)]:
        seal=read(old/f'SEAL_{name}.json'); expected=seal['input']; source=ROOT/expected['path']
        if not source.exists():source=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')/expected['path']
        actual=pin(source); assert (actual['sha256'],actual['bytes'])==(expected['sha256'],expected['bytes']),(name,actual,expected)
        pins += [pin(old/f'SEAL_{name}.json'),actual]
    for p in ['results/carrygate_1212_20261108/FREEZE1212.json','scripts/sk1208_run.py','scripts/sk1208_gate.py','scripts/cg1212_run.py','scripts/rc1214_root.cpp','scripts/rc1214_root_variant.cpp','scripts/rc1214_root_strict.cpp','scripts/rc1214_fast.h','scripts/rc1214_common.py','results/rootcore_1214_20261109/PINS1214.json','results/marathon108_1216_20261109/HOSTS1216.json','results/marathon108_1216_20261109/ADMISSION1216.json','results/marathon108_1216_20261109/ROOT1216.json','results/marathon108_1216_20261109/ADMISSION_FREEZE1216.json','results/marathon108_1216_20261109/COUNTING1216.json','scripts/m108_1216_models.py','scripts/m108_1216_root.py','scripts/m108_1216_stage2.py','scripts/m108_1216_sources.py','scripts/m108_1216_stat.py']:
        pins.append(pin(ROOT/p))
    dump('PINS1217',dict(start_utc=START.isoformat(),utc=utc(),origin_commit=commit,pins=pins,Eye_content_parsed=False,metadata_only_exception='Required reservation metadata audit, no other-lane code/data or long-job paths',input_order='E1/W1/E2/W2/E3/W3/E4/W4/E5'))
    # Public Finnish catalog is a finite bibliographic candidate inventory.
    catalog=fetch('https://www.gutenberg.org/browse/languages/fi',G/'books/finnish_catalog.html')
    fi=list(dict.fromkeys(int(x) for x in re.findall(r'href="(?:https?://www\.gutenberg\.org)?/ebooks/(\d+)"',catalog)))
    fi=[b for b in fi if b not in nums]
    # Earlier reservation unions cover the full Finnish Gutenberg catalog.
    # Use distinct Finnish calendar year volumes; not provider relabels of PG.
    calendar=fetch('https://runeberg.org/kansankal/',G/'books/finnish_calendar_catalog.html')
    assert 'lang="fi"' in calendar
    works=list(dict.fromkeys(re.findall(r'href="(18\d\d|19\d\d)/',calendar)))
    fi=['RB:kansankal/'+y for y in works if not any('kansankal/'+y in s for s in strings)]
    printers=fetch('https://runeberg.org/kirjapaino/',G/'books/finnish_printers_catalog.html')
    assert 'lang="fi"' in printers
    fi += ['RB:kirjapaino/'+y for y in dict.fromkeys(re.findall(r'href="(18\d\d|19\d\d)/',printers)) if not any('kirjapaino/'+y in s for s in strings)]
    radio=fetch('https://runeberg.org/radio/',G/'books/radio_catalog.html')
    fi += ['RB:radio/'+y for y in dict.fromkeys(re.findall(r'href="(18\d\d|19\d\d)/',radio)) if not any('radio/'+y in s for s in strings)]
    catalog_all=fetch('https://runeberg.org/katalog.html',G/'books/all_catalog.html')
    for row in re.findall(r'<tr\b.*?</tr>',catalog_all,re.S):
        if 'alt="fi"' not in row or 'alt="Book"' not in row:continue
        m=re.search(r'<a href="/([^"./]+)/">([^<]+)</a>',row)
        if m and m[1] not in ('tekasana','fisv1968','fiet1971','biblia-fi','raamattu','kalevala','pieni') and not any('RB:'+m[1]==z for z in strings) and norm(m[2]) not in titles:fi.append('RB:'+m[1])
    fi=list(dict.fromkeys(fi));assert len(fi)>=10,('FRESH_CANDIDATES',fi)
    en=[b for b in range(38000,38300) if b not in nums and b not in fi]
    selected=[]; books=[]; attempts=[]
    res=dict(start_utc=START.isoformat(),origin_commit=commit,metadata=meta,required_steps={k:[x['path'] for x in v] for k,v in required.items()},missing_reservation_metadata=[k for k,v in required.items() if not v],selected=selected,provisional=True,no_plants=True,seeds=dict(admission=1217200000,root=1217300000,pilot=1217400000,gate=1217500000))
    dump('RESERVATIONS1217',res)
    roles=['panel','panel','pilot','gate','gate','calibration','contrast','contrast','spare','spare']
    for lang, candidates in [('EN',en),('FI',fi)]:
        n=0
        for b in candidates:
            assert clock('stage0_fetch')<1100,'STAGE0_20_MIN_CAP'
            e=dict(book=b,language=lang,role=roles[n],url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt' if lang=='EN' else 'https://runeberg.org/'+b[3:]+'/')
            selected.append(e);dump('RESERVATIONS1217',res)
            try:
                if lang=='FI':
                    work=b[3:];stem=work.replace('/','_');ip=G/f'books/{stem}.index.html';idx=fetch(e['url'],ip)
                    assert 'lang="fi"' in idx,'NOT_FINNISH_METADATA'
                    title=html.unescape(re.search('<title>(.*?)</title>',idx,re.S)[1]);assert norm(title) not in titles,('TITLE_ALIAS',title)
                    raw=G/f'books/{stem}.raw.txt';txt=fetch('https://runeberg.org/download.pl?mode=ocrtext&work='+work,raw)
                    assert len(txt)>20000 and '<html' not in txt[:500].lower(),'NO_OCR'
                    body=G/f'books/{stem}.body.txt';body.write_text(html.unescape(re.sub('<[^>]+>',' ',txt)))
                    tokens=collections.Counter(re.findall('[a-zåäö]+',body.read_text().lower()));assert tokens['ja']>tokens['och']and tokens['että']>0,'FINNISH_METADATA_CONTENT_MISMATCH'
                    books.append(e|dict(title=title,index=pin(ip),raw=pin(raw),body=pin(body)));n+=1
                    dump('SOURCES1217',dict(utc=utc(),books=books,attempts=attempts,no_plants=True));print(lang,b,title,flush=True)
                    if n==10:break
                    continue
                raw=G/f'books/PG{b}.raw.txt';s=fetch(e['url'],raw)
                a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z,'PG_BOUNDARIES'
                h=s[:a.start()];language=re.search(r'^Language:\s*(.+)',h,re.M)[1].strip();assert language==('English' if lang=='EN' else 'Finnish'),language
                title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();assert norm(title) not in titles,('TITLE_ALIAS',title)
                assert norm(title) not in [norm(x['title']) for x in books],('LOCAL_TITLE_ALIAS',title)
                body=G/f'books/PG{b}.body.txt';body.write_text(s[a.end():z.start()]);assert body.stat().st_size>20000,'SHORT_BOOK'
                books.append(e|dict(title=title,raw=pin(raw),body=pin(body)));n+=1
                dump('SOURCES1217',dict(utc=utc(),books=books,attempts=attempts,no_plants=True))
                print(lang,b,title,flush=True)
                if n==10:break
            except Exception as ex:attempts.append(dict(book=b,language=lang,error=repr(ex)));e['role']='rejected_candidate'
        assert n>=10,(lang,n,attempts)
    res.update(provisional=False,validated_utc=utc(),validated_books=[x['book'] for x in books]);dump('RESERVATIONS1217',res)
    dump('SOURCES1217',dict(utc=utc(),status='VALIDATED',books=books,attempts=attempts,no_plants=True,provider_disjoint=True,title_check='Reservation explicit titles plus work IDs; same-language duplicate titles rejected',source_law='A27 segmented word-boundary tree/mask/copied-core natural text; native A30 where specified.'))
    dump('STAGE0_1217',dict(utc=utc(),status='PASS',free_bytes_initial=initial,metadata_count=len(meta),EN=10,FI=10,elapsed=clock('stage0_complete'),sealed_packet_hashes_verified=9))
    from ac1217_ledger import stage0_ledger
    stage0_ledger()
    checkpoint('stage0 sealed pins reservations twenty fresh books ledger map',True)
if __name__=='__main__':main()
