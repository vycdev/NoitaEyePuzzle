"""GO-only frozen fresh practice-puzzle check; never reads Eye ciphertext."""
from rg1346_common import *
import html, signal, urllib.request, urllib.parse

def norm(s):
    return normalize(html.unescape(urllib.parse.unquote(str(s))).replace('_',' '))

def fetch(url,name):
    p=G/'books'/name
    if not p.exists():
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (public prose puzzle research)'})
        p.write_bytes(urllib.request.urlopen(req,timeout=40).read())
    return p,p.read_text(encoding='utf-8-sig')

def extract(raw,pg):
    if pg:
        lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
        assert lo and hi
        return raw[lo.end():hi.start()]
    ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',raw,re.S)]
    return '\n\n'.join(v for v in ps if len(v)>160 and len(v.split())>25)+'\n'

def old_works():
    # Exact source-only receipts. Later named steps reuse1283/1298 source works;
    # their source/input pin chains are retained as metadata, never answer reads.
    sources=['results/tcladder_1283_20261110/SOURCES.json','results/tcladder_1283_20261110/v2/SOURCES.json','results/tctime_1298_20261111/SOURCES.json','results/tctime_1298_20261111/LONGJOB_RESERVATIONS.json','results/midrung_1338_20261116/DEVELOPMENT_SOURCES.json']
    chains=['results/tcchron2_1309_20261111/RESTORE.json','results/jointround_1316_20261111/RESTORE.json','results/movesfirst_1322_20261111/RESTORE.json','results/tctime_1298_20261111/JOB_PROTOCOL.json','results/firstuse_1343_20261116/PINS.json','results/rowsets_1344_20261117/PINS.json','results/bindsets_1345_20261117/PINS.json']
    books={}
    def visit(x):
        if isinstance(x,dict):
            if all(k in x for k in ('id','title','body','url')):books[(x['id'],x['body']['sha256'])]=x
            for v in x.values():visit(v)
        elif isinstance(x,list):
            for v in x:visit(v)
    for path in sources:visit(read(ROOT/path))
    checked=[]
    for i,b in enumerate(books.values()):
        dest=G/'books'/f'prior_{i}.txt';original=ROOT/b['body']['path']
        if original.exists():body=original.read_text();assert hashlib.sha256(body.encode()).hexdigest()==b['body']['sha256']
        elif dest.exists():body=dest.read_text();assert hashlib.sha256(body.encode()).hexdigest()==b['body']['sha256']
        else:
            _,raw=fetch(b['url'],f'prior_raw_{i}.txt');body=extract(raw,b['id'].startswith('PG:'))
            assert hashlib.sha256(body.encode()).hexdigest()==b['body']['sha256'], ('OLD_PUBLIC_BODY_CHANGED',b['id'])
            dest.write_text(body)
        checked.append(dict(id=b['id'],title=b['title'],aliases=b.get('PG_aliases',[]),provider_links=b.get('provider_links',[]),url=b['url'],body_sha256=b['body']['sha256'],normalized_body_sha256=hashlib.sha256(normalize(body).encode()).hexdigest()))
    dump('SOURCE_AUDIT',dict(works=checked,source_metadata=[pin(ROOT/p) for p in sources],reuse_chains=[pin(ROOT/p) for p in chains],steps=[1283,1298,1309,1316,1322,1326,1338,1343,1344,1345],answers_or_job_state_opened=False))
    return checked

def reserve():
    assert read(R/'PILOT.json')['GO']
    clock('stage2_sources_before',solver=True);prior=old_works();books=[];attempts=[]
    ids={b['id'] for b in prior};titles={norm(b['title']) for b in prior};links={norm(v) for b in prior for v in [b['url'],*b['provider_links']]};aliases={v for b in prior for v in b['aliases']};hashes={b['normalized_body_sha256'] for b in prior}
    def accept(b,body):
        assert b['id'] not in ids and norm(b['title']) not in titles
        assert not set(b['PG_aliases'])&aliases and not any(norm(v) in links for v in b['provider_links'])
        h=hashlib.sha256(normalize(body).encode()).hexdigest();assert h not in hashes
        assert len(normalize(body))>=12000
        bp=G/'books'/f'fresh_{b["language"]}{sum(v["language"]==b["language"] for v in books)}.txt';bp.write_text(body)
        b.update(body=pin(bp),normalized_body_sha256=h);books.append(b)
        ids.add(b['id']);titles.add(norm(b['title']));aliases.update(b['PG_aliases']);hashes.add(h)
    queue=['https://fi.wikisource.org/wiki/Luokka:Novellit'];seen=set();candidates=[]
    while queue and len(seen)<8:
        url=queue.pop(0)
        if url in seen:continue
        seen.add(url);_,page=fetch(url,'fi_category_'+hashlib.sha256(url.encode()).hexdigest()[:12]+'.html')
        candidates.extend(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',page) if ':' not in urllib.parse.unquote(v[6:]))
        queue.extend(urllib.parse.urljoin(url,html.unescape(v).split('#')[0]) for v in re.findall(r'href="([^"]+)"',page) if 'pagefrom=' in v)
    candidates=list(dict.fromkeys(candidates));random.Random(1346).shuffle(candidates)
    for title in candidates:
        if sum(b['language']=='fi' for b in books)==2:break
        clock('fi_source_candidate')
        if norm(title) in titles or title=='Etusivu':continue
        try:
            url='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));rp,raw=fetch(url,'fi_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
            body=extract(raw,False);counts=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert counts['ja']>=10 and counts['ja']>3*counts['och']
            aa=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',raw))))
            pp=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',raw) if any(z in v for z in ('gutenberg.org','runeberg.org'))))
            accept(dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',url=url,raw=pin(rp),PG_aliases=aa,provider_links=pp),body)
        except Exception as e:attempts.append(dict(title=title,error=str(e)))
    assert sum(b['language']=='fi' for b in books)==2,'NO_FRESH_FI_SOURCES'
    for bid in range(76500,76800):
        if sum(b['language']=='en' for b in books)==2:break
        clock('en_source_candidate')
        if bid in aliases or 'PG:'+str(bid) in ids:continue
        try:
            url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';rp,raw=fetch(url,f'PG{bid}.txt');head=raw.split('*** START OF')[0]
            assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English'
            title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip()
            assert not re.search('poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\\.',title,re.I)
            mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_meta.html')
            subjects=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)]
            assert any(re.search('fiction|stories',v,re.I) for v in subjects)
            accept(dict(id='PG:'+str(bid),title=title,language='en',url=url,raw=pin(rp),metadata=pin(mp),subjects=subjects,PG_aliases=[bid],provider_links=[]),extract(raw,True))
        except Exception as e:attempts.append(dict(id=bid,error=str(e)))
    assert len(books)==4,'NO_FOUR_FRESH_SOURCES'
    dump('FRESH_SOURCES',dict(books=books,attempts=attempts,alias_scope='ID, normalized title, provider aliases and normalized body SHA256 against every source work in the named source/reuse chains; no author-level independence claim',before_fresh_generation=True))
    clock('stage2_sources_after')

def readability_prepare():
    from collections import Counter
    old=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')
    for row in old['training']:
        bid=row['book'];dest=G/'books'/f'text{bid}.txt';src=ROOT/row['pin']['path']
        if src.exists():dest.write_bytes(src.read_bytes())
        else:
            _,raw=fetch(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',f'readability{bid}.txt')
            body=extract(raw,True);dest.write_text(' '.join(re.sub('[^a-z]+',' ',body.lower()).split()))
        assert pin(dest)['sha256']==row['pin']['sha256']
    ns=globals();ns['_MODEL']=None
    defs(ROOT/'scripts/m74g_1014_v3.py',{'model','features','independent_features'},ns)
    ns['model']();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    return dict(source=pin(ROOT/'scripts/m74g_1014_v3.py'),table=pin(G/'lm27.npy'),english_null=True,rule='unchanged frozen A27v3 accepted_v3, all nine best projected texts')

def freeze():
    assert read(R/'PILOT.json')['GO'];clock('stage2_freeze_before')
    from rg1346_finish import probability
    p=read(R/'PILOT.json')['pooled']['rate'];r80=next(r for r in range(1,10000) if probability(p,r)>=.8)
    remaining=14400-clock('fresh_budget_calculation')-300
    r=max(3,min(r80,int(remaining*2/(5*1200))))
    rr=readability_prepare()
    cases=[dict(tag=f'fresh{i}_{lang}',language=lang,kind='plant',source_seed=1346030000000+i,search_seed=1346040000+100*i,book_index=i%2) for i,lang in enumerate(['en','en','fi','fi'])]
    cases.append(dict(tag='null_en',language='en',kind='null',source_seed=1346030000004,search_seed=1346040400,book_index=0))
    names=['scripts/rg1346_fresh.py','scripts/rg1346_run.py','scripts/rg1346_common.py','scripts/tt1298_search.cpp','scripts/tt1298_child.py','scripts/tq1283_common.py','scripts/tq1283_model.py','scripts/rx1254_soft.py','scripts/nh1266_soft.py']
    dump('FREEZE',dict(utc=utc(),binary=pin(G/'search'),pins=[pin(ROOT/n) for n in names],LM=[pin(G/f'lm_{lang}.{ext}') for lang in ('en','fi') for ext in ('bin','npz')],sources=pin(R/'FRESH_SOURCES.json'),prefix_counts=fraction_counts(7,16),known=449,model='unchanged L1249 p29/A27 nine resets, supplied readers, names and moves unknown',source='unchanged1283 S3-copy source and keys; fresh public books and seeds',cases=cases,R=r,cap_seconds=1200,workers=2,numerical_threads=1,restart_rule='independent fresh preparation with seed search_seed+j, j=0..R-1; no warm starts; stop each case at first independent certificate; retained certificate then objective selection',pass_rule='at least3of4 with legal key, physical exact re-encryption of nine messages, inverse and prefix consistency, >=1007/1027 correct; every residual equivalent because both legal planted and recovered keys re-encrypt the full ciphertext; null has no certificate and accepted_v3=false',null='independent fresh EN draw/legal key; each unknown ciphertext suffix permuted preserving its own multiset, conditioned on no adjacent repeats including prefix boundary',readability=rr,remaining_seconds_at_freeze=remaining,pooled_R80=r80,partial_time_rule='No launch with less than1200+300 seconds left; seal all outputs before grading; only certified or fully R-run cases graded; incomplete cases remain sealed and ungraded in this step',separation='answers in task-owned answers/; inference controller reads only inputs and outputs; procedural separation, no OS blinding claim'))
    subprocess.run(['git','add','--','scripts/rg1346_fresh.py','scripts/rg1346_finish.py'],check=True)
    checkpoint('commit fresh7 sixteenths FREEZE before generation')

def generate():
    f=read(R/'FREEZE.json');assert pin(G/'search')==f['binary']
    for receipt in f['pins']+f['LM']:assert pin(ROOT/receipt['path'])==receipt
    clock('fresh_generation_before');books=read(R/'FRESH_SOURCES.json')['books'];receipts=[]
    for s in f['cases']:
        b=[b for b in books if b['language']==s['language']][s['book_index']]
        assert pin(ROOT/b['body']['path'])==b['body']
        pt,draws=source((ROOT/b['body']['path']).read_text(),s['source_seed']);key,tries=keygen(s['source_seed']+10**13,29)
        ct=encrypt(pt,key,29);assert physical(pt,key,29)==ct and decrypt(ct,key,29)==pt
        p=dict(n=29,a=27,readers=readers(29),language=s['language'],ciphertext=ct,crib=crib(pt,7,16))
        if s['kind']=='null':
            rng=random.Random(s['source_seed']+9*10**12);ct=[row[:] for row in ct]
            for row,k in zip(ct,fraction_counts(7,16)):
                suffix=row[k:];before=collections.Counter(suffix)
                for attempt in range(100000):
                    rng.shuffle(suffix)
                    if suffix[0]!=row[k-1] and all(x!=y for x,y in zip(suffix,suffix[1:])):break
                else:raise RuntimeError('NO_REPEAT_NULL_REJECTION_CAP')
                assert collections.Counter(suffix)==before;row[k:]=suffix
            p['ciphertext']=ct
        ip=G/f"inputs/{s['tag']}.json";ap=G/f"answers/{s['tag']}.json"
        write(ip,p);write(ap,dict(plaintext=pt,key=key,seed=s['source_seed'],draw_offsets=draws,book=b['id'],rejection_attempts=tries))
        receipts.append(dict(tag=s['tag'],input=pin(ip),answer=pin(ap)))
    dump('FRESH_INPUTS',dict(sealed_utc=utc(),rows=receipts,all_answers_sealed_before_solve=True))
    clock('fresh_generation_after');checkpoint('seal fresh inputs and answers before solving')

def solve():
    f=read(R/'FREEZE.json');clock('fresh_search_before');states={s['tag']:dict(spec=s,attempts=0,complete=False,best=None) for s in f['cases']}
    pending=['null_en','fresh0_en','fresh2_fi','fresh1_en','fresh3_fi'];active=[]
    try:
        while active or pending:
            while pending and len(active)<2:
                if 14400-clock('fresh_launch_check',solver=True)<1500:pending=[];break
                tag=pending.pop(0);st=states[tag];j=st['attempts'];st['attempts']+=1;op=G/f'outputs/{tag}_s{j}.json';assert not op.exists()
                fd=op.with_suffix('.log').open('w');start=time.monotonic();env=os.environ.copy();env['TT1298_STARTED_MONO']=str(start)
                c=subprocess.Popen([PY,'-B','scripts/rg1346_run.py','child',str(G/f'inputs/{tag}.json'),str(op),'1200',str(st['spec']['search_seed']+j)],env=env,stdout=fd,stderr=subprocess.STDOUT)
                active.append(dict(c=c,fd=fd,start=start,tag=tag,op=op,seen={}));event('FRESH_CHILDREN',dict(event='launch',pid=c.pid,tag=tag,restart=j))
            for x in list(active):
                c=x['c'];elapsed=time.monotonic()-x['start'];early=None;p=read(G/f"inputs/{x['tag']}.json");native=Path(str(x['op'].with_suffix(''))+'.native_output')
                if c.poll() is None:
                    for path in [native]+sorted(native.parent.glob(native.name+'.at*')):
                        if not path.exists():continue
                        stamp=path.stat().st_mtime_ns
                        if x['seen'].get(str(path))==stamp:continue
                        x['seen'][str(path)]=stamp;out=parse(path)
                        if certificate(p,out['key'],out['plaintext']):early=out;break
                if early is not None:
                    c.send_signal(signal.SIGINT);c.wait(timeout=30);early.update(certificate=True,seconds=elapsed);write(x['op'],early)
                elif c.poll() is None and elapsed>1200:
                    c.send_signal(signal.SIGINT);c.wait(timeout=30)
                if c.poll() is None:continue
                c.wait();x['fd'].close();active.remove(x);assert x['op'].exists()
                event('FRESH_CHILDREN',dict(event='reap',pid=c.pid,tag=x['tag'],returncode=c.returncode,seconds=elapsed))
                out=read(x['op']);cert=certificate(p,out['key'],out['plaintext']);st=states[x['tag']]
                seal=pin(x['op']);event('FRESH_SEALS',dict(tag=x['tag'],output=seal,certificate=cert,proposals=out['proposals']))
                if st['best'] is None or cert or out['objective']>st['best']['objective']:st['best']=dict(output=seal,objective=out['objective'],certificate=cert)
                st['complete']=cert or st['attempts']==f['R']
                if not st['complete']:pending.append(x['tag'])
            if active:time.sleep(5)
    finally:
        for x in active:
            if x['c'].poll() is None:x['c'].send_signal(signal.SIGINT)
            x['c'].wait(timeout=30);x['fd'].close()
    dump('FRESH_SELECTION',dict(sealed_utc=utc(),states=states,all_outputs_sealed_before_any_answer_grade=True))
    clock('fresh_search_after');checkpoint('seal all fresh selections before grading')

def grade_fresh():
    clock('fresh_grade_before');f=read(R/'FREEZE.json');states=read(R/'FRESH_SELECTION.json')['states'];grades=[];null=None
    for tag,st in states.items():
        if not st['complete'] or st['best'] is None:continue
        op=st['best']['output'];assert pin(ROOT/op['path'])==op;out=read(ROOT/op['path']);p=read(G/f'inputs/{tag}.json')
        if st['spec']['kind']=='null':
            readability_prepare();features0=features(out['plaintext']);features1=independent_features(out['plaintext'])
            assert all(abs(features0[k]-features1[k])<1e-7 for k in features0)
            null=dict(tag=tag,certificate=certificate(p,out['key'],out['plaintext']),readability=features0,pass_rule=not certificate(p,out['key'],out['plaintext']) and not features0['accepted_v3'])
        else:
            ans=read(G/f'answers/{tag}.json');g=grade(p,ans,out);g.update(tag=tag,residuals=1027-g['correct'],residuals_equivalent=g['certified'],pass_rule=g['certified'] and g['correct']>=1007);grades.append(g)
    passed=sum(g['pass_rule'] for g in grades);complete=len(grades)==4 and null is not None
    dump('FRESH',dict(graded_utc=utc(),status=('PASS' if passed>=3 and null['pass_rule'] else 'FAIL') if complete else 'PARTIAL_TIME_LIMIT',graded=len(grades),passes=passed,rows=grades,null=null,all_selected_outputs_sealed_before_grading=True,incomplete_cases=[tag for tag,st in states.items() if not st['complete']],tracked_row=bool(complete and passed>=3 and null['pass_rule']),R=f['R']))
    clock('fresh_grade_after');checkpoint('fresh seven sixteenths verdict')

def run():
    assert read(R/'PILOT.json')['GO']
    reserve();freeze();generate();solve();grade_fresh()

if __name__=='__main__':globals()[sys.argv[1]]()
