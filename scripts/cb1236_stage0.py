"""Administrative pins and fresh source reservations, before puzzle plants."""
from cb1236_common import *
import html, unicodedata, urllib.request

def norm(s):
    return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',html.unescape(s).lower().replace('w','v')).encode('ascii','ignore').decode()).strip()

def audit():
    inherited=read(ROOT/'generated/cr1235/reservation_audit.json')
    nums=set(inherited['numeric_IDs']);strings=set(inherited['exact_strings']);titles=set(inherited['normalized_titles']);values=set(inherited['seeds']);intervals=list(inherited['seed_intervals']);metadata=[];inherited_only=[]
    prohibited=('tk1234','tckey_1234','m111_1233','marathon111_1233')
    paths=[p for p in subprocess.check_output(['git','ls-files','-z'],text=True).split('\0') if p and 'reservation' in Path(p).name.lower() and not p.startswith('scratch/')]
    old={x['path']:x for x in inherited['metadata']}
    def visit(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items():visit(b,a)
        elif isinstance(x,list):
            if len(x)==2 and all(type(a)==int for a in x) and x[0]<=x[1] and x[0]>100000:intervals.append(x)
            for a in x:visit(a,k)
        elif type(x)==int:
            values.add(x)
            if 0<x<100000:nums.add(x)
        elif isinstance(x,str):
            strings.add(x)
            if 'title' in k.lower():titles.add(norm(x))
            nums.update(int(t) for t in re.findall(r'(?i)(?:/ebooks/|/epub/|\bPG)([0-9]+)(?![0-9])',x))
            if 'seed' in k.lower():values.update(int(t)for t in re.findall(r'(?<!\d)\d{6,}(?!\d)',x))
    for name in sorted(paths):
        if any(t in name for t in prohibited):
            assert name in old,('FORBIDDEN_RESERVATION_NOT_IN_INHERITED_UNION',name)
            inherited_only.append(old[name]);continue
        raw=(ROOT/name).read_bytes()
        try:visit(json.loads(raw))
        except (ValueError,UnicodeError):
            text=raw.decode();strings.update(re.findall(r'WS:[^\s"<>]+|(?i:PG)\d+|https?://[^\s"<>]+',text));nums.update(int(t)for t in re.findall(r'(?i)(?:/ebooks/|/epub/|\bPG)([0-9]+)(?![0-9])',text))
        metadata.append(dict(path=name,bytes=len(raw),sha256=sha(raw)))
    au=dict(utc=utc(),revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),metadata=metadata,inherited_only_prohibited_metadata=inherited_only,inherited_union=pin(ROOT/'generated/cr1235/reservation_audit.json'),numeric_IDs=sorted(nums),exact_strings=sorted(strings),normalized_titles=sorted(titles),seeds=sorted(values),seed_intervals=intervals,match_rule='Full numeric/provider IDs and normalized full titles; no substring ID matches. Prohibited path values only inherited from1235 aggregate, never opened or hashed here.')
    write(G/'reservation_audit.json',au);return au

def main():
    setup();clock('stage0_start');free=disk('stage0');status=job_status('stage0');au=audit();nums=set(au['numeric_IDs']);ss=set(au['exact_strings']);titles=set(au['normalized_titles']);seedrange=[612360000000,612360999999]
    assert not any(seedrange[0]<=s<=seedrange[1]for s in au['seeds'])
    assert all(seedrange[1]<a or b<seedrange[0]for a,b in au['seed_intervals'])
    books=[];attempts=[]
    for b in read(ROOT/'results/tknear_1229_20261109/SOURCE_POOL1229.json')['candidates']:
        if b['book'] in ss or norm(b['title'])in titles or b['body']['bytes']<20000:continue
        p=ROOT/b['body']['path']
        if not p.exists():p=Path('/Users/vycdev/code/NoitaEyePuzzle')/b['body']['path']
        if not p.exists():continue
        raw=p.read_bytes();assert sha(raw)==b['body']['sha256'] and len(raw)==b['body']['bytes']
        dest=G/f'books/FI{len(books)}.body.txt';dest.write_bytes(raw)
        books.append(b|dict(body=pin(dest),donor=str(p),role='fresh_FI'))
        if len(books)==2:break
    if len(books)<2:
        from cb1236_public import finnish,FI_CANDIDATES
        for i,title in enumerate(FI_CANDIDATES):
            assert clock('stage0_FI_public')<850,'STAGE0_15MIN'
            try:
                b=finnish(title,au,f'pilotFI{i}')
                if b['body']['bytes']<6000:continue
                books.append(b|dict(role='fresh_FI'));print('FI',b['book'],b['body']['bytes'],flush=True)
                if len(books)==2:break
            except Exception as e:attempts.append(dict(title=title,error=repr(e)))
    assert len(books)==2,'TWO_FRESH_FINNISH_SOURCES_REQUIRED'
    for bid in range(75457,75800):
        if bid in nums:continue
        assert clock('stage0_public_source')<850,'STAGE0_15MIN'
        try:
            p=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
            if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=20).read())
            text=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',text);z=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert a and z
            head=text[:a.start()];title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert norm(title)not in titles
            assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English'
            body=text[a.end():z.start()];counts=collections.Counter(re.findall('[a-z]+',body.lower()));assert len(body)>30000 and counts['the']>30 and counts['and']>30
            bp=G/f'books/PG{bid}.body.txt';bp.write_text(body);books.append(dict(book=bid,language='EN',title=title,url=url,raw=pin(p),body=pin(bp),role='fresh_EN'))
            if len(books)==4:break
        except Exception as e:attempts.append(dict(book=bid,error=repr(e)))
    assert len(books)==4
    dump('SOURCES1236',dict(utc=utc(),books=books,attempts=attempts))
    dump('RESERVATIONS1236',dict(utc=utc(),selected=books,seeds=dict(reserved=seedrange,plants=[612360000000,612360000007],decoys=[612360100000,612360100007],bank=[612360200000,612360299999]),audit=pin(G/'reservation_audit.json'),metadata=au['metadata'],inherited_only_prohibited_metadata=au['inherited_only_prohibited_metadata'],exact_tokens=True,source_ID_and_title_disjoint=True,seed_intervals_disjoint=True,no_plants=True))
    old=read(ROOT/'results/cribrecap_1235_20261109/PINS1235.json');pins=[]
    for e in old['pins']:
        if 'SOURCES' in e['path']:continue
        actual=pin(ROOT/e['path']);assert actual==e,('PIN_DRIFT',e['path']);pins.append(actual)
    extra=['results/cribrecap_1235_20261109/FREEZE_JOB1235.json','results/cribrecap_1235_20261109/REQUEST_DRAFT_1235.json','results/cribrecap_1235_20261109/FREEZE_TRANSPORT1235.json','results/cribrecap_1235_20261109/TRANSPORT_RESUME_TEST1235.json']
    pins.extend(pin(ROOT/p)for p in extra)
    sk='results/coreskel3_1225_20261109/SKELETON1225.json';raw=subprocess.check_output(['git','show','02816852c:'+sk]);assert raw==(ROOT/sk).read_bytes();write(G/'S3.json',json.loads(raw));pins.append(pin(ROOT/sk))
    assert pin(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md')['sha256']==RULE
    dump('PINS1236',dict(utc=utc(),start=START.isoformat(),deadline=DEADLINE.isoformat(),pins=pins,S3_revision='02816852c',A27_v3_SHA=RULE,Eye_parent_payloads_read=0,workers=1,free_bytes=free))
    (ROOT/'notes/CRIBBANK2_20261109.md').write_text('# CRIBBANK2 — step1236, lane3\n\nNo readable Eye text appeared.\n\nStart '+START.isoformat()+'; hard deadline '+DEADLINE.isoformat()+'. UTC elapsed is charged as awake on the owner-declared nonsleeping Mac. Stage0 verifies the unchanged1220decoder/encrypter, A27v3, S3at02816852c and1235job/draft; reserves2EN+2FIand seeds before plants. One numerical worker while either long job runs.\n')
    dump('STAGE0_1236',dict(utc=utc(),seconds=clock('stage0_done'),free_bytes=free,status=status,books=4,no_plants=True,reservation_files=len(au['metadata'])+len(au['inherited_only_prohibited_metadata'])))
    checkpoint('stage0 pins and fresh source seed reservations before plants')

if __name__=='__main__':main()
