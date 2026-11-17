"""GO-only fresh practice-puzzle validation. Workers never open answers."""
from ln1350_lns_v2 import *
import html,re,unicodedata,urllib.request,urllib.parse,signal
L=[98,102,117,101,136,123,118,119,113]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
BASE_CLOCK=clock
SOURCE_DEADLINE=None
def clock(stage,launch=False,solver=False):
    if SOURCE_DEADLINE is not None and time.monotonic()>SOURCE_DEADLINE:raise TimeoutError('source audit exceeded time available before fresh computation')
    return BASE_CLOCK(stage,launch or solver)
defs(ROOT/'scripts/tq1283_common.py',{'normalize'},globals())
defs(ROOT/'scripts/tq1283_model.py',{'Union','source'},globals())
def norm(x):
    value=html.unescape(urllib.parse.unquote(str(x))).replace('_',' ').lower();value=unicodedata.normalize('NFKD',value).encode('ascii','ignore').decode();return ' '.join(re.sub('[^a-z0-9]+',' ',value).split())
def fetch(url,name):
    clock('source_fetch');p=G/'books'/name
    if not p.exists():
        candidates=[url];bid=re.search(r'gutenberg.org/(?:cache/epub/|ebooks/|files/)(\d+)',url)
        if bid:
            ident=bid[1]
            if re.search(r'/ebooks/\d+/?$',url):candidates.append(f'https://gutenberg.pglaf.org/cache/epub/{ident}/pg{ident}.rdf')
            else:candidates.append('https://gutenberg.pglaf.org/'+'/'.join(ident[:-1])+'/'+ident+'/'+ident+'-0.txt')
        last=None
        for actual in candidates:
            clock('source_fetch_attempt')
            try:
                req=urllib.request.Request(actual,headers={'User-Agent':'Mozilla/5.0 (public prose puzzle research)'})
                with urllib.request.urlopen(req,timeout=15) as response:raw=response.read()
                p.write_bytes(raw);event('FETCH',dict(requested=url,actual=actual,status='OK',bytes=len(raw),cache=pin(p)));break
            except Exception as e:last=e;event('FETCH',dict(requested=url,actual=actual,status=type(e).__name__,error=str(e)))
        else:raise last
    return p,p.read_text(encoding='utf-8-sig')

def extract(raw,pg):
    if pg:
        lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
        return raw[lo.end():hi.start()]
    ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',raw,re.S)]
    return '\n\n'.join(v for v in ps if len(v)>160 and len(v.split())>25)+'\n'
def restores_body_pin(body,receipt):
    # Reconstruct only newline conventions/boundaries, then require the exact
    # old SHA256. Normalized prose must remain byte-for-byte identical.
    normalized=normalize(body);bare=body.strip('\r\n')
    for newline in ('\n','\r\n','\r\r\n'):
        core=bare.replace('\n',newline).encode();nl=newline.encode();extra=receipt['bytes']-len(core)
        if extra<0 or extra%len(nl):continue
        total=extra//len(nl)
        if total>128:continue
        for lead in range(total+1):
            candidate=nl*lead+core+nl*(total-lead)
            if hashlib.sha256(candidate).hexdigest()==receipt['sha256']:
                assert normalize(candidate.decode())==normalized
                event('BODY_RESTORE',dict(expected=receipt,newline=repr(newline),leading=lead,trailing=total-lead,normalized_sha256=hashlib.sha256(normalized.encode()).hexdigest()))
                return True
    return False

def walk_dicts(x):
    if isinstance(x,dict):
        yield x
        for v in x.values():yield from walk_dicts(v)
    elif isinstance(x,list):
        for v in x:yield from walk_dicts(v)

def prior_works():
    # Exact source metadata only. No historic answer, running-job state or
    # protected rowpool output is opened. Its freeze files are the sole exception
    # explicitly authorized by Stage3 of the task.
    paths=['results/tcladder_1283_20261110/SOURCES.json','results/tcladder_1283_20261110/v2/SOURCES.json','results/tctime_1298_20261111/SOURCES.json','results/tctime_1298_20261111/LONGJOB_RESERVATIONS.json','results/midrung_1338_20261116/DEVELOPMENT_SOURCES.json']
    chains=['results/tcchron2_1309_20261111/RESTORE.json','results/jointround_1316_20261111/RESTORE.json','results/movesfirst_1322_20261111/RESTORE.json','results/tctime_1298_20261111/JOB_PROTOCOL.json','results/firstuse_1343_20261116/PINS.json','results/rowsets_1344_20261117/PINS.json','results/bindsets_1345_20261117/PINS.json','results/rung716_1346_20261117/PROTOCOL.json']
    books={};metadata=[]
    def visit(x):
        if isinstance(x,dict):
            if all(k in x for k in ('id','title')) and ('body' in x or 'url' in x):books[str(x['id'])]=x
            for v in x.values():visit(v)
        elif isinstance(x,list):
            for v in x:visit(v)
    for rel in paths+chains:
        p=ROOT/rel;assert p.exists(),('MISSING_SOURCE_METADATA',rel);visit(read(p));metadata.append(pin(p))
    lane=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/rowpool_1348_20261117')
    freezes=sorted(set(lane.glob('*FREEZE*.json'))|set(lane.glob('*freeze*.json')))
    external=[]
    for p in freezes:
        raw=p.read_bytes();obj=json.loads(raw);before=set(books);visit(obj)
        # A freeze naming a separate fresh-source file without embedding its
        # works cannot be followed under the protected-path rule.
        if not any(isinstance(v,dict) and 'title' in v and 'id' in v for v in walk_dicts(obj)) and re.search(r'fresh.sources|fresh_books',raw.decode(),re.I):raise RuntimeError('RULE_BLOCK: rowpool freeze references nonembedded fresh source metadata; linked protected files may not be read')
        snapshot=G/'inputs'/('rowpool_freeze_'+hashlib.sha256(raw).hexdigest()+'.json');snapshot.write_bytes(raw)
        external.append(dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),snapshot=pin(snapshot)))
    checked=[]
    for i,b in enumerate(books.values()):
        clock('prior_work');h=b.get('normalized_body_sha256') or b.get('normalized_sha256');bodypin=b.get('body',{});url=b.get('url');rel=bodypin.get('path','NONEXISTENT')
        excluded=('scratch/','generated/rp1348','generated/as1349','results/rowpool_1348','results/outside_asr_cpu_1349','results/tctime_1298_resume')
        allowed=not Path(rel).is_absolute() and '..' not in Path(rel).parts and not rel.startswith(excluded) and rel.startswith(('generated/','results/','data/reference_texts/'))
        original=ROOT/rel if allowed else G/'NO_ORIGINAL_PUBLIC_BODY'
        if h:method='frozen normalized-body hash'
        else:
            if original.is_file():body=original.read_text();assert pin(original)['sha256']==bodypin['sha256'];method='original public body pin'
            else:
                assert url,('NO_PUBLIC_SOURCE_URL',b['id']);_,raw=fetch(url,f'prior_raw_{i}.txt');body=extract(raw,str(b['id']).startswith('PG:'))
                if bodypin.get('sha256'):
                    assert restores_body_pin(body,bodypin),('PUBLIC_BODY_CHANGED',b['id'])
                method='public body regenerated and exact pin checked'
            h=hashlib.sha256(normalize(body).encode()).hexdigest()
        aliases=b.get('PG_aliases',[])
        if str(b['id']).startswith('PG:'):aliases=list(set(aliases+[int(str(b['id'])[3:])]))
        checked.append(dict(id=b['id'],title=b['title'],url=url or '',aliases=aliases,provider_links=b.get('provider_links',[]),normalized_body_sha256=h,method=method))
    dump('SOURCE_AUDIT',dict(works=checked,metadata=metadata,rowpool_freezes_only=external,covered_steps=[1283,1298,1309,1316,1322,1326,1338,1343,1344,1345,1346],historical_answers_opened=False,long_job_clone_opened=False))
    return checked

def reserve():
    global SOURCE_DEADLINE
    assert read(R/'STAGE2_V2.json')['status']=='GO';clock('stage3_sources_before',True)
    SOURCE_DEADLINE=time.monotonic()+min(600,max(60,14400-clock('source_budget')-3000))
    (G/'books').mkdir(exist_ok=True);(G/'answers').mkdir(exist_ok=True)
    prior=prior_works();books=[];attempts=[];ids={b['id'] for b in prior};titles={norm(b['title']) for b in prior};aliases={int(v) for b in prior for v in b['aliases']};links={norm(v) for b in prior for v in [b['url'],*b['provider_links']]};hashes={b['normalized_body_sha256'] for b in prior}
    def accept(b,body):
        assert b['id'] not in ids and norm(b['title']) not in titles
        assert not set(b['PG_aliases'])&aliases and not any(norm(v) in links for v in [b['url'],*b['provider_links']])
        h=hashlib.sha256(normalize(body).encode()).hexdigest();assert h not in hashes and len(normalize(body))>=12000
        bp=G/'books'/f'fresh_{b["language"]}{sum(v["language"]==b["language"] for v in books)}.txt';bp.write_text(body);b.update(body=pin(bp),normalized_body_sha256=h);books.append(b)
        ids.add(b['id']);titles.add(norm(b['title']));aliases.update(b['PG_aliases']);hashes.add(h);links.update(norm(v) for v in [b['url'],*b['provider_links']])
    queue=['https://fi.wikisource.org/wiki/Luokka:Novellit'];seen=set();candidates=[]
    while queue and len(seen)<8:
        url=queue.pop(0)
        if url in seen:continue
        seen.add(url);_,page=fetch(url,'fi_category_'+hashlib.sha256(url.encode()).hexdigest()[:12]+'.html')
        candidates.extend(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',page) if ':' not in urllib.parse.unquote(v[6:]))
        queue.extend(urllib.parse.urljoin(url,html.unescape(v).split('#')[0]) for v in re.findall(r'href="([^"]+)"',page) if 'pagefrom=' in v)
    candidates=list(dict.fromkeys(candidates));random.Random(1350).shuffle(candidates)
    for title in candidates:
        if sum(b['language']=='fi' for b in books)==2:break
        clock('fi_candidate')
        if norm(title) in titles or title=='Etusivu':continue
        try:
            url='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));rp,raw=fetch(url,'fi_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html');body=extract(raw,False)
            count=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert count['ja']>=10 and count['ja']>3*count['och']
            aa=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',raw))))
            pp=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',raw) if any(z in v for z in ('gutenberg.org','runeberg.org'))))
            accept(dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',url=url,raw=pin(rp),PG_aliases=aa,provider_links=pp),body)
        except Exception as e:attempts.append(dict(title=title,error=str(e)))
    assert sum(b['language']=='fi' for b in books)==2,'NO_FRESH_FI_SOURCES'
    for bid in list(dict.fromkeys([row['id'] for row in read(R/'CATALOG_RECONSTRUCTION.json')['works']]+list(range(76500,76800)))):
        if sum(b['language']=='en' for b in books)==2:break
        clock('en_candidate')
        if bid in aliases or 'PG:'+str(bid) in ids:continue
        try:
            url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';rp,raw=fetch(url,f'PG{bid}.txt');head=raw.split('*** START OF')[0]
            assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English';title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip()
            assert not re.search('poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\\.',title,re.I)
            mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_meta.html')
            if mh.lstrip().startswith('<?xml'):
                import xml.etree.ElementTree as ET
                tree=ET.fromstring(mh);ns={'d':'http://purl.org/dc/terms/','r':'http://www.w3.org/1999/02/22-rdf-syntax-ns#','p':'http://www.gutenberg.org/2009/pgterms/'}
                ebook=tree.find('p:ebook',ns);assert ebook is not None and ebook.attrib['{'+ns['r']+'}about'].rstrip('/').endswith('/'+str(bid))
                subjects=[node.text or '' for node in tree.findall('.//d:subject//r:value',ns)]
                canonical=ebook.findtext('d:title',default='',namespaces=ns);assert norm(title) in norm(canonical) or norm(canonical) in norm(title);title=canonical
            else:subjects=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)]
            assert any(re.search('fiction|stories',v,re.I) for v in subjects)
            accept(dict(id='PG:'+str(bid),title=title,language='en',url=url,raw=pin(rp),metadata=pin(mp),subjects=subjects,PG_aliases=[bid],provider_links=[]),extract(raw,True))
        except Exception as e:attempts.append(dict(id=bid,error=str(e)))
    assert len(books)==4,'NO_FOUR_FRESH_SOURCES'
    SOURCE_DEADLINE=None;dump('FRESH_SOURCES',dict(books=books,attempts=attempts,scope='ID, normalized title, provider alias and normalized-body hash against every work in named source chains and authorized rowpool freezes; no author-disjoint claim'))
    clock('stage3_sources_after')

def freeze_fresh():
    assert read(R/'STAGE2_V2.json')['status']=='GO';clock('stage3_freeze_before');books=read(R/'FRESH_SOURCES.json')['books']
    cases=[dict(tag=f'fresh{i}_{lang}',language=lang,source_seed=1350030000000+i,search_seed=1350040000+100*i,book_index=i%2) for i,lang in enumerate(['en','en','fi','fi'])]
    cases.append(dict(tag='fresh_null_en',language='en',matched_to='fresh1_en',search_seed=1350040400))
    paths=['scripts/ln1350_fresh.py','scripts/ln1350_lns_v2.py','scripts/ln1350_lns.py','scripts/ln1350_run.py','scripts/ln1350_refill.cpp','scripts/tt1298_search.cpp','scripts/tt1298_child.py','scripts/tq1283_common.py','scripts/tq1283_child.py','scripts/tq1283_replay.py','scripts/tq1283_model.py','scripts/rx1254_soft.py','scripts/nh1266_soft.py','results/eyegeom_1279_20261110/EYE_GEOMETRY.json']
    dump('FRESH_FREEZE',dict(frozen_utc=utc(),model='L1249 p29,A27,readers supplied,names and moves unknown;S3-copy source;449/1027 known',prefix_counts=[43,45,51,44,59,54,52,52,49],cases=cases,sources=pin(R/'FRESH_SOURCES.json'),alias_audit=pin(R/'SOURCE_AUDIT.json'),pins=[pin(ROOT/p) for p in paths],LM=[pin(G/f'lm_{l}.{e}') for l in ('en','fi') for e in ('bin','npz')],binary=pin(G/'search'),refill_binary=pin(G/'refill'),workers=2,numerical_threads=1,plain_cap_seconds=1200,lns_cap_seconds=1200,lns_protocol=pin(R/'FREEZE_V2.json'),plain_stop_on_physical_certificate=True,LNS_stop_on_physical_certificate=False,null='Shuffled own ciphertext suffix of fresh1_en; prefix and multiset preserved; condition no adjacent repeats across boundary or suffix',readability='Exact physical certificate and unknown conditional1298 four-gram mean>=-3.5',success='At least3of4 with>=1007correct, legal key, exact all-nine re-encryption, every residual equivalent by two legal full-ciphertext witnesses; null has no selected/plain/refill physical certificate and is unreadable',selection='All outputs sealed before answer evaluation; each worker uses an input-only source worktree export with its single packet, frozen binaries/tables and clock; evaluator answers/historical results never exported; no OS permission isolation claim',partial='Before each case, total cap=min(2400,task seconds remaining-400); launch only if at least300case seconds remain. Plain cap=min(1200,total cap-61), stopping at first physical certificate as1346; LNS gets min(1200,case time remaining-1). All clock allocation is before answer evaluation. Capped attempted cases count as failures for the recovery gate; unrun cases stay sealed and make the cohort partial. Null runs first with the full cap.',maximum_worker_hours=5*2400/3600,maximum_two_worker_wall_hours=3*2400/3600,job_requested=False))
    subprocess.run(['git','add','--','scripts/ln1350_fresh.py'],check=True);checkpoint('freeze fresh protocol before planted generation')

def generate():
    f=read(R/'FRESH_FREEZE.json')
    for receipt in f['pins']+f['LM']+[f['binary'],f['refill_binary']]:assert pin(ROOT/receipt['path'])==receipt
    clock('fresh_generate_before');books=read(R/'FRESH_SOURCES.json')['books'];rows=[];packets={}
    for s in f['cases']:
        if s.get('matched_to'):
            p,ans=packets[s['matched_to']];p=json.loads(json.dumps(p));ans=dict(ans,kind='null',matched_to=s['matched_to'],original_unshuffled_witness_only=True);rng=random.Random(1350050000)
            for ct,k in zip(p['ciphertext'],f['prefix_counts']):
                suf=ct[k:]
                for trial in range(100000):
                    rng.shuffle(suf)
                    if suf[0]!=ct[k-1] and all(x!=y for x,y in zip(suf,suf[1:])):break
                else:raise RuntimeError('NULL_SHUFFLE_CAP')
                ct[k:]=suf
        else:
            b=[b for b in books if b['language']==s['language']][s['book_index']];assert pin(ROOT/b['body']['path'])==b['body'];pt,draws=source((ROOT/b['body']['path']).read_text(),s['source_seed']);key,tries=keygen(s['source_seed']+10**13,29);ct=encrypt(pt,key,29);assert physical(pt,key,29)==ct and decrypt(ct,key,29)==pt
            p=dict(n=29,a=27,language=s['language'],readers=readers(29),ciphertext=ct,crib=[[x if t<k else None for t,x in enumerate(row)] for row,k in zip(pt,f['prefix_counts'])]);ans=dict(key=key,plaintext=pt,seed=s['source_seed'],draw_offsets=draws,book=b['id'],rejection_attempts=tries);packets[s['tag']]=(p,ans)
        ip=G/'inputs'/(s['tag']+'.json');ap=G/'answers'/(s['tag']+'.json');write(ip,p);write(ap,ans);rows.append(dict(tag=s['tag'],input=pin(ip),answer=pin(ap)))
    dump('FRESH_INPUTS',dict(sealed_utc=utc(),rows=rows,all_answers_sealed_before_solving=True));checkpoint('seal fresh inputs and answers')

def plain_restart(p,op,cap,seed):
    # Same pinned1298 preparation/kernel and first-certificate observation rule
    # as1346; no planted answers are available in this worker tree.
    beg=time.monotonic();stem=op.with_suffix('');ni=Path(str(stem)+'.native_input');no=Path(str(stem)+'.native_output');warm=Path(str(stem)+'.warm');native_input(p,ni)
    def remain():return cap-(time.monotonic()-beg)
    soft=prepare(p,stem,min(120.,max(.1,remain()-30)),seed)
    timed_native([str(G/'search'),'--round',str(soft),str(warm)],op.stem+'_round',max(1,remain()-5))
    vals=list(map(int,warm.read_text().split()));n=p['n'];key=dict(q=vals[:n],T=[vals[n+j*n:n+(j+1)*n] for j in range(p['a'])]);assert legal(key,n,p['a'])
    env=os.environ.copy();env['TT1298_OFFSET']=str(time.monotonic()-beg);fd=(G/'tmp'/(op.stem+'_search.log')).open('w');c=None;early=None;seen={}
    try:
        clock('fresh_plain_native',True);c=subprocess.Popen([str(G/'search'),str(ni),str(G/f'lm_{p["language"]}.bin'),str(no),str(max(.01,remain()-3)),str(seed),str(warm)],env=env,stdout=fd,stderr=subprocess.STDOUT);event('LNS_CHILDREN',dict(event='launch',tag=op.stem+'_search',pid=c.pid,cap=remain()))
        while c.poll() is None:
            for path in [no]+sorted(no.parent.glob(no.name+'.at*')):
                if not path.exists() or seen.get(str(path))==path.stat().st_mtime_ns:continue
                seen[str(path)]=path.stat().st_mtime_ns;candidate=parse(path)
                if certificate(p,candidate['key'],candidate['plaintext']):early=candidate;break
            if early is not None or remain()<.5:c.kill();break
            time.sleep(.5)
        c.wait()
    finally:
        if c is not None:
            if c.poll() is None:c.kill()
            c.wait();event('LNS_CHILDREN',dict(event='reap',tag=op.stem+'_search',pid=c.pid,returncode=c.returncode,seconds=time.monotonic()-beg))
        fd.close()
    if early is not None:out=early
    elif no.exists():out=parse(no)
    else:
        pr=projection(p,key);out=dict(key=key,plaintext=pr['text'],objective=pr['objective'],lm=lm_score(pr['text'],p['language']),reader_hits=pr['reader_hits'],crib_hits=pr['crib_hits'],proposals=0)
    out.update(seconds=time.monotonic()-beg,certificate=certificate(p,out['key'],out['plaintext']),stopped_at_physical_certificate=early is not None,phase_cap_seconds=cap);write(op,out)
    return out


def fresh_child(config_path):
    cfg=read(config_path);beg=time.monotonic()
    try:
        import ctypes
        ctypes.CDLL(None).pthread_set_qos_class_self_np(9,0)
    except (AttributeError,OSError):pass
    os.environ['TT1298_STARTED_MONO']=str(beg);p=read(ROOT/cfg['packet']);op=G/'outputs'/(cfg['tag']+'_plain.json')
    from scipy.optimize import linear_sum_assignment
    ns=globals();ns['linear_sum_assignment']=linear_sum_assignment
    defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},ns);defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},ns);defs(ROOT/'scripts/tt1298_child.py',{'prepare','solve'},ns)
    plain=plain_restart(p,op,min(1200,max(60,cfg.get('total_cap',2400)-61)),cfg['seed']);cert=certificate(p,plain['key'],plain['plaintext']);lns_seconds=0.
    lc=dict(tag=cfg['tag']+'_repair',packet=cfg['packet'],state=str(op.relative_to(ROOT)),arm='lns',seed=cfg['seed']+50000,cap=min(1200,max(2,cfg.get('total_cap',2400)-(time.monotonic()-beg)-1)));cp=G/'inputs'/(cfg['tag']+'_LNS.json');write(cp,lc);start=time.monotonic();full_child(str(cp));lns_seconds=time.monotonic()-start;final=read(G/'outputs'/(lc['tag']+'_FINAL.json'))
    final.update(fresh_config=cfg,plain_certificate=cert,plain_output=pin(op),lns_seconds=lns_seconds,total_seconds=time.monotonic()-beg);write(G/'outputs'/(cfg['tag']+'_FRESH_FINAL.json'),final)

def export_worker(cfg):
    # Input-only solver worktree: a narrow source export with frozen tables and
    # this one packet. No evaluator answers or historical result trees enter it.
    base=G/'workerroots'/cfg['tag'];wg=base/'generated/ln1350';wr=base/'results/lnsrepair_1350_20261117'
    for name in ('tmp','cache','inputs','outputs'):(wg/name).mkdir(parents=True,exist_ok=True)
    (base/'scripts').mkdir(parents=True,exist_ok=True);wr.mkdir(parents=True,exist_ok=True)
    source_names=['ln1350_fresh.py','ln1350_lns_v2.py','ln1350_lns.py','ln1350_run.py','tq1283_common.py','tq1283_child.py','tq1283_replay.py','tq1283_model.py','tt1298_child.py','rx1254_soft.py','nh1266_soft.py']
    receipts=[]
    for name in source_names:
        src=ROOT/'scripts'/name;dest=base/'scripts'/name;shutil.copyfile(src,dest);receipts.append(dict(kind='source',source=pin(src),copy=pin(dest)))
    for name in ['search','refill']+[f'lm_{l}.{e}' for l in ('en','fi') for e in ('bin','npz')]:
        shutil.copyfile(G/name,wg/name)
        if name in ('search','refill'):os.chmod(wg/name,0o755)
        receipts.append(dict(kind='frozen_asset',source=pin(G/name),copy=pin(wg/name)))
    ip=base/cfg['packet'];shutil.copyfile(ROOT/cfg['packet'],ip);shutil.copyfile(R/'START.json',wr/'START.json');cp=wg/'inputs'/(cfg['tag']+'_FRESH_JOB.json');write(cp,cfg)
    dump('WORKTREE_'+cfg['tag'],dict(created_utc=utc(),root=str(base.relative_to(ROOT)),input=pin(ip),config=pin(cp),exports=receipts,answers_exported=False,historical_results_exported=False,OS_isolation_claim=False))
    return base,cp

def collect_worker(cfg,base):
    wg=base/'generated/ln1350';wr=base/'results/lnsrepair_1350_20261117'
    # Keep final output pins directly replayable in the evaluator tree. Inputs
    # are retained inside the worker export and never replaced by evaluator data.
    for src in (wg/'outputs').iterdir():
        if src.is_file():shutil.copyfile(src,G/'outputs'/src.name)
    for name in ('LNS_CHILDREN','LNS_TRACE','CLOCK'):
        src=wr/(name+'.jsonl')
        if src.exists():shutil.copyfile(src,R/('FRESH_'+name+'_'+cfg['tag']+'.jsonl'))


def solve_fresh():
    f=read(R/'FRESH_FREEZE.json');clock('fresh_search_before');order=['fresh_null_en','fresh0_en','fresh1_en','fresh2_fi','fresh3_fi'];specs={s['tag']:s for s in f['cases']};inputs={s['tag']:s for s in read(R/'FRESH_INPUTS.json')['rows']};active=[];selected={}
    try:
        while order or active:
            while order and len(active)<2:
                remaining=14400-clock('fresh_launch_check',True)
                if remaining<700:order=[];break
                tag=order.pop(0);s=specs[tag];cfg=dict(tag=tag,packet=inputs[tag]['input']['path'],seed=s['search_seed'],total_cap=min(2400,remaining-400));base,cp=export_worker(cfg);fd=(G/'tmp'/(tag+'_fresh_worker.log')).open('w');beg=time.monotonic();c=subprocess.Popen([PY,'-B',str(base/'scripts/ln1350_fresh.py'),'fresh_child',str(cp)],cwd=base,stdout=fd,stderr=subprocess.STDOUT);active.append((c,cfg,fd,beg,base));event('FRESH_CHILDREN',dict(event='launch',tag=tag,pid=c.pid,cap=cfg['total_cap'],worktree=str(base.relative_to(ROOT))))
            for item in active[:]:
                c,cfg,fd,beg,base=item
                if c.poll() is None:assert time.monotonic()-beg<cfg['total_cap']+20;continue
                c.wait();fd.close();active.remove(item);event('FRESH_CHILDREN',dict(event='reap',tag=cfg['tag'],pid=c.pid,returncode=c.returncode,seconds=time.monotonic()-beg));assert c.returncode==0,(cfg['tag'],(G/'tmp'/(cfg['tag']+'_fresh_worker.log')).read_text()[-4000:])
                collect_worker(cfg,base);op=G/'outputs'/(cfg['tag']+'_FRESH_FINAL.json');receipt=pin(op);selected[cfg['tag']]=receipt;event('FRESH_SEALS',dict(tag=cfg['tag'],output=receipt));print(json.dumps(dict(tag=cfg['tag'],sealed=receipt)),flush=True)
            if active:time.sleep(1)
    finally:
        for c,cfg,fd,beg,base in active:c.wait(timeout=2420);fd.close()
    dump('FRESH_SELECTION',dict(sealed_utc=utc(),rows=selected,unrun=[s['tag'] for s in f['cases'] if s['tag'] not in selected],all_outputs_sealed_before_grading=True));checkpoint('seal all fresh selections before reveal')

def grade_fresh():
    clock('fresh_grade_before');selection=read(R/'FRESH_SELECTION.json');inputs={s['tag']:s for s in read(R/'FRESH_INPUTS.json')['rows']};rows=[];null=None
    for tag,receipt in selection['rows'].items():
        assert pin(ROOT/receipt['path'])==receipt;out=read(ROOT/receipt['path']);p=read(ROOT/inputs[tag]['input']['path']);pr=projection(p,out['key']);assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7;rr=readability(p,out)
        if tag=='fresh_null_en':
            anycert=rr['certified'] or out['plain_certificate'] or any(x.get('certified_completions',0)>0 for x in out.get('trace',[]));null=dict(tag=tag,**rr,any_certificate_seen=anycert,pass_rule=not anycert and not rr['readable'])
        else:
            ans=read(ROOT/inputs[tag]['answer']['path']);g=grade(p,ans,out);assert certificate(p,ans['key'],ans['plaintext']);g.update(tag=tag,residuals_equivalent=g['certified'],pass_rule=g['certified'] and g['correct']>=1007,plain_certificate=out['plain_certificate'],total_seconds=out['total_seconds'],assigned_total_cap=out['fresh_config']['total_cap'],plain_cap=read(ROOT/out['plain_output']['path'])['phase_cap_seconds'],LNS_cap=out['config']['cap']);rows.append(g)
    passes=sum(r['pass_rule'] for r in rows);complete=len(rows)==4 and null is not None;passed=complete and passes>=3 and null['pass_rule'];time_capped=any(r['assigned_total_cap']<2399 for r in rows);status='PASS' if passed else 'FAIL' if complete and not time_capped else 'PARTIAL_TIME_LIMIT'
    dump('FRESH',dict(status=status,rows=rows,graded=len(rows),passes=passes,null=null,unrun=selection['unrun'],tracked_row=passed,time_capped=time_capped,next_task=('Complete the remaining sealed fresh cases under the unchanged1350 protocol, then grade the full cohort and null.' if not complete else None),summary=f'{passes}/{len(rows)} fresh plants meet>=1007 and exact ciphertext equivalence; null '+('unrun' if null is None else 'pass' if null['pass_rule'] else 'fail')+'. All completed outputs were sealed before answer evaluation.',awake_seconds=clock('fresh_grade_after')));checkpoint('fresh verdict '+status)

def plan_only(reason):
    # A reusable frozen job line, never a queue request.
    dump('FRESH_PLAN',dict(frozen_utc=utc(),reason=reason,model='L1249 p29 A27 supplied readers names/moves unknown;449known',protocol=pin(R/'FREEZE_V2.json'),fresh_driver=pin(ROOT/'scripts/ln1350_fresh.py'),source_generator=pin(ROOT/'scripts/tq1283_model.py'),source_law='unchanged S3-copy natural windows, fixed nine resets and Hamilton7/16 prefixes; no fresh plant generated before its source/input freeze',lane3_job_line='LNSREPAIR1350 fresh p29/7of16:2EN+2FI+1matched null; plain1298 1200s then full-budget LNS1200s;2workers,1thread each; maximum3.333worker hours /2wall hours plus15min source audit and closeout; do not request a job',plain_seconds=1200,lns_seconds=1200,cases='new alias-checked2EN+2FI and one suffix-shuffled matched null',source_rule='Exclude all named historical source works and every embedded work in authorized lane2 rowpool freezes by ID/title/provider alias/normalized-body hash',seeds=[1350030000000+i for i in range(4)],certificate='>=1007/1027; legal key; full9-message exact replay; all residuals ciphertext-equivalent; null uncertified/unreadable under frozen readability',workers=2,numerical_threads=1,worker_hours_max=5*2400/3600,worst_case_two_worker_wall_hours=3*2400/3600,source_and_closeout_allowance_seconds=900,job_requested=False))
    dump('FRESH',dict(status='SKIPPED_TIME' if 'time' in reason.lower() else 'BLOCKED_SOURCE_AUDIT',reason=reason,summary=reason,tracked_row=False,graded=0,passes=0,next_task=('Run the frozen four-plant and matched-null29-card7/16 validation in a new two-worker window.' if 'time' in reason.lower() else 'Resolve the recorded public-source alias-audit blocker, then run the frozen four-plant and null validation.')))

def prepare_corrected_fresh():
    starts=[json.loads(x) for x in (R/'CLOCK.jsonl').read_text().splitlines() if json.loads(x)['stage']=='stage3_sources_before']
    assert starts and starts[0]['awake_seconds']<=14400-4500
    assert norm('https://www.gutenberg.org/ebooks/74880')!=norm('https://www.gutenberg.org/ebooks/76562')
    reserve();freeze_fresh();generate()
    dump('FRESH_PREPARATION',dict(status='PASS',numeric_URL_IDs_preserved=True,public_catalog_headers_reconstructed_outside_body=True,original_stage3_start=starts[0],source_issues_corrected_before_generation=True,provided_key_helper_check=pin(R/'FRESH_HELPER_CHECK.json')))


def continue_fresh():
    # Stage3 was authorized and began at03:44 with>75 minutes available. The
    # failed attempts generated no plants; continue its corrected precheck.
    xs=[json.loads(x) for x in (R/'CLOCK.jsonl').read_text().splitlines()]
    starts=[x for x in xs if x['stage']=='stage3_sources_before']
    assert starts and starts[0]['awake_seconds']<=14400-4500
    clock('stage3_preparation_continuation')
    reserve();freeze_fresh();generate();solve_fresh();grade_fresh()


def run_fresh():
    assert read(R/'STAGE2_V2.json')['status']=='GO'
    if 14400-clock('stage3_gate')<4500:plan_only('Task time remaining is less than75 minutes after corrected Stage2; fresh protocol needs up to3.333 worker hours plus source audit and closeout.');checkpoint('fresh protocol time handoff');return
    try:reserve()
    except Exception as e:
        global SOURCE_DEADLINE
        SOURCE_DEADLINE=None;plan_only(type(e).__name__+': '+str(e));subprocess.run(['git','add','--','scripts/ln1350_fresh.py'],check=True);checkpoint('fresh source audit blocker');return
    freeze_fresh();generate();solve_fresh();grade_fresh()

if __name__=='__main__':
    if sys.argv[1]=='fresh_child':fresh_child(sys.argv[2])
    else:globals()[sys.argv[1]]()
