"""Reserve fresh public works, freeze the job, then make sealed practice plants."""
from tt1298_common import *
import urllib.request, urllib.parse
import numpy as np
defs(ROOT/'scripts/rw1264_sources.py',{'norm','audit','fetch','available'},globals())
defs(ROOT/'scripts/tq1283_model.py',{'source','Union'},globals())
JG=ROOT/'results/tctime_1298/generated'
tree=ast.parse((ROOT/'scripts/rw1264_sources.py').read_text());af=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='audit');af.name='audit_external'
for node in ast.walk(af):
    if isinstance(node,ast.Tuple) and all(isinstance(x,ast.Constant) for x in node.elts) and [x.value for x in node.elts]==['scratch/','raw/','truth/']:node.elts.append(ast.Constant('results/tctime_1298_20261111/'))
exec(compile(ast.fix_missing_locations(ast.Module(body=[af],type_ignores=[])),'owned_metadata_audit','exec'),globals())
def fresh_check(books,prior):
    for b in books:
        assert available(b['title'],prior),('CONCURRENT_TITLE_RESERVATION',b['id'])
        assert not set(b['PG_aliases'])&set(prior['numeric']),('CONCURRENT_PG_RESERVATION',b['id'])
        assert all(norm(v) not in prior['strings'] for v in b['provider_links']),('CONCURRENT_LINK_RESERVATION',b['id'])
def reserve():
    clock('stage3_source_before',solver=True)
    subprocess.run(['git','fetch','origin','main'],check=True,timeout=60);prior=audit_external();books=[];attempts=[];beg=time.monotonic()
    queue=['https://fi.wikisource.org/wiki/Luokka:Novellit'];seen=set();candidates=[]
    while queue and len(seen)<8:
        url=queue.pop(0)
        if url in seen:continue
        seen.add(url);_,page=fetch(url,'job_fi_category_'+hashlib.sha256(url.encode()).hexdigest()[:12]+'.html')
        candidates.extend(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',page) if ':' not in urllib.parse.unquote(v[6:]))
        queue.extend(urllib.parse.urljoin(url,html.unescape(v).split('#')[0]) for v in re.findall(r'href="([^"]+)"',page) if 'pagefrom=' in v)
    candidates=list(dict.fromkeys(candidates))
    dump('SOURCE_DISCOVERY',dict(category_pages=len(seen),category_titles=len(candidates),available_titles=sum(available(v,prior) and v!='Etusivu' for v in candidates),pagination_required=True))
    random.Random(1298).shuffle(candidates)
    for title in candidates:
        if len(books)==2:break
        assert time.monotonic()-beg<1200,'SOURCE_STAGE_TIME_LIMIT'
        if not available(title,prior) or title=='Etusivu':continue
        try:
            u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'job_WS_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
            aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))))
            assert not set(aliases)&set(prior['numeric']),'PG_ALIAS_USED'
            links=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('gutenberg.org','runeberg.org'))))
            assert all(norm(v) not in prior['strings'] for v in links),'LINKED_ALIAS_USED'
            ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25]
            body='\n\n'.join(ps)+'\n';assert len(normalize(body))>=12000,'SHORT'
            counts=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert counts['ja']>=10 and counts['ja']>3*counts['och'],'NOT_FI'
            bp=G/'books'/f'job_fi{len(books)}.txt';bp.write_text(body)
            books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',url=u,raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links,role='fresh_job'))
            print('RESERVED',books[-1]['id'],flush=True)
        except Exception as e:attempts.append(dict(title=title,error=str(e)))
    if len(books)!=2:dump('SOURCE_DISCOVERY_FAILURE',dict(attempts=attempts,selected=books))
    assert len(books)==2,'NEED_TWO_FRESH_FI'
    for bid in range(76800,77100):
        if len(books)==4:break
        assert time.monotonic()-beg<1200,'SOURCE_STAGE_TIME_LIMIT'
        if bid in prior['numeric']:continue
        try:
            u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'job_PG{bid}.txt')
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi,'NO_MARKERS';head=s[:lo.start()]
            assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English','NOT_EN';title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert available(title,prior),'TITLE_USED'
            assert not re.search('poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\\.',title,re.I),'NOT_PROSE'
            mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'job_PG{bid}_metadata.html');subjects=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)]
            assert any(re.search('fiction|stories',v,re.I) for v in subjects),'NOT_NARRATIVE';body=s[lo.end():hi.start()];assert len(normalize(body))>=12000,'SHORT'
            bp=G/'books'/f'job_en{len(books)-2}.txt';bp.write_text(body);books.append(dict(id='PG:'+str(bid),title=title,language='en',url=u,raw=pin(p),body=pin(bp),metadata=pin(mp),subjects=subjects,PG_aliases=[bid],provider_links=[],role='fresh_job'))
            print('RESERVED',books[-1]['id'],flush=True)
        except Exception as e:attempts.append(dict(id=bid,error=str(e)))
    assert len(books)==4
    assert len({norm(b['title']) for b in books})==4
    subprocess.run(['git','fetch','origin','main'],check=True,timeout=60);prior=audit_external();fresh_check(books,prior)
    snapshot=G/('source_audit_reservation_'+prior['revision'][:12]+'.json');write(snapshot,prior)
    dump('LONGJOB_RESERVATIONS',dict(books=books,attempts=attempts,audit_revision=prior['revision'],audit_bulk=pin(snapshot),audit_metadata_files=len(prior['files']),before_fresh_generation=True,scope='Exact PG IDs, normalized titles, WS IDs and visible PG/Runeberg aliases against all committed source reservations, including1283v2,1292,1297. This step own metadata excluded. No author independence claim.'))
    clock('stage3_source_after');checkpoint('reserve four fresh long job source works')
def materials():
    for d in ('tmp','cache','inputs','outputs','state','books'):(JG/d).mkdir(parents=True,exist_ok=True)
    for name in ('search','lm_en.bin','lm_fi.bin'):shutil.copyfile(G/name,JG/name)
    (JG/'search').chmod(0o755)
def freeze():
    clock('stage3_job_freeze_before');books=read(R/'LONGJOB_RESERVATIONS.json')['books'];assert len(books)==4
    materials()
    cases=[]
    for i,(lang,kind) in enumerate([('en','plant'),('en','plant'),('fi','plant'),('fi','plant'),('en','shuffled'),('fi','free')]):
        index=i%2 if i<4 else 0 if i==4 else 1;b=[b for b in books if b['language']==lang][index]
        cases.append(dict(tag=f'fresh_{i}_{lang}_{kind}',language=lang,kind=kind,book=b['id'],source_seed=1298030000000+i,search_seed=1298040000+i))
    names=['tt1298_longjob.py','tt1298_job_common.py','tt1298_job_child.py','tt1298_child.py','tt1298_common.py','tt1298_search.cpp','tq1283_common.py','tq1283_child.py','rx1254_soft.py','nh1266_soft.py']
    pins=[pin(ROOT/'scripts'/name) for name in names]+[pin(JG/name) for name in ('search','lm_en.bin','lm_fi.bin')]
    source_pins=[pin(ROOT/p) for p in ('scripts/tt1298_job_build.py','scripts/tq1283_model.py','results/eyegeom_1279_20261110/EYE_GEOMETRY.json')]+[pin(R/'LONGJOB_RESERVATIONS.json')]+[b['body'] for b in books]
    dump('JOB_PROTOCOL',dict(frozen_utc=utc(),qualified_by=pin(R/'EARLY_EN50_GRADE.json'),rung='50% supplied prefix,511/1027; names unknown',cases=cases,pins=pins,source_pins=source_pins,segment_seconds=1200,case_worker_seconds=50400,workers=2,max_hours=48,model=pin(OLD/'PROTOCOL.json'),source='Unchanged1283 public S3-copy projection, opening tree and two edits; fresh books and source/key seeds.',long_run_form=read(R/'PROTOCOL.json')['long_run_form'],early_stop='First independent complete legal re-encryption certificate; no answer access or accuracy grading by job. Null certificate stops the job as a control failure.',separation='Answers only in ignored generated/tt1298/long_answers; job inputs contain no source seed or answers. Procedural separation, not OS blinding.',rounding='Same original per-message floor(.5*length), totaling511.',interruption_budget='Graceful interrupted work charged by elapsed time; unclean in-flight work charged its full reservation. Interrupted segments may repeat within the remaining14h; completed segments never repeat.',request_after='Completed pilot verdict, null pass and actual180s interrupt/resume test.'))
    subprocess.run(['git','add','--','results/tctime_1298/.gitignore'],check=True)
    checkpoint('freeze resumable synthetic long job before fresh plants')
def generate():
    clock('stage3_fresh_generation_before');protocol=read(R/'JOB_PROTOCOL.json');books=read(R/'LONGJOB_RESERVATIONS.json')['books'];cases=[];receipts=[]
    for p in protocol['pins']+protocol['source_pins']:assert pin(ROOT/p['path'])==p
    subprocess.run(['git','fetch','origin','main'],check=True,timeout=60);latest=audit_external();fresh_check(books,latest)
    snapshot=G/('source_audit_generation_'+latest['revision'][:12]+'.json');write(snapshot,latest)
    dump('LONGJOB_ALIAS_RECHECK',dict(revision=latest['revision'],audit_metadata_files=len(latest['files']),audit_bulk=pin(snapshot),all_four_works_still_disjoint=True,own_reservations_excluded=True,before_fresh_generation=True))
    for s in protocol['cases']:
        b=next(b for b in books if b['id']==s['book']);assert pin(ROOT/b['body']['path'])==b['body'];pt,draws=source((ROOT/b['body']['path']).read_text(),s['source_seed'],s['kind']=='shuffled');law='C0nd' if s['kind']=='free' else 'L1249';key,tries=keygen(s['source_seed']+10**13,29,law=law)
        p=dict(n=29,a=27,readers=readers(29),language=s['language'],ciphertext=encrypt(pt,key,29),crib=[[x if t<len(rr)//2 else None for t,x in enumerate(rr)] for rr in pt]);assert decrypt(p['ciphertext'],key,29)==pt
        ip=JG/'inputs'/(s['tag']+'.json');ap=G/'long_answers'/(s['tag']+'.json');write(ip,p);write(ap,dict(plaintext=pt,key=key,seed=s['source_seed'],book=s['book'],draw_offsets=draws,rejection_attempts=tries,law=law))
        cases.append(dict(tag=s['tag'],kind=s['kind'],language=s['language'],input=str(ip.relative_to(JG)),input_sha256=pin(ip)['sha256'],search_seed=s['search_seed']))
        receipts.append(dict(tag=s['tag'],input=pin(ip),answer_sha256=pin(ap)['sha256'],answer_bytes=pin(ap)['bytes']))
    plan=dict(cases=cases,pins=protocol['pins'],segment_seconds=1200,case_worker_seconds=50400,answers_in_plan=False)
    write(JG/'JOB_PLAN.json',plan);dump('LONGJOB_INPUTS',dict(rows=receipts,plan=pin(JG/'JOB_PLAN.json'),answers_sealed_utc=utc(),answers_not_graded=True))
    clock('stage3_fresh_generation_after');checkpoint('seal four fresh plants and two null inputs for later job')
if __name__=='__main__':globals()[sys.argv[1]]()
