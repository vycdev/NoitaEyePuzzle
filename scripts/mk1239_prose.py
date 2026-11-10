"""Prospective correction of one poetry source; preserve all earlier outputs."""
from mk1239_campaign import *
from mk1239_stage0 import fetch
def segments(text,body,english=True):
    out=[];cursor=0
    paras=re.split(r'\n\s*\n',text) if english else re.findall(r'<p\b[^>]*>(.*?)</p>',text,re.S)
    for para in paras:
        if not english:para=html.unescape(re.sub('<[^>]*>',' ',para))
        clean=norm(para)
        if len(clean)<200:continue
        at=body.find(clean,cursor)
        if at<0:at=body.find(clean)
        if at<0:continue
        cursor=at+len(clean)
        if at<len(body)*.05 or at>len(body)*.95:continue
        if english:
            lines=[s.strip() for s in para.splitlines() if s.strip()]
            if sum(len(s)>=60 for s in lines)/max(1,len(lines))<.45:continue
            if sum(c.isdigit() for c in para)>.03*len(para):continue
            if len(re.findall(r'\b(?:the|and|of|to|in|he|she|it)\b',para.lower()))<3:continue
            if not re.search('[.!?]',para):continue
        out.append(dict(start=at,end=at+len(clean)))
    return out
def prepare():
    setup();clock('prose_source_correction');old=read(R/'SOURCES1239.json');reserved=read(R/'RESERVED_SET1239.json');ids=set(reserved['tokens']);titles=set(reserved['titles']);files=[]
    def walk(x,key=''):
        if isinstance(x,dict):
            for k,v in x.items():walk(v,k)
        elif isinstance(x,list):
            for v in x:walk(v,key)
        elif type(x)==int and 0<x<100000:ids.add('PG:'+str(x))
        elif isinstance(x,str):
            if 'title' in key.lower():titles.add(norm(x))
            for m in re.finditer(r'(?:PG[: ]?|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,6})(?!\d)',x,re.I):ids.add('PG:'+str(int(m[1])))
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    for p in subprocess.check_output(['git','ls-tree','-r','--name-only',head],text=True).splitlines():
        if 'RESERVATIONS' not in Path(p).name.upper():continue
        raw=subprocess.check_output(['git','show',head+':'+p]);files.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
        try:walk(json.loads(raw))
        except ValueError:pass
    books=[b for b in old['books'] if not (b['role']=='gate' and b['language']=='EN')];attempts=[]
    for n in range(74873,75500):
        if sum(b['role']=='gate' and b['language']=='EN' for b in books)==2:break
        if 'PG:'+str(n) in ids:continue
        try:
            url=f'https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt';raw=G/'books'/('PROSE_PG_'+str(n)+'.raw.txt');s=fetch(url,raw);a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z;h=s[:a.start()];title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()=='English';assert norm(title) not in titles;assert not re.search('poem|poetry|verse|slang|dictionary|catalog|drama|plays|encyclop',title,re.I)
            text=s[a.end():z.start()];body=norm(text);assert len(body)>50000;ss=segments(text,body);assert len(ss)>=50
            bp=G/'books'/('PROSE_PG_'+str(n)+'.body.txt');sp=G/'books'/('PROSE_PG_'+str(n)+'.segments.json');bp.write_text(body);write(sp,ss);books.append(dict(book='PG:'+str(n),title=title,language='EN',role='gate',url=url,raw=pin(raw),body=pin(bp),segments=pin(sp),prose_segments=len(ss),genre_validation='Long wrapped prose paragraphs, sentence punctuation, common prose words, digit threshold, no poetry/reference title; source excerpts inspected before plants.'))
            print('PROSE_SOURCE',n,title,'paragraphs',len(ss),'EXCERPT',body[ss[len(ss)//2]['start']:ss[len(ss)//2]['start']+500],flush=True)
        except Exception as e:attempts.append(dict(book='PG:'+str(n),error=repr(e)))
    assert len(books)==8
    for b in books:
        if b['role']=='gate' and b['language']=='FI':
            htmltext=read(ROOT/b['raw']['path'])['parse']['text']['*'];body=(ROOT/b['body']['path']).read_text();ss=segments(htmltext,body,False);assert len(ss)>=5,(b['book'],len(ss));sp=G/'books'/('PROSE_FI_'+hashlib.sha256(b['book'].encode()).hexdigest()[:12]+'.segments.json');write(sp,ss);b['segments']=pin(sp);b['prose_segments']=len(ss)
    dump('SOURCES_PROSE1239',dict(utc=utc(),books=books,attempts=attempts,correction='PG74872Shells byEllaWheelerWilcox is poetry. All earlier source/gate/Eye receipts remain unchanged. Replace both English gate sources with explicitly validated prose paragraphs. Finnish source works remain the same, now restricted to long paragraph interiors.',old=pin(R/'SOURCES1239.json')))
    dump('RESERVATIONS_PROSE1239',dict(utc=utc(),through_commit=head,metadata_files=files,books=books,seeds=[1239007300000,1239007999999],before_new_plants=True,source=pin(R/'SOURCES_PROSE1239.json')))
    dump('GENRE_CORRECTION1239',dict(utc=utc(),mistake='Title-only genre filtering admitted the poetry book Shells(PG74872).',original_case1_in_each_gate='Exact recovery remains true; this case is not a prose case. The other3cases were prose and exact. No original result or output is overwritten.',old_Eye_calls='Already completed exactly once after the owner recovery threshold passed. They are preserved and never rerun. Fresh complete prose revalidation uses the identical solver/key ranges; no post-Eye algorithm or key-set tuning.',stopped_tail='Round0complete; round1interrupted after source discovery, its queued synthetic children joined and exited. Round1had no answer reveal, gate promotion or Eye call. Preserve the unsealed outputs; complete it with fresh prospective prose cases.',remedy='Freeze and push14new four-plant balanced prose gates (12initial+tail0+tail1), with fresh keys/windows and8matchedcontrols each, seal all outputs before grading. Only tail1gets a new conditional Eye call. Further variants start at2 with this source protocol.'))
    checkpoint('reserve inspected prose sources and document poetry-source correction')
@lru_cache(None)
def prose_books(lang):
    return [(b,(ROOT/b['body']['path']).read_text(),read(ROOT/b['segments']['path'])) for b in read(R/'SOURCES_PROSE1239.json')['books'] if b['role']=='gate' and b['language']==lang]
def natural_prose(role,lang,seed,book_index=None):
    if role!='gate':return natural(role,lang,seed,book_index)
    rng=random.Random(str(seed)+':paragraph-prose');data=prose_books(lang);out=[];prov=[]
    for n in L:
        b,s,ss=data[book_index%len(data)] if book_index is not None else rng.choice(data);seg=rng.choice([x for x in ss if x['end']-x['start']>=n+20]);off=rng.randrange(seg['start']+10,seg['end']-n+1);out.append([ABC.index(c) for c in s[off:off+n]]);prov.append(dict(book=b['book'],offset=off,paragraph=seg))
    return out,prov
def freeze():
    setup();pushed('RESERVATIONS_PROSE1239');ds=[dict(d,cap_seconds=2700) for d in read(R/'MARATHON1239.json')['designs']]
    for r in (0,1):ds.append(read(R/('TAIL_FREEZE1239_'+str(r)+'.json'))['design'])
    dump('PROSE_RECOVERY_FREEZE1239',dict(utc=utc(),designs=ds,source=pin(R/'SOURCES_PROSE1239.json'),code=pin(Path(__file__)),solver_unchanged=pin(G/'decoder'),rules='Fresh2EN+2FIparagraph-interior prose packets, same complete key ranges and perdesigncaps as the already frozen searches. Same4legalrandom+4protectedshufflecontrols. Minimum-key selection; at least3/4>=98%with full legal reencryption/equivalence, no readable matchednull. All168outputs sealed and pushed before answers reopened. No source/cipher/solver fitting to Eye or prior answers.',seed=1239007300000,old_Eye_policy='Never rerun12initialorround0Eye. Onlyround1gets its first Eye+4parents+4legalcontrasts if its new prose gate passes.',workers=2));checkpoint('freeze fresh balanced prose revalidation before new plants')
def gates():
    from mk1239_tail import batch
    import mk1239_common as C
    setup();pushed('PROSE_RECOVERY_FREEZE1239');defs('scripts/m111_1233_bridge_admission.py',{'shuffle'});spec=read(R/'PROSE_RECOVERY_FREEZE1239.json');jobs=[];rows=[]
    for d in spec['designs']:
        for j in range(4):
            seed=spec['seed']+d['index']*10000+j*100;label='prose_'+d['name']+'_gate'+str(j);p,prov=natural_prose('gate','EN' if j<2 else 'FI',seed,j%2);key=random.Random(str(seed)+':hidden-key').randrange(d['count']);sig=sigma(d,key);ct=encode(d,sig,p);write(G/'answers'/(label+'.json'),dict(plaintext=p,key=key,ct=ct,source=prov));jobs.append((d,label,ct));rows.append(dict(name=d['name'],kind='plant',case=j,label=label))
            q=noise(d,str(seed)+':prose-wrong');label='prose_'+d['name']+'_wrong'+str(j);jobs.append((d,label,q['ct']));rows.append(dict(name=d['name'],kind='legal_wrong_key',case=j,label=label));nc,cert=C.shuffle(q['ct'],str(seed)+':prose-shuffle');label='prose_'+d['name']+'_null'+str(j);jobs.append((d,label,nc));rows.append(dict(name=d['name'],kind='protected_shuffle',case=j,label=label,certificate=cert))
    from concurrent.futures import ThreadPoolExecutor
    from mk1239_tail import tail_scan
    with ThreadPoolExecutor(max_workers=2) as pool:
        fs=[pool.submit(tail_scan,d,ct,label) for d,label,ct in jobs];metas=[f.result() for f in fs]
    for r,m in zip(rows,metas):r['scan']=m
    dump('PROSE_SEAL1239',dict(utc=utc(),rows=rows,answers_reopened=False));checkpoint('seal all168fresh prose gate and control outputs before grading')
def grade():
    setup();pushed('PROSE_SEAL1239');spec=read(R/'PROSE_RECOVERY_FREEZE1239.json');seal=read(R/'PROSE_SEAL1239.json');C=scorer();rows=[]
    for d in spec['designs']:
        cases=[];nulls=[]
        for r in seal['rows']:
            if r['name']!=d['name']:continue
            m=r['scan'];cs=candidates(d,m) if m['status']=='COMPLETE' else [];data=list(map(int,(ROOT/m['input']['path']).read_text().split()));off=1;ct=[]
            for n in L:assert data[off]==n;off+=1;ct.append(data[off:off+n]);off+=n
            details=[]
            for c in cs:
                sig=sigma(d,c['key']);assert independent_decode(d,sig,ct)==c['plaintext'] and encode(d,sig,c['plaintext'])==ct;details.append(dict(key=c['key'],aliases=c['keys'],A27v3=C.features(c['plaintext']),text=[''.join(ABC[v] for v in row) for row in c['plaintext']],reencrypt=True))
            path=G/'outputs'/('graded_'+r['label']+'.json');write(path,details)
            if r['kind']=='plant':
                truth=read(G/'answers'/(r['label']+'.json'));correct=sum(a==b for x,y in zip(cs[0]['plaintext'],truth['plaintext']) for a,b in zip(x,y)) if cs else 0;cases.append(dict(case=r['case'],correct=correct,total=1027,language='EN' if r['case']<2 else 'FI',legal_keys=sum(len(c['keys']) for c in cs),distinct_texts=len(cs),passed=correct>=1007 and m['status']=='COMPLETE',reencrypt=bool(cs),details=pin(path)))
            else:nulls.append(dict(kind=r['kind'],case=r['case'],legal_keys=sum(len(c['keys']) for c in cs),distinct_texts=len(cs),A27_v3_accepted=sum(x['A27v3']['accepted_v3'] for x in details),status=m['status'],details=pin(path)))
        complete=all(r['scan']['status']=='COMPLETE' for r in seal['rows'] if r['name']==d['name']);passed=complete and sum(c['passed'] for c in cases)>=3 and not any(n['A27_v3_accepted'] for n in nulls);rows.append(dict(name=d['name'],passed=passed,plants=cases,nulls=nulls,complete=complete));print('PROSE_GATE',d['name'],passed,[c['correct'] for c in cases],flush=True)
    primary_names={d['name'] for d in designs()};primary=[r for r in rows if r['name'] in primary_names];dump('PROSE_GATES1239',dict(utc=utc(),rows=rows,passed=[r['name'] for r in rows if r['passed']],primary=dict(rows=primary,passed=[r['name'] for r in primary if r['passed']]),source=pin(R/'SOURCES_PROSE1239.json'),old_Eye_calls_rerun=0));checkpoint('grade sealed fresh prose gates and preserve original chronology')
def finish_round1():
    from mk1239_tail import batch,load_actual,literal_trials
    setup();pushed('PROSE_GATES1239');d=read(R/'TAIL_FREEZE1239_1.json')['design'];g=next(r for r in read(R/'PROSE_GATES1239.json')['rows'] if r['name']==d['name']);assert g['passed'];seed=1239008010000;actual=load_actual()+[('legal_wrong'+str(j),noise(d,str(seed)+':actualwrong:'+str(j))['ct']) for j in range(4)];metas=batch(d,[('tail1_actual_'+label,ct) for label,ct in actual]);C=scorer();rows=[]
    for meta,(label,ct) in zip(metas,actual):
        cs=candidates(d,meta) if meta['status']=='COMPLETE' else [];details=[]
        for c in cs:
            sig=sigma(d,c['key']);assert independent_decode(d,sig,ct)==c['plaintext'] and encode(d,sig,c['plaintext'])==ct;details.append(dict(key=c['key'],aliases=c['keys'],A27v3=C.features(c['plaintext']),text=[''.join(ABC[v] for v in row) for row in c['plaintext']],reencrypt=True))
        if label=='Eye' and any(x['A27v3']['accepted_v3'] for x in details):dump('ALERT1239',dict(round=1,candidates=details));raise RuntimeError('READABLE_TIER2_REPLAY_REQUIRED')
        rows.append(dict(packet=label,nominal_keys=d['count'],distinct_namings=d['count'],legal_keys=sum(len(c['keys']) for c in cs) if meta['status']=='COMPLETE' else None,details=details,scan=meta));print('PROSE_ROUND1_ACTUAL',label,rows[-1]['legal_keys'],flush=True)
    dump('TAIL_EYE1239_1',dict(utc=utc(),rows=rows,gate=True,Eye_calls=1,prose_gate=pin(R/'PROSE_GATES1239.json')));literal_trials(d,1);s=read(R/'TAIL_SUMMARY1239.json');f=read(R/'TAIL_FREEZE1239_1.json');s['rows'].append(dict(round=1,design=d,passed=True,correct=[c['correct'] for c in g['plants']],Eye_legal=next(r['legal_keys'] for r in rows if r['packet']=='Eye'),keys=d['count'],prices=f['prices'],admission=f['admission'],prose_gate=pin(R/'PROSE_GATES1239.json')));s['utc']=utc();dump('TAIL_SUMMARY1239',s);checkpoint('complete admitted round1under corrected prose gate with one Eye call')
if __name__=='__main__':globals()[sys.argv[1]]()
