"""Freeze, sealed natural-prose gates and conditional complete Eye searches."""
from mk1239_models import *
def freeze():
    setup();clock('stage2_freeze');pushed('ADMISSION1239');ad=read(R/'ADMISSION1239.json');names=set(ad['admitted']);ds=[d for d in designs() if d['name'] in names];ds.sort(key=lambda d:next(r['forecast_seconds'] for r in ad['rows'] if r['name']==d['name']))
    dump('MARATHON1239',dict(utc=utc(),designs=ds,code=[pin(ROOT/'scripts'/p) for p in ('mk1239_common.py','mk1239_models.py','mk1239_native.cpp','mk1239_campaign.py')],binary=pin(G/'decoder'),admission=pin(R/'ADMISSION1239.json'),sources=pin(R/'SOURCES1239.json'),pins=pin(R/'PINS1239.json'),gate_seed=1239006000000,cap_seconds=2700,stage2_seconds=3000,gate_rule='Four fresh natural-prose plaintext packets,2EN+2FI, sampled from the four held-back works with fresh uniform paid keys; every character is an unedited fixed-normalization source window. Complete exhaustive physical decoding under the identical key range and cap planned for Eye. Select minimum integer key without language fitting. At least3/4 exact selected plaintexts, or >=98% with each residual covered by exact legal key re-encryption. Exact recovered re-encryption of all nine bodies mandatory. All legal wrong-key random-text and protected-shuffle matched nulls must have no readable text. All outputs sealed and pushed before answer files reopened. Finite key aliases are legal; unique plaintexts need exact recovery.',nulls='Four legal wrong-key iid-source packets per design,same body lengths,conditioned on corrected source structure; their random inner letters contain no planted natural passage. Four protected shuffles of the same physical source controls preserve openings/mask/S3patterns/entries/histograms,>=30changedcells,no adjacent doubles. They are NOT labelled empty in advance. Legal wrong-key controls may have keys and random decoded text; this is a required contrast, not a false rejection claim.',sealing='Input directory holds only ciphertext. Answers are separate generated/answers files, not passed to the decoder. Same-executor procedural separation, not OS-enforced or independent-human blindness.',Eye='For each passing design,exactly one exhaustive scan of the pinned Eye plus first4exact1230parents and4freshlegalwrongkeycontrasts. Eye/source-root checks are report-only after physical decoding. Every legal text is A27v3-graded, physically re-encrypted and inspected. Zero physical keys excludes this exact finite key set only, never the host or a broad family. All9searches complete or the corresponding result is UNKNOWN.',literal='For every admitted recipe,NOITA,SILMÄ,EYE,NOLLA,SILMA,0,1,1234,2020,2019,GLYPH01234. Integer strings map to their integer modulo domain; other UTF8strings map by a fixed base257 polynomial modulo domain. No fitted parameters, no modulo plaintext projection. All outputs graded even when invalid; invalid means no physical plaintext.',Eye_reads=0))
    checkpoint('freeze MARATHON1239 natural-prose gates, exhaustive ranges and conditional Eye calls')
def noise(d,seed):
    key=random.Random(str(seed)+':wrongkey').randrange(d['count']);sig=sigma(d,key)
    for attempt in range(500):
        p=source(d,seed+attempt if isinstance(seed,int) else str(seed)+':attempt:'+str(attempt),iid=True);ct=encode(d,sig,p['plaintext'])
        if bridge_metrics(ct,p['plaintext'])['physical']:return p|dict(key=key,sigma=sig,ct=ct)
    raise RuntimeError('NOISE_SOURCE_CAP')
def gates():
    setup();pushed('MARATHON1239');spec=read(R/'MARATHON1239.json');clock('stage2_gates');start=time.monotonic();rows=[]
    import mk1239_common as C
    defs('scripts/m111_1233_bridge_admission.py',{'shuffle'})
    for d in spec['designs']:
        for j in range(4):
            assert time.monotonic()-start<3000,'STAGE2_TIME_LIMIT';seed=spec['gate_seed']+d['index']*10000+j*100;lang='EN' if j<2 else 'FI';p,prov=natural('gate',lang,seed,book_index=j%2);key=random.Random(str(seed)+':hidden-key').randrange(d['count']);sig=sigma(d,key);ct=encode(d,sig,p);label='gate_'+d['name']+'_'+str(j)
            write(G/'answers'/(label+'.json'),dict(plaintext=p,key=key,sigma=sig,source=prov,language=lang,ct=ct));meta=scan(d,ct,label);rows.append(dict(name=d['name'],kind='plant',case=j,language=lang,scan=meta))
            q=noise(d,1239006500000+d['index']*10000+j*1000);label='wrong_'+d['name']+'_'+str(j);write(G/'answers'/(label+'.json'),q);meta=scan(d,q['ct'],label);rows.append(dict(name=d['name'],kind='legal_wrong_key',case=j,scan=meta))
            nc,cert=C.shuffle(q['ct'],seed+333333);label='null_'+d['name']+'_'+str(j);meta=scan(d,nc,label);rows.append(dict(name=d['name'],kind='protected_shuffle',case=j,certificate=cert,scan=meta))
        dump('GATE_PROGRESS1239',dict(utc=utc(),rows=rows))
    dump('GATE_SEAL1239',dict(utc=utc(),rows=rows,seconds=time.monotonic()-start,answers_reopened=False));checkpoint('seal all natural-prose gate and matched-control outputs before evaluation')
def scorer():
    import numpy as np
    import mk1239_common as C
    C.np=np;C._MODEL=None;defs('scripts/fs1076_readability.py',{'model'});defs('scripts/m74g_1014_v3.py',{'features','independent_features'})
    return C
def prepare_scorer():
    from mk1239_stage0 import fetch
    setup();clock('scorer_prepare');old=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')
    for b in old['training']:
        dst=G/'books'/('TRAIN'+str(b['book'])+'.txt');raw=fetch(b['source'],G/'books'/('TRAIN'+str(b['book'])+'.raw.txt'));a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z;dst.write_text(' '.join(re.sub('[^a-z]+',' ',raw[a.end():z.start()].lower()).split()));assert pin(dst)['sha256']==b['pin']['sha256']
    C=scorer();C.model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256'];dump('A27V3_1239',dict(utc=utc(),table=pin(G/'lm27.npy'),rule_sha256=old['rule_sha256'],fixed_English_scorer=True,Finnish='Same requestedA27v3 score is reported; it is not a Finnish language threshold. Exact character recovery and direct inspection are decisive.'))
def grade_gates():
    setup();clock('stage2_grade');pushed('GATE_SEAL1239');C=scorer();spec=read(R/'MARATHON1239.json');seal=read(R/'GATE_SEAL1239.json');rows=[]
    for d in spec['designs']:
        cases=[];nulls=[]
        for r in seal['rows']:
            if r['name']!=d['name']:continue
            inp=ROOT/r['scan']['input']['path'];nums=list(map(int,inp.read_text().split()));off=1;ct=[]
            for n in L:assert nums[off]==n;off+=1;ct.append(nums[off:off+n]);off+=n
            cand=candidates(d,r['scan']);detail=[]
            for c in cand:
                sig=sigma(d,c['key']);assert independent_decode(d,sig,ct)==c['plaintext'];assert encode(d,sig,c['plaintext'])==ct;f=C.features(c['plaintext']);detail.append(dict(key=c['key'],key_aliases=c['keys'],score=f,text=[''.join(ABC[v] for v in row) for row in c['plaintext']],reencrypt=True))
            path=G/'outputs'/('graded_'+r['scan']['label']+'.json');write(path,detail)
            if r['kind']=='plant':
                answer=read(G/'answers'/(r['scan']['label']+'.json'));selected=cand[0] if cand else None;correct=sum(x==y for a,b in zip(selected['plaintext'],answer['plaintext']) for x,y in zip(a,b)) if selected else 0
                # A ciphertext-equivalent different key is certified by full physical replay.
                equivalence=bool(selected and encode(d,sigma(d,selected['key']),selected['plaintext'])==answer['ct']);passed=bool(selected and correct>=math.ceil(.98*1027) and equivalence)
                cases.append(dict(case=r['case'],language=r['language'],correct=correct,total=1027,legal_keys=sum(len(c['keys']) for c in cand),distinct_texts=len(cand),selected_key=selected['key'] if selected else None,residual=1027-correct,equivalent_certificate=equivalence,exact=correct==1027,passed=passed,details=pin(path)))
            else:nulls.append(dict(kind=r['kind'],case=r['case'],legal_keys=sum(len(c['keys']) for c in cand),distinct_texts=len(cand),A27_v3_accepted=sum(x['score']['accepted_v3'] for x in detail),details=pin(path)))
        passed=sum(c['passed'] for c in cases)>=3 and not any(x['A27_v3_accepted'] for x in nulls);rows.append(dict(name=d['name'],passed=passed,plants=cases,nulls=nulls,rule='Exact natural windows and physical full-key replay; all random-null texts retained for direct inspection.'))
    dump('GATES1239',dict(utc=utc(),rows=rows,passed=[r['name'] for r in rows if r['passed']],Eye_reads=0));checkpoint('grade sealed natural-prose gates and legal-key null contrasts')
def actual():
    setup();clock('stage3_Eye');pushed('GATES1239');spec=read(R/'MARATHON1239.json');gated=set(read(R/'GATES1239.json')['passed']);pins=read(R/'PINS1239.json')['Eye_parent_metadata'];packets=[]
    if not gated:dump('EYE1239',dict(utc=utc(),rows=[],gated=0,Eye_reads=0));return
    # Exact allowlisted local paths only; regenerate absent parents only by the pinned kernel in a separate declared stage.
    for m in [dict(label='Eye',**pins['Eye'])]+pins['parents'][:4]:
        path=ROOT/m['path']
        if not path.exists():
            # Only exact same paths in active lanes; no job-clone content access.
            found=next((ROOT.parent/('NoitaEyePuzzle-lane'+str(k))/m['path'] for k in range(2,16) if (ROOT.parent/('NoitaEyePuzzle-lane'+str(k))/m['path']).exists()),None)
            if found is None:raise FileNotFoundError('Missing public Eye/1230parent input; regenerate from committed public framing/kernel: '+m['path'])
            raw=found.read_bytes()
        else:raw=path.read_bytes()
        assert len(raw)==m['bytes'] and hashlib.sha256(raw).hexdigest()==m['sha256'];ct=json.loads(raw)['ct'];assert list(map(len,ct))==L;packets.append((m['label'],ct));event('ACTUAL_ACCESS1239',dict(utc=utc(),label=m['label'],source=m['path'],sha256=m['sha256']))
    C=scorer();rows=[]
    for d in spec['designs']:
        if d['name'] not in gated:continue
        batch=packets+[(f'legal_wrong{j}',noise(d,1239007100000+d['index']*10000+j*1000)['ct']) for j in range(4)]
        for label,ct in batch:
            meta=scan(d,ct,'actual_'+d['name']+'_'+label);cand=candidates(d,meta);details=[]
            for c in cand:
                sig=sigma(d,c['key']);assert independent_decode(d,sig,ct)==c['plaintext'] and encode(d,sig,c['plaintext'])==ct;details.append(dict(key=c['key'],key_aliases=c['keys'],text=[''.join(ABC[v] for v in r) for r in c['plaintext']],A27v3=C.features(c['plaintext']),reencrypt=True))
            if label=='Eye' and any(x['A27v3']['accepted_v3'] for x in details):dump('ALERT1239',dict(name=d['name'],candidates=details));raise RuntimeError('READABLE_CANDIDATE_TIER2_REPLAY_REQUIRED')
            row=dict(name=d['name'],packet=label,nominal_keys=d['count'],legal_keys=sum(len(c['keys']) for c in cand),distinct_texts=len(cand),scan=meta,candidates=details);rows.append(row);dump('EYE_PROGRESS1239',dict(utc=utc(),rows=rows));print('ACTUAL',d['name'],label,'keys',row['legal_keys'],flush=True)
    dump('EYE1239',dict(utc=utc(),rows=rows,gated=len(gated),Eye_reads=1,scope='Whole specified finite key sets only, no mechanism evidence.'));checkpoint('complete gated exhaustive Eye and structure-preserving parent searches')
def literals():
    setup();clock('stage4_literals');spec=read(R/'MARATHON1239.json');C=scorer();pins=read(R/'PINS1239.json')['Eye_parent_metadata'];m=pins['Eye'];path=ROOT/m['path']
    if not path.exists():path=next(ROOT.parent/('NoitaEyePuzzle-lane'+str(k))/m['path'] for k in range(2,16) if (ROOT.parent/('NoitaEyePuzzle-lane'+str(k))/m['path']).exists())
    raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==m['sha256'];ct=json.loads(raw)['ct'];rows=[]
    for d in spec['designs']:
        for text in ['NOITA','SILMÄ','EYE','NOLLA','SILMA','0','1','1234','2020','2019','GLYPH01234']:
            k=int(text)%d['count'] if text.isdigit() else 0
            if not text.isdigit():
                for v in text.encode():k=(257*k+v)%d['count']
            sig=sigma(d,k);p=independent_decode(d,sig,ct);rows.append(dict(name=d['name'],literal=text,key=k,valid=p is not None,text=[''.join(ABC[v] for v in r) for r in p] if p is not None else None,A27v3=C.features(p) if p is not None else None,reencrypt=encode(d,sig,p)==ct if p is not None else False))
    # Direct glyph-number reading orders are pooled once for the shared host.
    # They are fixed literal-host trials, not additional fitted naming entries.
    if spec['designs']:
        d=spec['designs'][0]
        for label,sig in [('GLYPH_ORDER_ASCENDING',list(range(83))),('GLYPH_ORDER_DESCENDING',list(range(82,-1,-1)))]:
            p=independent_decode(d,sig,ct);rows.append(dict(name='SHARED_HOST_LITERAL',applies_to=[d['name'] for d in spec['designs']],literal=label,key=None,valid=p is not None,text=[''.join(ABC[v] for v in r) for r in p] if p is not None else None,A27v3=C.features(p) if p is not None else None,reencrypt=encode(d,sig,p)==ct if p is not None else False,scope='Direct fixed glyph-number order; may lie outside an individual restricted naming set.'))
    dump('LITERAL1239',dict(utc=utc(),rows=rows,scope='Deterministic fixed-natural-key exemption,zero fitted parameters; invalid positions never projected.'));checkpoint('complete deterministic natural-key literal trials')
if __name__=='__main__':globals()[sys.argv[1]]()
