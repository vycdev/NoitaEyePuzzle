"""Absorbing tail: injective finite factoradic namings, each gated before Eye.

Each extension changes a fixed global base deck and a paid integer rank. No
new physical host or independent mechanism is claimed. No batch is launched
unless its measured full chain fits before the research closeout reserve.
"""
from mk1239_campaign import *
from concurrent.futures import ThreadPoolExecutor
STOP=START+dt.timedelta(hours=3,minutes=35)
def tail_scan(d,ct,label):
    clock('tail_scan:'+label);disk('tail_scan:'+label);inp=G/'inputs'/(label+'.txt');out=G/'outputs'/(label+'.txt');ctfile(inp,ct);start=time.monotonic();status='COMPLETE';p=None
    if dt.datetime.now(dt.timezone.utc)>=STOP:
        out.write_text('');return dict(label=label,first=0,count=d['count'],seconds=0,status='TIME_LIMIT_NOT_LAUNCHED',output=pin(out),input=pin(inp),stderr='')
    with out.with_suffix('.stderr').open('w') as log:
        p=subprocess.Popen([str(G/'decoder'),'scan',str(d['recipe']),'0',str(d['count']),str(out),str(d['law']),str(inp)],stderr=log)
        try:
            while True:
                try:p.wait(timeout=2);break
                except subprocess.TimeoutExpired:
                    if time.monotonic()-start>d['cap_seconds']:status='UNPOWERED_BY_COST';break
                    if dt.datetime.now(dt.timezone.utc)>=STOP:status='TIME_LIMIT';break
        finally:
            if p.poll() is None:p.terminate();p.wait()
    elapsed=time.monotonic()-start
    if status=='COMPLETE':
        assert p.returncode==0
        if elapsed>d['cap_seconds']:status='UNPOWERED_BY_COST'
    meta=dict(label=label,first=0,count=d['count'],seconds=elapsed,status=status,output=pin(out),input=pin(inp),stderr=out.with_suffix('.stderr').read_text());event('SCANS1239',meta);return meta
def batch(d,jobs):
    # Two numerical children total; controller threads only wait and record I/O.
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures=[pool.submit(tail_scan,d,ct,label) for label,ct in jobs]
        return [f.result() for f in futures]
def admission(d,round_id,seed):
    clock('tail_admission:'+str(round_id));disk('tail_admission');records=[];prefix=copy=0;draws=0;unary=None
    for j in range(200):
        key=random.Random(str(seed+j)+':key').randrange(d['count']);sig=sigma(d,key)
        for attempt in range(500):
            p=source(d,str(seed)+':admission:'+str(j)+':attempt:'+str(attempt),iid=True);ct=encode(d,sig,p['plaintext'])
            if bridge_metrics(ct,p['plaintext'])['physical']:break
        else:raise RuntimeError('TAIL_ADMISSION_CONSTRUCTION_CAP')
        draws+=attempt+1;assert independent_decode(d,sig,ct)==p['plaintext'];assert rootR(d,ct)['status']==rootOwn(d,ct)['status']=='SURVIVES'
        f=[r.copy() for r in ct];f[1][0]=next(g for g in range(83) if g not in (ct[1][0],ct[1][1]));assert rootR(d,f)['status']=='REJECTS';prefix+=1
        w=windows()[0];x=ct[w['i']][w['start']:w['end']];pair=next(((u,v) for u in range(len(x)) for v in range(u+1,len(x)) if x[u]==x[v]),None);bad=[r.copy() for r in ct];b=w['j']
        if pair:
            _,v=pair;pos=w['other_start']+v;bad[b][pos]=next(g for g in range(83) if g not in (bad[b][pos],bad[b][pos-1],bad[b][pos+1]))
        else:bad[b][w['other_start']+3]=bad[b][w['other_start']]
        assert rootOwn(d,bad)['status']=='REJECTS';copy+=1
        if unary is None:
            hit=next(((a,b,t) for a in range(9) for b in range(9) if a!=b for t in range(1,49) if ct[a][t-1]==ct[b][t]),None)
            if hit:unary=dict(case=j,bodies=hit[:2],clocks=[hit[2]-1,hit[2]])
        records.append(dict(case=j,key=key,draws=attempt+1,R=True,S3=True,mask=True,full_physical_replay=True))
    p=G/'outputs'/('tail_admission_'+str(round_id)+'.json');write(p,records);assert unary
    return dict(positives=200,R=200,S3=200,CORESCREEN_full_witness=200,MASKSAT_full_witness=200,prefix_deaths=prefix,copy_deaths=copy,unary=unary,draws=draws,receipt=pin(p))
def load_actual():
    # Called only AFTER this extension's sealed natural-prose gate passes.
    old=read(R/'EYE1239.json');rows=[]
    for label in ('Eye','parent0','parent1','parent2','parent3'):
        m=next(r['scan']['input'] for r in old['rows'] if r['packet']==label);path=ROOT/m['path'];assert pin(path)==m;v=list(map(int,path.read_text().split()));off=1;ct=[]
        for n in L:assert v[off]==n;off+=1;ct.append(v[off:off+n]);off+=n
        rows.append((label,ct))
    return rows
def literal_trials(d,round_id):
    # The fixed-natural-key exemption applies even if this fitted gate failed.
    old=read(R/'EYE1239.json');m=next(r['scan']['input'] for r in old['rows'] if r['packet']=='Eye');path=ROOT/m['path'];assert pin(path)==m;v=list(map(int,path.read_text().split()));off=1;ct=[]
    for n in L:assert v[off]==n;off+=1;ct.append(v[off:off+n]);off+=n
    C=scorer();rows=[]
    for word in ('NOITA','SILMÄ','EYE','NOLLA','SILMA','0','1','1234','2020','2019','GLYPH01234'):
        key=int(word)%d['count'] if word.isdigit() else 0
        if not word.isdigit():
            for x in word.encode():key=(257*key+x)%d['count']
        sig=sigma(d,key);p=independent_decode(d,sig,ct);f=C.features(p) if p is not None else None
        if p is not None:assert encode(d,sig,p)==ct
        rows.append(dict(word=word,key=key,valid=p is not None,A27v3=f,text=[''.join(ABC[x] for x in row) for row in p] if p is not None else None))
        if f and f['accepted_v3']:dump('ALERT1239',dict(round=round_id,literal=word,text=rows[-1]['text']));raise RuntimeError('READABLE_LITERAL_TIER2_REPLAY_REQUIRED')
    dump('TAIL_LITERAL1239_'+str(round_id),dict(utc=utc(),rows=rows,free_parameters=0,shared_direct_glyph_orders=pin(R/'LITERAL1239.json')))
def main():
    setup();clock('stage5_absorbing_tail');pushed('LITERAL1239');C=scorer();base=read(R/'MARATHON1239.json');summary=[];round_id=0
    dump('TAIL_PLAN1239',dict(utc=utc(),code=pin(Path(__file__)),stop=STOP.isoformat(),method='For successive fixed base decks recipe12+r, use injective factoradic unranking. Cipher host, source grammar, admission adapters and natural-prose gate stay fixed. Each new finite range is frozen and pushed before its four gate plants. Additional variants are naming extensions, never independent mechanisms. Paid key count equals domain count exactly by mixed-radix unranking; no hidden mechanical or free naming bits.',cap_seconds=180,workers=2,seeds='Within1239008000000..1239009999999; substreams perround, percase and tag. Natural prose and noise case seeds domain-separated.',cost='Pilot two disjoint131072key strata of fresh development ciphertext. Select a power-of-two domain <=2^30 aiming for <=45native seconds perpacket, further bounded by remaining whole-chain time. The cost forecast is empirical, not a theorem; actual caps imply UNPOWERED_BY_COST.',gate='Exactly the frozen primary owner rule and four held-back EN/EN/FI/FI source works, with the prospectively fixed180second cap used identically for gate and Eye. Four legal random wrong-key controls and four protected-shuffle controls. All12outputs sealed and pushed before grading. Passing authorizes one Eye plus4parents plus4legal contrasts. No fitted actual bytes for a new extension before its own gate passes.',literals='After each admitted extension, eleven predeclared natural-key strings from primary Stage4 are interpreted by the same fixed base257/int mapping. This is the explicit fixed-key exemption, valid even if its fitted gate failed. Direct ascending/descending glyph orders share the already tested physical host and are linked rather than recounted.',no_adaptive_language_fit=True));checkpoint('freeze absorbing-tail generation, paid ranks and gate procedure')
    import mk1239_common as common
    defs('scripts/m111_1233_bridge_admission.py',{'shuffle'})
    while round_id<200 and (STOP-dt.datetime.now(dt.timezone.utc)).total_seconds()>300:
        clock('tail_round:'+str(round_id));remaining=(STOP-dt.datetime.now(dt.timezone.utc)).total_seconds();d=dict(designs()[0],name='FACTORADIC_BASE'+str(round_id),index=12+round_id,recipe=12+round_id,count=1<<30,new=False,persona=PERSONAS[round_id%8],description='Injective integer-rank placement into a fixed publicly specified shuffled83deck; naming extension of the admitted corrected host.')
        d['cap_seconds']=180;seed=1239008000000+round_id*10000;pt,_=natural('development','EN',str(seed)+':cost');sig=sigma(d,1777);ct=encode(d,sig,pt);prices=[]
        for first in (0,1<<27):prices.append(scan(d,ct,'tail_price_'+str(round_id)+'_'+str(first),count=131072,first=first))
        rate=max(float(re.search(r'seconds ([0-9.eE+-]+)',p['stderr'])[1])/p['count'] for p in prices);target=min(45,max(.05,(remaining-120)/18));bits=min(30,max(16,int(math.floor(math.log2(target/max(rate,1e-12))))));d['count']=1<<bits;d['total_bits_upper']=d['naming_bits_upper']=bits;predicted=rate*d['count']+1
        if remaining<21*predicted/2+100:break
        adm=admission(d,round_id,seed);freeze_name='TAIL_FREEZE1239_'+str(round_id)
        dump(freeze_name,dict(utc=utc(),design=d,admission=adm,prices=prices,predicted_seconds=predicted,cap_seconds=d['cap_seconds'],nominal_keys=d['count'],distinct_namings=d['count'],alias_proof='Integer rank expansion uses radices83,82,...,1; each digit selects and removes one element from a fixed base permutation. Unique ranks <83! have unique digit vectors and permutations. All ranks in this exact interval are searched, no fitted name entries.',source=pin(R/'SOURCES1239.json'),primary_rules=pin(R/'MARATHON1239.json'),gate_case_seed=str(seed)+':fresh-gate',Eye_reads=0));checkpoint('freeze tail naming '+str(round_id)+' before natural-prose gate plants');pushed(freeze_name)
        jobs=[];truths={};kind={}
        for j in range(4):
            label='tail'+str(round_id)+'_gate'+str(j);p,prov=natural('gate','EN' if j<2 else 'FI',str(seed)+':gate:'+str(j),j%2);key=random.Random(str(seed)+':gatekey:'+str(j)).randrange(d['count']);sig=sigma(d,key);ct=encode(d,sig,p);truths[label]=dict(plaintext=p,key=key,ct=ct,source=prov);write(G/'answers'/(label+'.json'),truths[label]);jobs.append((label,ct));kind[label]='plant'
            q=noise(d,str(seed)+':wrong:'+str(j));label='tail'+str(round_id)+'_wrong'+str(j);jobs.append((label,q['ct']));kind[label]='legal_wrong_key';nc,cert=common.shuffle(q['ct'],str(seed)+':shuffle:'+str(j));label='tail'+str(round_id)+'_null'+str(j);jobs.append((label,nc));kind[label]='protected_shuffle'
        metas=batch(d,jobs);seal='TAIL_SEAL1239_'+str(round_id);dump(seal,dict(utc=utc(),rows=metas,answer_reveal=False));checkpoint('seal tail '+str(round_id)+' recovery and null outputs');pushed(seal)
        cases=[];nulls=[]
        for meta,(label,ct) in zip(metas,jobs):
            cs=candidates(d,meta) if meta['status']=='COMPLETE' else [];details=[]
            for c in cs:
                sig=sigma(d,c['key']);assert independent_decode(d,sig,ct)==c['plaintext'] and encode(d,sig,c['plaintext'])==ct;f=C.features(c['plaintext']);details.append(dict(key=c['key'],aliases=c['keys'],A27v3=f,text=[''.join(ABC[v] for v in row) for row in c['plaintext']],reencrypt=True))
            detail_path=G/'outputs'/('graded_'+label+'.json');write(detail_path,details)
            if kind[label]=='plant':
                truth=read(G/'answers'/(label+'.json'));correct=sum(a==b for x,y in zip(cs[0]['plaintext'],truth['plaintext']) for a,b in zip(x,y)) if cs else 0;cases.append(dict(label=label,correct=correct,total=1027,passed=correct>=1007,exact=correct==1027,legal_keys=sum(len(c['keys']) for c in cs),details=pin(detail_path)))
            else:
                accepted=sum(x['A27v3']['accepted_v3'] for x in details);nulls.append(dict(label=label,kind=kind[label],legal_keys=sum(len(c['keys']) for c in cs),distinct_texts=len(cs),accepted=accepted,details=pin(detail_path)));print('TAIL_NULL',round_id,label,accepted,[x['text'][0][:100] for x in details[:2]],flush=True)
        complete=all(m['status']=='COMPLETE' for m in metas);passed=complete and sum(x['passed'] for x in cases)>=3 and not any(x['accepted'] for x in nulls);grade='TAIL_GATE1239_'+str(round_id);dump(grade,dict(utc=utc(),design=d,passed=passed,complete=complete,cases=cases,nulls=nulls,all_selected_reencrypted=True));checkpoint('grade tail '+str(round_id)+' sealed gate');actual_rows=[]
        if passed:
            pushed(grade);actual=load_actual()+[('legal_wrong'+str(j),noise(d,str(seed)+':actualwrong:'+str(j))['ct']) for j in range(4)];metas=batch(d,[('tail'+str(round_id)+'_actual_'+label,ct) for label,ct in actual])
            for meta,(label,ct) in zip(metas,actual):
                cs=candidates(d,meta) if meta['status']=='COMPLETE' else [];details=[]
                for c in cs:
                    sig=sigma(d,c['key']);assert independent_decode(d,sig,ct)==c['plaintext'] and encode(d,sig,c['plaintext'])==ct;details.append(dict(key=c['key'],aliases=c['keys'],A27v3=C.features(c['plaintext']),text=[''.join(ABC[v] for v in row) for row in c['plaintext']],reencrypt=True))
                if label=='Eye' and any(x['A27v3']['accepted_v3'] for x in details):dump('ALERT1239',dict(round=round_id,candidates=details));raise RuntimeError('TIER2_READABLE_REPLAY_REQUIRED')
                actual_rows.append(dict(packet=label,nominal_keys=d['count'],distinct_namings=d['count'],legal_keys=sum(len(c['keys']) for c in cs) if meta['status']=='COMPLETE' else None,distinct_texts=len(cs),details=details,scan=meta));print('TAIL_ACTUAL',round_id,label,actual_rows[-1]['legal_keys'],flush=True)
        dump('TAIL_EYE1239_'+str(round_id),dict(utc=utc(),rows=actual_rows,gate=passed,Eye_calls=int(passed)));literal_trials(d,round_id);summary.append(dict(round=round_id,design=d,passed=passed,correct=[x['correct'] for x in cases],Eye_legal=next((x['legal_keys'] for x in actual_rows if x['packet']=='Eye'),None),keys=d['count'],prices=prices,admission=adm));dump('TAIL_SUMMARY1239',dict(utc=utc(),rows=summary));checkpoint('checkpoint tail '+str(round_id)+' exhaustive key-set results');round_id+=1
    dump('TAIL_CLOSE1239',dict(utc=utc(),rounds=round_id,remaining_before_research_stop=(STOP-dt.datetime.now(dt.timezone.utc)).total_seconds(),reason='Insufficient measured time for another complete admission/gate/Eye chain before the25minute closeout reserve; no new partial search launched.'));checkpoint('close absorbing tail within research-time reserve')
if __name__=='__main__':main()
