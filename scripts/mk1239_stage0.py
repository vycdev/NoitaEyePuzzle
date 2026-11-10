"""Size-only disk audit, exact reservation audit and public source reservations."""
from mk1239_common import *
import urllib.request
def bulk_audit():
    setup();clock('stage0_disk_first');before=disk('initial');prior=R/'DISK_PROGRESS1239.json';rows=read(prior)['rows'] if prior.exists() else [];missing=[];deadline=START+dt.timedelta(minutes=24,seconds=30)
    clones=[ROOT]+[ROOT.parent/('NoitaEyePuzzle-lane'+str(k)) for k in (2,3,4)]
    clones += [ROOT.parent/('NoitaEyePuzzle-longjob-'+n) for n in ('transport_recap_job_1235','cribrecap_job_1235')]
    for clone in clones:
        if any(r['clone']==clone.name for r in rows):continue
        roots=[]
        if (clone/'generated').is_dir():roots.extend((clone/'generated').iterdir())
        # Only directory names and stat sizes are inspected in other clones.
        if (clone/'results').is_dir():roots.extend(p/'generated' for p in (clone/'results').iterdir() if p.is_dir() and (p/'generated').is_dir())
        roots=[p for p in roots if p.is_dir() and not p.is_symlink()]
        if not roots:continue
        for p in roots:
            remaining=(deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()
            if remaining<=0:missing.append(dict(clone=clone.name,tree=str(p.relative_to(clone)),reason='Stage0 25minute time cap'));continue
            try:
                result=subprocess.run(['du','-sk',str(p)],capture_output=True,text=True,timeout=min(8,remaining))
                kb,path=result.stdout.strip().split('\t',1);rows.append(dict(clone=clone.name,tree=str(p.relative_to(clone)),step_tag=p.parent.name if p.name=='generated' else p.name,allocated_bytes=int(kb)*1024))
            except subprocess.TimeoutExpired:missing.append(dict(clone=clone.name,tree=str(p.relative_to(clone)),reason='Per-tree8second size traversal cap within Stage0 budget'))
        dump('DISK_PROGRESS1239',dict(utc=utc(),rows=rows,missing=missing))
    dump('DISK1239',dict(utc=utc(),free_before=before,free_after=disk('audit_complete'),rows=rows,missing=missing,complete=not missing,scope='Four requested active clones plus both1235long-job clone directories, sizes only; no file content, hash or deletion outside this clone.',audit_correction='The initial Python walk unnecessarily included all historical long-job clones and was interrupted before any deletion or completed result. Native du then completed lanes1/2. Remaining traversals are bounded by Stage0 time. Unrelated ps inspection was sandbox-denied; no process was inspected or changed. Only this task own audit helpers were interrupted through their sessions.',deletion_performed=False,deletion_rule='Only own whole ignored trees from steps <=1180 if free <15GiB, after committed exact-path protection manifest. Initial and current free exceed15GiB.'))
def reservations():
    setup();clock('stage0_reservations');head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();names=subprocess.check_output(['git','ls-tree','-r','--name-only',head],text=True).splitlines();tokens=set();titles=set();meta=[]
    def walk(x,key=''):
        if isinstance(x,dict):
            for a,b in x.items():walk(b,a)
        elif isinstance(x,list):
            for b in x:walk(b,key)
        elif isinstance(x,int) and 0<x<100000:tokens.add('PG:'+str(x))
        elif isinstance(x,str):
            if 'title' in key.lower():titles.add(norm(x))
            for m in re.finditer(r'(?<![A-Za-z0-9])(?:PG[: ]?|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,6})(?!\d)',x,re.I):tokens.add('PG:'+str(int(m[1])))
            for m in re.finditer(r'(?<![A-Za-z0-9])(?:RB:|runeberg\.org/)([A-Za-z0-9_./-]+)',x):tokens.add('RB:'+m[1].rstrip('./'))
            for m in re.finditer(r'(?:WS:|wikisource\.org/wiki/)([^\s"<>]+)',x):tokens.add('WS:'+m[1])
            if re.fullmatch(r'\d{1,5}',x) and any(z in key.lower() for z in ('book','id','source')):tokens.add('PG:'+str(int(x)))
    for p in names:
        if not re.search('RESERVATIONS',Path(p).name,re.I):continue
        # Include every committed reservation through the current pre1239 head.
        raw=subprocess.check_output(['git','show',head+':'+p])
        try:walk(json.loads(raw))
        except (ValueError,UnicodeError):walk(raw.decode())
        meta.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    dump('RESERVED_SET1239',dict(through_commit=head,tokens=sorted(tokens),titles=sorted(titles),files=meta,policy='Exact whole tokens and normalized whole titles. Administrative small integers conservatively reserve PG IDs; never substring matching. Every committed filename containing RESERVATIONS is included.'))
    return tokens,titles
def pins():
    paths=['AGENTS.md','notes/IDEAS.md','data/research-map.json','notes/MARATHON111_20261109.md','notes/TCKEY_20261109.md','notes/TKNEAR2_20261109.md','notes/CORESKEL3_20261109.md','notes/MARATHON66_20261103.md','notes/MARATHON67_20261103.md','notes/MARATHON69_20261103.md','notes/MARATHON69_COMPLETION_20261103.md','notes/M69RUN_20261105.md','notes/M69RUN2_20261105.md','results/cribbank2_1236_20261109/BANK1236.json','results/marathon111_1233_20261109/CORRECTED_PINS1233.json','results/coreskel3_1225_20261109/SKELETON1225.json','results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','results/edgemask_1133_20261106/CORESCREEN1133.json']
    for p in ('SKELETON1225.json',):shutil.copyfile(ROOT/'results/coreskel3_1225_20261109'/p,G/'pins'/p)
    dump('PINS1239',dict(utc=utc(),pins=[pin(ROOT/p) for p in paths],Eye_parent_metadata=read(ROOT/'results/marathon111_1233_20261109/CORRECTED_PINS1233.json'),Eye_parent_contents_opened=False,owned=['scripts/mk1239*','generated/mk1239','results/marathon112_1239_20261110','notes/MARATHON112_20261110.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html'],forbidden='scratch; private fixtures; historical Eye answers; actdec1238; cribswap1237; longjob contents except size-only disk audit; other-clone writes; TC/K0 work; job submission'))
def fetch(url,path):
    path=Path(path)
    if not path.exists():
        req=urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzleResearch/1.0 (public-domain text for local hobby puzzle experiments)','Api-User-Agent':'NoitaEyePuzzleResearch/1.0'})
        path.write_bytes(urllib.request.urlopen(req,timeout=20).read())
    return path.read_bytes().decode('utf-8-sig')
def sources():
    setup();clock('stage0_sources');a=read(R/'RESERVED_SET1239.json');tokens=set(a['tokens']);titles=set(a['titles']);books=[];attempts=[]
    import urllib.parse
    decoded={urllib.parse.unquote(x).replace('_',' ') for x in tokens}
    catalog='https://fi.wikisource.org/w/api.php?action=query&format=json&list=categorymembers&cmtitle=Luokka:Romaanit&cmlimit=100&maxlag=5'
    cat=json.loads(fetch(catalog,G/'books/ws_romaanit.json'))
    candidates=[x['title'].removeprefix('Luokka:') for x in cat['query']['categorymembers']]
    for title in candidates:
        if sum(b['language']=='FI' for b in books)==4:break
        bid='WS:'+title
        if bid in decoded or norm(title) in titles or norm(title)+' finnish' in titles:continue
        try:
            stem=hashlib.sha256(title.encode()).hexdigest()[:12];raw=G/'books'/('WS_'+stem+'.raw.json');url='https://fi.wikisource.org/w/api.php?'+urllib.parse.urlencode(dict(action='parse',format='json',page=title,prop='text',maxlag=5));data=json.loads(fetch(url,raw));text=data['parse']['text']['*']
            text=re.sub(r'<(script|style)\b.*?</\1>',' ',text,flags=re.S);text=html.unescape(re.sub('<[^>]*>',' ',text));assert len(text)>6000
            words=collections.Counter(re.findall('[a-zåäö]+',text.lower()));counts={w:words[w] for w in ('ja','että','oli','hän','och','det')};assert counts['ja']>=20 and counts['että']>=3 and counts['oli']+counts['hän']>=20 and counts['ja']>4*(counts['och']+1)
            body=G/'books'/('WS_'+stem+'.body.txt');body.write_text(norm(text));role='development' if sum(b['language']=='FI' for b in books)<2 else 'gate';books.append(dict(book=bid,title=title,language='FI',role=role,url='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_')),raw=pin(raw),body=pin(body),counts=counts,qualification='Finnish Wikisource book or published novel excerpt, not necessarily the full novel; explicit Finnish versus Swedish token test.'))
        except Exception as e:attempts.append(dict(book=bid,error=repr(e)))
    for n in range(74800,78000):
        if 'PG:'+str(n) in tokens:continue
        if sum(b['language']=='EN' for b in books)==4:break
        if clock('EN_source_search')>1200:break
        try:
            url=f'https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt';raw=G/'books'/('PG_'+str(n)+'.raw.txt');s=fetch(url,raw);start=re.search(r'\*\*\* START OF .*?\*\*\*',s);end=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert start and end
            h=s[:start.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();assert norm(title) not in titles and all(norm(title)!=norm(b['title']) for b in books)
            assert not re.search(r'slang|dictionary|catalogue|poems|poetry|verse|encyclop',title,re.I),'Not a prose planting source'
            text=norm(s[start.end():end.start()]);assert len(text)>50000 and text.count(' the ')>30 and text.count(' and ')>30
            body=G/'books'/('PG_'+str(n)+'.body.txt');body.write_text(text);role='development' if sum(b['language']=='EN' for b in books)<2 else 'gate';books.append(dict(book='PG:'+str(n),title=title,language='EN',role=role,url=url,raw=pin(raw),body=pin(body)))
        except Exception as e:attempts.append(dict(book='PG:'+str(n),error=repr(e)))
    dump('SOURCE_PREFLIGHT1239',dict(utc=utc(),books=books,attempts=attempts))
    assert collections.Counter((b['language'],b['role']) for b in books)==collections.Counter({('EN','development'):2,('FI','development'):2,('EN','gate'):2,('FI','gate'):2})
    dump('SOURCES1239',dict(utc=utc(),books=books,attempts=attempts,Wikisource='Initial unversioned user-agent was rejected403; versioned research user-agent succeeds, respecting the public API policy. No login.',Runeberg_correction='The unreserved top-level catalog row concealed already reserved annual volumes. Two preliminary source probes were reserved; no plant used them. Novel selection uses the full exact-token set.',Finnish='Four unreserved Finnish Wikisource novels, with Swedish check. Accent folding to A27 fixed before sampling.'))
    dump('RESERVATIONS1239',dict(utc=utc(),through_commit=a['through_commit'],books=books,seeds=[1239000000000,1239009999999],audit=pin(R/'RESERVED_SET1239.json'),before_any_plant=True,exact_token_matching=True))
    print([(b['book'],b['role'],b['title']) for b in books],flush=True)
if __name__=='__main__':
    globals()[sys.argv[1]]()
