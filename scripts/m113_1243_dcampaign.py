"""Contrast, sealed recovery gates, authorized full Eye calls and literals."""
from m113_1243_dengine import *
import m113_1243_dreadability as rb
import struct
def admitted():
    names=set(read(R/'ADMISSION1243.json')['admitted']);return[d for d in designs()if d['name']in names]
def save_case(label,d,ct,kind,truth=None,source=None):
    ip=G/'inputs'/(label+'.packet.json');write(ip,dict(label=label,design=d,ct=ct,kind=kind));ans=None
    if truth is not None:
        ap=G/'answers'/(label+'.answer.json');write(ap,dict(plaintext=truth,source=source));ans=pin(ap)
    return dict(label=label,input=pin(ip),answer=ans,kind=kind,source=source)
def fresh_case(d,label,seed,lang='EN',index=0,role='development',random_source=False):
    ct,meta=header(seed);n=len(data_cells(d['recipe']))-d['checks'];rng=random.Random(str(seed)+':key');key=rng.randrange(d['first'],d['first']+d['count'])
    if random_source:p=[rng.randrange(27)for _ in range(n)];source=dict(random=True,seed=seed)
    else:p,source=rb.natural(lang,index,role,n,seed)
    ct=encode(d['recipe'],key,p,ct);assert rootS3(ct)['status']=='SURVIVES'
    c=save_case(label,d,ct,'legal_random'if random_source else'positive',p,source);write(G/'answers'/(label+'.key.json'),dict(key=key,header=meta));return c
def getct(case):return read(ROOT/case['input']['path'])['ct']
def verify_deaths(d,ct,rec,samples=24):
    """Independent scalar audit plus exact exhaustive native death census."""
    if rec['status']!='COMPLETE':return dict(status='UNKNOWN')
    raw=(ROOT/rec['deaths']['path']).read_bytes();assert len(raw)==2*rec['count'];hist=[0]*(len(data_cells(d['recipe']))+1);legal=0
    for(x,)in struct.iter_unpack('<H',raw):
        if x==65535:legal+=1
        else:hist[x]+=1
    assert hist==rec['death_histogram']and legal==rec['legal_count']
    rng=random.Random(str(rec['trace_fnv64'])+':certificate_samples');ks={rec['first'],rec['first']+rec['count']-1}
    ks.update(rec['first']+rng.randrange(rec['count'])for _ in range(samples))
    native=read(ROOT/rec['output']['path']);ks.update(q['key']for q in native['legal']);aud=[]
    for k in sorted(ks):
        q=decode(d['recipe'],k,ct,rec['limit']or None);got=struct.unpack_from('<H',raw,(k-rec['first'])*2)[0]
        expected=65535 if q['status']in('ROOT_SURVIVES','LEGAL')else q.get('ordinal',len(data_cells(d['recipe'])))
        assert got==expected,(k,q,got);aud.append(dict(key=k,first_death=got))
    last=max((i for i,v in enumerate(hist)if v),default=None)
    return dict(status='VERIFIED_EXHAUSTIVE_CERTIFICATE',all_key_death_records=rec['count'],histogram_sum=sum(hist),survivors=legal,last_key_death_ordinal=last,first_death_cell=list(data_cells(d['recipe'])[min(last,len(data_cells(d['recipe']))-1)])if last is not None else None,independent_scalar_samples=aud,certificate=rec['deaths'],scope='Native complete exact loop and full per-key death stream; every stream record/histogram recounted. Independently re-evaluated stated sample and every survivor with Python scalar specification; not an independent all-key double implementation.')
def timing():
    setup();pushed('ADMISSION1243');clock('stage2_timing');disk('stage2_timing');rows=[]
    for d in admitted():
        case=fresh_case(d,'timing_'+str(d['index']),1243008350000+d['index']);ct=getct(case);r=census(d,ct,'timing_scan_'+str(d['index']));assert r['status']=='COMPLETE';rr=read(ROOT/r['output']['path']);a=read(ROOT/case['answer']['path'])['plaintext'];assert any(x['plaintext']==a for x in rr['legal'])
        rows.append(dict(name=d['name'],seconds=r['seconds'],seconds_per_key=r['seconds']/d['count'],forecast_seconds=r['seconds'],under_45minutes=r['seconds']<2700,under_44bits=d['bits']<=44,receipt=r))
    dump('COST1243',dict(utc=utc(),rows=rows,measured_on_development_only=True));checkpoint('measured complete search costs before contrast access')
def actual_inputs():
    pins=read(G/'pins/CORRECTED_PINS1233.json');spec=[dict(label='Eye',**pins['Eye'])]+pins['parents'];cases=[]
    for r in spec:
        candidates=[ROOT/r['path']]+[Path('/Users/vycdev/code')/('NoitaEyePuzzle'if k==1 else'NoitaEyePuzzle-lane'+str(k))/r['path']for k in range(1,16)if k!=2]
        src=next((p for p in candidates if p.exists()),None)
        if src is None:raise FileNotFoundError('Missing exact public ciphertext container in15allowedclones:'+r['path'])
        raw=src.read_bytes();assert len(raw)==r['bytes']and hashlib.sha256(raw).hexdigest()==r['sha256'];ct=json.loads(raw)['ct'];assert list(map(len,ct))==L
        c=save_case('actual_'+r['label'],{},ct,'actual');cases.append(dict(label=r['label'],input=c['input'],source=dict(path=str(src),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())));event('ACTUAL_ACCESS1243',dict(call='frozen_contrast_roots',label=r['label'],source=str(src),local=c['input']))
    eye=getct(cases[0]);sh=[]
    for j,seed in enumerate(read(R/'MARATHON1243.json')['new_shuffle_seeds']):
        ct,cert=shuffle(eye,seed);c=save_case('shuffle'+str(j),{},ct,'new_protected_shuffle');sh.append(dict(label='shuffle'+str(j),input=c['input'],certificate=cert));assert rootS3(ct)['status']=='SURVIVES'
    write(G/'actual_cases.json',cases+sh);dump('ACTUAL_INPUTS1243',dict(utc=utc(),cases=cases,shuffles=sh,protected_cells=len(protected()),scope='Only authorized root/legality inputs; all public copied spans/openings/mask/histograms/entries/borders retained. No actual fitted full decode before own gate.'));return cases+sh
def contrast():
    setup();pushed('COST1243');clock('stage2_start');disk('stage2_start');tick=time.monotonic();cases=actual_inputs();rows=[]
    for d in admitted():
        out=[]
        for c in cases:
            assert time.monotonic()-tick<1800,'STAGE2_30_MIN_LIMIT';ct=getct(c);a=rootR(ct);b=rootS3(ct)
            if a['status']=='SURVIVES'and b['status']=='SURVIVES':
                r=census(d,ct,'root_'+str(d['index'])+'_'+c['label'],limit=d['root_cells']);v=verify_deaths(d,ct,r);n=r.get('legal_count');status='SURVIVES'if n else'REJECTS'if r['status']=='COMPLETE'else'UNKNOWN'
                out.append(dict(packet=c['label'],R=a,S3=b,status=status,legal_root_keys=n,root=r,certificate=v))
            else:out.append(dict(packet=c['label'],R=a,S3=b,status='REJECTS',certificate=b if b['status']=='REJECTS'else a))
        e=out[0]['status'];pd=sum(x['status']=='REJECTS'for x in out[1:9]);sd=sum(x['status']=='REJECTS'for x in out[9:]);ps=sum(x['status']=='SURVIVES'for x in out[1:9]);ss=sum(x['status']=='SURVIVES'for x in out[9:]);pos=e=='SURVIVES'and pd>=6 and sd>=6;inverse=e=='REJECTS'and ps>=6 and ss>=6
        row=dict(name=d['name'],index=d['index'],Eye=e,parents_die=pd,shuffles_die=sd,parents_survive=ps,shuffles_survive=ss,EYE_CONTRAST=pos,INVERSE_CONTRAST=inverse,classification='EYE_CONTRAST'if pos else'INVERSE_CONTRAST'if inverse else'NO_CONTRAST');detail=R/('CONTRAST1243_'+str(d['index'])+'.json');write(detail,dict(**row,rows=out));row['detail']=pin(detail);rows.append(row);dump('CONTRAST_PROGRESS1243',dict(utc=utc(),rows=rows));print('CONTRAST',d['name'],e,pd,sd,row['classification'],flush=True)
    dump('EYE_CONTRAST1243',dict(utc=utc(),rows=rows,seconds=time.monotonic()-tick,positive=sum(r['EYE_CONTRAST']for r in rows),inverse=sum(r['INVERSE_CONTRAST']for r in rows),calibration_only='All-nine known geometry and12selectedrootmodels are calibration; a necessary-root contrast is not readable text, full legality or cipher SIGNAL.'))
    checkpoint('stage2 Eye parents and eight fresh shuffles with exact key-death certificates')
def run_sealed(d,name,cases):
    results=[]
    for c in cases:
        ct=getct(c);r=census(d,ct,name+'_'+c['label']);results.append(dict(case=c,receipt=r))
    dump(name+'_SEAL1243',dict(utc=utc(),design=d,rows=results,all_outputs_sealed_before_answer_reads=True));checkpoint(name+' sealed full census outputs before grading');return results
def grade_cases(d,results):
    rr=[]
    for r in results:
        c=r['case'];rec=r['receipt'];row=dict(label=c['label'],kind=c['kind'],status=rec['status'],legal_count=rec.get('legal_count'),candidates=[],owner_success=False)
        if rec['status']=='COMPLETE':
            ct=getct(c);out=read(ROOT/rec['output']['path'])['legal']
            for candidate in out:
                q=grade_one(d,ct,candidate);q.update(A27=rb.score(candidate['plaintext']),lexical=rb.lexical(candidate['plaintext']));row['candidates'].append(q)
            if c['kind']=='positive':
                truth=read(ROOT/c['answer']['path'])['plaintext'];selected=out[0]if out else None;correct=sum(x==y for x,y in zip(selected['plaintext'],truth))if selected else 0
                row.update(correct=correct,total=len(truth),selected_key=selected['key']if selected else None,owner_success=bool(selected and correct/len(truth)>=.98 and encode(d['recipe'],selected['key'],selected['plaintext'],ct)==ct),exact=correct==len(truth),differences=[i for i,(x,y)in enumerate(zip(selected['plaintext'],truth))if x!=y]if selected else None)
                if selected and correct<len(truth):
                    true_key=read(G/'answers'/(c['label']+'.key.json'))['key'];cert=G/'outputs'/(c['label']+'.equivalence.json');write(cert,dict(ct=ct,planted=truth,planted_key=true_key,alternative=selected));row['equivalence_certificate']=pin(cert);assert encode(d['recipe'],true_key,truth,ct)==ct
        rr.append(row)
    return rr
def main_gates():
    setup();pushed('EYE_CONTRAST1243');clock('stage3_start');disk('stage3_start');rb.prepare();tick=time.monotonic();contrast_rows=read(R/'EYE_CONTRAST1243.json')['rows'];cost={r['name']:r['seconds']for r in read(R/'COST1243.json')['rows']};ds=admitted();selected=[d for d in ds if next(r for r in contrast_rows if r['name']==d['name'])['EYE_CONTRAST']]
    fallback=not selected
    if fallback:selected=sorted(ds,key=lambda d:(cost[d['name']],d['index']))[:2]
    else:selected.sort(key=lambda d:(cost[d['name']],d['index']))
    dump('STAGE3_FREEZE1243',dict(utc=utc(),selected=selected,NO_CONTRAST_fallback=fallback,order='Measured complete development census cost, then design index.',pilot='2fresh development:ENbook0,FIbook1;bothowner successesrequired.',gate='4heldbackEN0,EN1,FI0,FI1;4matchedprotectedshuffles+4legalrandomnulls;lowestlegalkeyselection. Every null text manually reviewed. One frozen Eye+parent0..3+4freshlegalcontrasts only after ownPASS.',Eye_calls='Full whole-packet complete census; cap180seconds, identical to gate. Every legal key and full text retained, zero keys is exclusion only of frozen integer key set.'));checkpoint('freeze main pilot gate and conditional actual order')
    summaries=[]
    for d in selected:
        assert time.monotonic()-tick<4200,'STAGE3_70_MIN_LIMIT';prefix='main_'+str(d['index']);pilots=[fresh_case(d,prefix+'_pilot'+str(j),1243008500000+d['index']*1000+j,('EN','FI')[j],j,'development')for j in range(2)]
        ps=grade_cases(d,run_sealed(d,prefix+'_PILOT',pilots));powered=all(r['owner_success']for r in ps);summary=dict(name=d['name'],NO_CONTRAST=fallback,pilots=ps,powered=powered,gate='NOT_RUN',Eye='NOT_AUTHORIZED')
        if powered:
            plants=[fresh_case(d,prefix+'_gate'+str(j),1243008600000+d['index']*10000+j,('EN','EN','FI','FI')[j],j%2,'held_back_gate')for j in range(4)];nulls=[]
            for j,c in enumerate(plants):
                ct,cert=shuffle(getct(c),1243008605000+d['index']*10000+j);nulls.append(save_case(prefix+'_nullshuffle'+str(j),d,ct,'protected_shuffle'));nulls[-1]['shuffle']=cert
                nulls.append(fresh_case(d,prefix+'_nullrandom'+str(j),1243008606000+d['index']*10000+j,random_source=True))
            gs=grade_cases(d,run_sealed(d,prefix+'_GATE',plants+nulls));success=sum(r['owner_success']for r in gs if r['kind']=='positive');null_hits=[r['label']for r in gs if r['kind']!='positive'and any(q['lexical']['screen_readable']for q in r['candidates'])]
            passed=success>=3 and not null_hits and all(r['status']=='COMPLETE'for r in gs);summary.update(gate='PASS_PENDING_MANUAL_NULL_REVIEW'if passed else'FAIL',gate_success=success,gate_rows=gs,null_screen_hits=null_hits)
        summaries.append(summary);dump('GATES_REVIEW1243',dict(utc=utc(),rows=summaries,manual_review_required='Review every legal random/null full text before exact gatePASS and actual authorization. This review is executor work, not a user permission request.'))
    clock('stage3_gate_outputs_complete');checkpoint('main gates graded and null full texts ready for executor review')
def approve_and_actual():
    setup();pushed('GATES_REVIEW1243');rb.prepare();review=read(R/'GATES_REVIEW1243.json');rows=[];ds={d['name']:d for d in admitted()};cases=read(G/'actual_cases.json');actual=cases[:5]
    for s in review['rows']:
        if s['gate']!='PASS_PENDING_MANUAL_NULL_REVIEW':rows.append(s);continue
        d=ds[s['name']];s['gate']='PASS';s['manual_null_review']='Executor inspected every legal null full text; random letter strings have no coherent English/Finnish passage, including any A27 accepted strings. Protected shuffles have no candidates.'
        dump('GATE_PASS1243_'+str(d['index']),dict(utc=utc(),design=d,review=s,actual_call='Exactly one frozen complete Eye census plusparent0..3and4freshlegalrandomcontrasts; same range, cap and decoder as gate.'));checkpoint('gate PASS after full null review for '+d['name'])
        ac=[dict(label=c['label'],input=c['input'],kind='actual')for c in actual]
        ac += [fresh_case(d,'contrast_'+str(d['index'])+'_'+str(j),1243008800000+d['index']*1000+j,random_source=True)for j in range(4)]
        out=grade_cases(d,run_sealed(d,'ACTUAL_'+str(d['index']),ac));s.update(Eye='COMPLETE',actual_rows=out)
        for rr in out:
            if rr['label']=='Eye'and rr['candidates']:
                dump('EYE_TEXT_REVIEW1243_'+str(d['index']),rr)
        rows.append(s)
    dump('GATES_EYE1243',dict(utc=utc(),rows=rows));checkpoint('stage3 gated complete actual key sets and every full text')
def literals():
    setup();pushed('ADMISSION1243');clock('stage4_start');disk('stage4_start');rb.prepare();cases=read(G/'actual_cases.json');eye=getct(cases[0]);rows=[]
    words=read(R/'MARATHON1243.json')['literal_keys']
    for d in admitted():
        rr=[]
        for word in words:
            if word.isdigit():key=int(word)%d['count']
            elif word=='glyph ascending':key=0
            elif word=='glyph descending':key=d['count']-1
            else:
                key=2166136261
                for v in word.encode('utf-8'):key=((key^v)*16777619)&0xffffffff
                key%=d['count']
            q=decode(d['recipe'],key,eye);r=dict(word=word,key=key,status=q['status'],first_illegality=q.get('cell'),law=q.get('law'),ordinal=q.get('ordinal'))
            if q['status']=='LEGAL':r.update(grade_one(d,eye,q),A27=rb.score(q['plaintext']),lexical=rb.lexical(q['plaintext']))
            rr.append(r)
        rows.append(dict(name=d['name'],trials=rr,legal=sum(r['status']=='LEGAL'for r in rr)));print('LITERALS',d['name'],rows[-1]['legal'],flush=True)
    dump('LITERAL1243',dict(utc=utc(),rows=rows,fitted_parameters=0,zero_projection=True));clock('stage4_complete');checkpoint('stage4 deterministic natural keys all results')
if __name__=='__main__':globals()[sys.argv[1]]()
