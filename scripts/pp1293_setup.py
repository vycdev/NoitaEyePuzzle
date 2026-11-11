"""Correctness and fresh public prose; never loads the Eye ciphertext."""
from pp1293_common import *
import urllib.request, urllib.parse

def stage0():
    clock('stage0_start')
    dump('START',dict(start_utc=START.isoformat(),limit_seconds=10800,max_numerical_workers=1,max_processes=2,initial_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),eye_access=False))
    checked=[]
    for manifest,field,wanted in [('results/tcladder_1283_20261110/v2/PROTOCOL.json','pins',{'scripts/tq1283_common.py','scripts/tq1283_model.py'}),('results/eyegeom_1279_20261110/PROTOCOL.json','code_pins',{'scripts/eg1279_generator.py','scripts/eg1279_priors.py','scripts/eg1279_common.py'})]:
        for p in read(ROOT/manifest)[field]:
            if p['path'] in wanted:assert pin(ROOT/p['path'])==p;checked.append(p)
    assert len(checked)==5
    gp=read(ROOT/'results/eyegeom_1279_20261110/PROTOCOL.json')['geometry'];assert pin(ROOT/gp['path'])==gp
    checks=[]
    for i in range(3):
        rng=random.Random(1293000000000+i);pt=[[rng.randrange(A) for _ in range(n)] for n in L]
        # Common-prefix source independent of any public glyph bytes.
        for d,children in NODES:
            parent=pt[children[0][0]][:];used=set()
            for child in children:
                b=child[0];prefix=parent[:d];v=next(x for x in range(A) if x not in used);used.add(v)
                for b in child:pt[b][:d]=prefix;pt[b][d]=v
        key,rs,moves,meta=draw_key(1293000100000+i)
        ct=encode(pt,key,rs,moves);check(ct,pt,key,rs,moves)
        assert base['encrypt'](pt,key,N)==ct and base['decrypt'](ct,key,N)==pt
        checks.append(dict(seed=1293000100000+i,characters=sum(L),roundtrip=True,pinned1283_equal=True))
    key,rs,moves,_=draw_key(1293000200000,'ADVANCE')
    dense=[[(b+t)%A for t in range(2*N)] for b in range(A)]
    ct=encode(dense,key,rs,moves);assert decode(ct,key,rs,moves)==dense
    recovered={};events=0
    for g in range(N):
        observed={t for row in ct for t,y in enumerate(row) if y==g}
        candidates=[p for p in range(N) if {t for t in range(2*N) if (p-t)%N in rs}==observed]
        assert candidates==[key['q'].index(g)]
        recovered[g]=candidates[0];events+=len(observed)
    dump('STAGE0',dict(passed=True,pins=checked,geometry=gp,roundtrips=checks,advance_control=dict(messages=A,characters=A*2*N,exact_starting_positions=83,analytic_occurrence_times=events,formula='(p-t) mod83 in {0,3,...,78}',wrap_correction='When p<t within the first turn, t mod3=(p+2) mod3, rather than p mod3. The exact modulo83 support is used; a single mod3 class is not universally exact.'),opening_tree_nodes=len(CELLS),eye_read=False))
    # Search only the two explicitly authorized ledger/map files.
    patterns=[r'per.glyph',r'occurrence.{0,40}(phase|fourier|modulo)',r'position.phase',r'phase.profile']
    hits=[]
    for f in ['notes/IDEAS.md','data/research-map.json']:
        for lineno,line in enumerate((ROOT/f).read_text().splitlines(),1):
            if any(re.search(p,line,re.I) for p in patterns):hits.append(dict(path=f,line=lineno,text=line[:1200]))
    dump('NOVELTY',dict(exact_occurrence_phase_test_found=False,search_patterns=patterns,hits=hits,nearest_prior='research-map clocked-83-cycle / clocked-83-cycle-small-codebook: exact translated occurrence supports, first eight bodies, codebook lower bound37. This test instead measures perturbation-dependent phase with frozen powered nulls on S3 P/T geometry.',selected_variant='Full mod3 and generic-reader/Fourier depth-decay test, no exact prior phase statistic located.'))
    clock('stage0_complete')

def sources():
    clock('stage1_sources_before')
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True,timeout=60)
    ns=dict(globals());defs(ROOT/'scripts/rw1264_sources.py',{'norm','audit','fetch','available'},ns)
    norm,audit,fetch,available=[ns[k] for k in ('norm','audit','fetch','available')]
    a=audit();books=[];attempts=[]
    _,page=fetch('https://fi.wikisource.org/wiki/Luokka:Novellit','fi_category.html')
    current=page
    for page_index in range(1,8):
        links=re.findall(r'href="([^"]+pagefrom=[^"]+)"',current)
        if not links:break
        query=urllib.parse.parse_qs(urllib.parse.urlsplit(html.unescape(links[-1])).query)
        u='https://fi.wikisource.org/wiki/Luokka:Novellit?'+urllib.parse.urlencode({'pagefrom':query['pagefrom'][0]})
        _,current=fetch(u,f'fi_category_{page_index}.html');page+=current
    _,novels=fetch('https://fi.wikisource.org/wiki/Luokka:Romaanit','fi_novels.html')
    page+=novels
    candidates=list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',page) if ':' not in urllib.parse.unquote(v[6:])))
    for title in candidates:
        if len(books)==2:break
        if not available(title,a) or title=='Etusivu':continue
        try:
            u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'WS_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
            aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))))
            assert not set(aliases)&set(a['numeric']),'PG_ALIAS_USED'
            links=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('gutenberg.org','runeberg.org'))))
            assert all(norm(v) not in a['strings'] for v in links),'LINKED_ALIAS_USED'
            ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)]
            ps=[v for v in ps if len(v)>160 and len(v.split())>25];body='\n\n'.join(ps)
            assert len(body)>10000 and len(ps)>=10,'SHORT'
            counts=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert counts['ja']>=10 and counts['ja']>3*counts['och'],'NOT_FI'
            bp=G/'books'/f'fi{len(books)}.txt';bp.write_text(body+'\n')
            books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',url=u,raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links))
            print('RESERVED',title,flush=True)
        except Exception as e:attempts.append(dict(title=title,error=str(e)));print('SKIP_FI',title,str(e),flush=True)
    dump('SOURCE_ATTEMPTS',dict(attempts=attempts))
    assert len(books)==2,'NEED_TWO_NEW_FI_WORKS'
    for bid in range(75500,75940):
        if len(books)==4:break
        if bid in a['numeric']:continue
        try:
            u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt')
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi,'MARKERS'
            head=s[:lo.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English','NOT_EN'
            title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert available(title,a),'TITLE_USED'
            assert not re.search(r'poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\.',title,re.I),'NOT_PROSE'
            mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html')
            subs=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)]
            assert any(re.search('fiction|stories',v,re.I) for v in subs),'NOT_NARRATIVE'
            body=s[lo.end():hi.start()];assert len(body)>12000,'SHORT'
            bp=G/'books'/f'en{len(books)-2}.txt';bp.write_text(body)
            books.append(dict(id='PG:'+str(bid),title=title,language='en',url=u,raw=pin(p),body=pin(bp),metadata=pin(mp),subjects=subs,PG_aliases=[bid]))
            print('RESERVED',bid,title,flush=True)
        except Exception as e:attempts.append(dict(id=bid,error=str(e)))
    assert len(books)==4,'NEED_TWO_NEW_EN_WORKS'
    dump('SOURCES',dict(books=books,attempts=attempts,audit_revision=a['revision'],audit_files=len(a['files']),audit_bulk=pin(G/'source_audit.json'),scope='Unused exact provider IDs, normalized titles, linked PG/Runeberg aliases; all committed source/reservation/novelty metadata at origin/main. No author independence claim.',before_plants_scored=True))
    dump('RESERVATIONS',dict(books=books,seeds='1293xxxxxxxxxx as frozen in PROTOCOL; source seed offsets and purpose disjoint',before_plants=True))
    clock('stage1_sources_complete')
if __name__=='__main__':
    {'stage0':stage0,'sources':sources}[sys.argv[1]]()
