"""Blind within-state repair protocol; never opens planted answers."""
from ln1350_run import *

def name_block(p,key,B):
    # Current origin trajectories give a blind closure of disputed names, plus
    # slots used to emit the selected letters. Both ends of a naming swap free.
    N=set();iq=inverse(key['q']);n=p['n'];rs=p['readers']
    for cr,ct in zip(p['crib'],p['ciphertext']):
        deck=list(range(n))
        for x,y in zip(cr,ct):
            if x is None:break
            origin=deck[rs[x]]
            if key['q'][origin]!=y:N.update((origin,iq[y]))
            if x in B:N.update((origin,iq[y]))
            deck=[deck[(v+1)%n] for v in key['T'][x]]
    # Close under prefix naming conflicts, so no retained name blocks a freed one.
    return sorted(N)

def row_weights(p,out):
    # Worst unknown-position LM contributions, plus changed move entries on
    # conflicting known-card paths. Neither uses planted text or planted keys.
    n=p['n'];rs=p['readers'];key=out['key'];T=key['T'];weights=[0.]*p['a'];counts=[0]*p['a']
    tables=tables_for(p['language'])
    for cr,text,ct in zip(p['crib'],out['plaintext'],p['ciphertext']):
        for t,x in enumerate(text):
            if cr[t] is None:
                v=-float(tables[f'lp{min(4,t+1)}'][tuple(text[max(0,t-3):t+1])]);weights[x]+=v;counts[x]+=1
        known=next((i for i,x in enumerate(cr) if x is None),len(cr));iq=inverse(key['q'])
        for t in range(known):
            r=rs[cr[t]];changed=[]
            for j in range(t-1,-1,-1):
                x=cr[j]
                if T[x][r]!=r:changed.append(x)
                r=(T[x][r]+1)%n
            if r!=iq[ct[t]]:
                for x in set(changed):weights[x]+=8.;counts[x]+=1
    return [weights[x]/max(1,counts[x]) for x in range(p['a'])]

def block(p,out,rng,iteration):
    ks=[3,5,8,12];k=ks[(iteration+iteration//4)%len(ks)]
    # Three ranked blocks per uniform random block; rank ties by letter ID.
    if iteration%4==3:B=sorted(rng.sample(range(1,p['a']),k))
    else:
        w=row_weights(p,out);rank=sorted(range(1,p['a']),key=lambda x:(-w[x],x))
        # Include some exploration without depending on other saved restarts.
        core=rank[:max(1,k-2)];pool=[x for x in range(1,p['a']) if x not in core]
        B=sorted(core+rng.sample(pool,k-len(core)))
    return B,name_block(p,out['key'],B)

def timed_native(args,tag,cap,op=None):
    clock('launch_'+tag,True);fd=(G/'tmp'/(tag+'.log')).open('w');beg=time.monotonic()
    c=subprocess.Popen(args,stdout=fd,stderr=subprocess.STDOUT);event('LNS_CHILDREN',dict(event='launch',tag=tag,pid=c.pid,cap=cap))
    try:
        try:c.wait(timeout=cap)
        except subprocess.TimeoutExpired:c.kill()
    finally:
        if c.poll() is None:c.kill()
        c.wait();fd.close();event('LNS_CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,seconds=time.monotonic()-beg))
    assert c.returncode in (0,-9),(tag,(G/'tmp'/(tag+'.log')).read_text())
    return c.returncode

def anneal(p,current,tag,cap,seed):
    ni=G/'inputs'/(tag+'.native_input');no=G/'outputs'/(tag+'.native_output');warm=G/'inputs'/(tag+'.warm');native_input(p,ni)
    warm.write_text(' '.join(map(str,current['key']['q']+sum(current['key']['T'],[])))+'\n')
    timed_native([str(G/'search'),str(ni),str(G/f'lm_{p["language"]}.bin'),str(no),str(max(.01,cap-.5)),str(seed),str(warm)],tag,cap)
    if not no.exists():return current
    out=parse(no);assert legal(out['key'],p['n'],p['a']);return out

def readability(p,out):
    # Fixed before blind runs: physical decode + suffix conditional LM mean.
    unknown=[(row,t) for cr,row in zip(p['crib'],out['plaintext']) for t,x in enumerate(cr) if x is None]
    tables=tables_for(p['language'])
    score=sum(float(tables[f'lp{min(t+1,4)}'][tuple(row[max(0,t-3):t+1])]) for row,t in unknown)
    cert=certificate(p,out['key'],out['plaintext']);avg=score/max(1,len(unknown))
    return dict(certified=cert,unknown_LM=score,unknown_characters=len(unknown),unknown_mean=avg,readable=cert and avg>=-3.5)

def child(config_path):
    beg=time.monotonic();cfg=read(config_path);p=read(ROOT/cfg['packet']);current=read(ROOT/cfg['state'])
    # The null changes ciphertext under the same starting key. Always compute
    # its own objective/text before choosing blocks or comparing improvements.
    initial=projection(p,current['key'])
    current.update(plaintext=initial['text'],objective=initial['objective'],reader_hits=initial['reader_hits'],crib_hits=initial['crib_hits'],lm=lm_score(initial['text'],p['language']))
    best=current;rng=random.Random(cfg['seed']);iteration=0
    try:
        import ctypes
        ctypes.CDLL(None).pthread_set_qos_class_self_np(9,0)
    except (AttributeError,OSError):pass
    trace=[]
    def remain():return cfg['cap']-(time.monotonic()-beg)
    if cfg['arm']=='control':
        best=anneal(p,current,cfg['tag']+'_anneal',max(.1,remain()-1),cfg['seed'])
    else:
        while remain()>2:
            B,N=block(p,current,rng,iteration);tag=cfg['tag']+f'_i{iteration:02d}';sp=G/'inputs'/(tag+'_state.json');write(sp,current)
            rcfg=dict(tag=tag,packet=cfg['packet'],state=str(sp.relative_to(ROOT)),B=B,N=N,cap=min(20.,max(2.,remain()-61.)),seed=cfg['seed']+iteration)
            op=G/'outputs'/(tag+'.json');timed_native([str(G/'refill'),str(serialize(rcfg)),str(op),'keys'],tag,rcfg['cap'])
            data=read(op) if op.exists() else {};accepted=False
            # Refill survivors with complete valid suffixes are ranked by LM;
            # otherwise use1298's unchanged projected objective for the proposal.
            obj=data.get('certified_best') or data.get('best')
            if obj:
                proposal=asout(obj)
                if proposal['objective']>current['objective']:current=proposal;accepted=True
            if current['objective']>best['objective'] or certificate(p,current['key'],current['plaintext']):best=current
            rec=dict(iteration=iteration,B=B,N=N,status=data.get('status'),prefix_completions=data.get('prefix_completions',0),certified_completions=data.get('certified_completions',0),accepted=accepted,objective=current['objective'],seconds=time.monotonic()-beg)
            trace.append(rec);event('LNS_TRACE',dict(tag=cfg['tag'],**rec))
            if certificate(p,best['key'],best['plaintext']):break
            if remain()>2:
                current=anneal(p,current,tag+'_anneal',min(60.,remain()-1),cfg['seed']+10000+iteration)
                if current['objective']>best['objective'] or certificate(p,current['key'],current['plaintext']):best=current
            if certificate(p,best['key'],best['plaintext']):break
            iteration+=1
    result=dict(best,seconds=time.monotonic()-beg,trace=trace,readability=readability(p,best),config=cfg)
    assert result['seconds']<=cfg['cap']+.25
    write(G/'outputs'/(cfg['tag']+'_FINAL.json'),result)

def freeze():
    clock('stage2_freeze_before');s1=read(R/'STAGE1.json');assert s1['status']=='GO'
    # This protocol intentionally uses the same saved state in both arms. No
    # row pooling, other-run hints, answer reads or inherited annealer RNG state.
    rows=read(R/'REPLAY.json')['rows'];cases=[]
    for i,row in enumerate(rows):
        for arm in ('lns','control'):
            cases.append(dict(tag=row['tag']+'_'+arm,packet=row['input']['path'],state=row['state']['path'],arm=arm,seed=13502000+i*100+(arm=='control'),cap=900))
    p=read(ROOT/rows[3]['input']['path']);rng=random.Random(13502999)
    for b,(cr,ct) in enumerate(zip(p['crib'],p['ciphertext'])):
        k=next(i for i,x in enumerate(cr) if x is None);suffix=ct[k:]
        for trial in range(100000):
            rng.shuffle(suffix)
            if suffix[0]!=ct[k-1] and all(x!=y for x,y in zip(suffix,suffix[1:])):break
        else:raise RuntimeError('null shuffle generation failed')
        p['ciphertext'][b]=ct[:k]+suffix
    pp=G/'inputs/null_en1.json';write(pp,p)
    cases.append(dict(tag='null_en1_lns',packet=str(pp.relative_to(ROOT)),state=rows[3]['state']['path'],arm='lns',seed=13503000,cap=900))
    solvable=[r['blank_rows'] for r in s1['rows'] if r.get('certified_best',{}).get('certified')];assert max(solvable)>=12
    dump('FREEZE',dict(frozen_utc=utc(),synthetic_only=True,model='L1249 p29 A27; supplied readers; unknown names and moves;449/1027 known',sources=[pin(ROOT/f) for f in ('scripts/ln1350_run.py','scripts/ln1350_lns.py','scripts/ln1350_refill.cpp','scripts/tt1298_search.cpp')],binary=pin(G/'search'),refill_binary=pin(G/'refill'),cases=cases,original_states=[r['state'] for r in rows],null=pin(pp),workers=2,numerical_threads=1,cap_seconds=900,refill_cap_seconds=20,anneal_seconds=60,k_cycle=[3,5,8,12],k_index='(iteration + floor(iteration/4)) mod4; rotates k against random-block cadence',selection='three ranked blocks then one uniform block; ranking mean unknown LM cost with changed-site prefix-path penalties; keep k-2 top letters and2random; never pool states',name_rule='blank origins and currently named slots for known-prefix disagreements and reads of selected letters',refill='enumerate legal prefix completions until exhaustion or20s; preserve cap status; rank full physical survivors by frozen1298 LM; accept only improved1298 objective; otherwise projected-objective proposal',readability='exact legal nine-message physical certificate AND unknown-position conditional four-gram mean >= -3.5',success='LNS certificates>=2/6, control certificates strictly fewer, null unreadable; record>=1007correct and exact equivalent re-encryption separately',stage3='Only on Stage2 GO with>=4500s remaining. Fresh protocol must be separately frozen and committed before generation; synthetic only.',worker_hours_stage2_max=len(cases)*900/3600))
    checkpoint('freeze blind LNS versus unchanged continuation')

def run():
    clock('stage2_before');freeze=read(R/'FREEZE.json')
    for receipt in freeze['sources']+[freeze['binary'],freeze['refill_binary']]:assert pin(ROOT/receipt['path'])==receipt
    pending=freeze['cases'][:];active=[];records=[]
    try:
        while pending or active:
            while pending and len(active)<2:
                cfg=pending.pop(0);clock('worker_'+cfg['tag'],True);cp=G/'inputs'/(cfg['tag']+'_JOB.json');write(cp,cfg)
                fd=(G/'tmp'/(cfg['tag']+'_controller.log')).open('w');beg=time.monotonic();c=subprocess.Popen([PY,'-B',__file__,'child',str(cp)],stdout=fd,stderr=subprocess.STDOUT);active.append((c,cfg,fd,beg));event('LNS_WORKERS',dict(event='launch',tag=cfg['tag'],pid=c.pid))
            for item in active[:]:
                c,cfg,fd,beg=item
                if c.poll() is None and time.monotonic()-beg>cfg['cap']+15:raise RuntimeError('worker watchdog; inspect owned nested child')
                if c.poll() is None:continue
                c.wait();fd.close();active.remove(item);event('LNS_WORKERS',dict(event='reap',tag=cfg['tag'],pid=c.pid,returncode=c.returncode,seconds=time.monotonic()-beg))
                assert c.returncode==0,(cfg['tag'],(G/'tmp'/(cfg['tag']+'_controller.log')).read_text()[-4000:])
                op=G/'outputs'/(cfg['tag']+'_FINAL.json');event('LNS_SEALS',dict(tag=cfg['tag'],output=pin(op)));out=read(op)
                p=read(ROOT/cfg['packet']);proj=projection(p,out['key']);assert proj['text']==out['plaintext'];assert abs(proj['objective']-out['objective'])<1e-7
                row=dict(tag=cfg['tag'],arm=cfg['arm'],seconds=out['seconds'],readability=readability(p,out),iterations=len(out['trace']),output=pin(op))
                if not cfg['tag'].startswith('null'):
                    answer=next(r['answer']['path'] for r in read(R/'REPLAY.json')['rows'] if r['state']['path']==cfg['state']);row.update(grade(p,read(ROOT/answer),out))
                write(R/(cfg['tag']+'_FINAL.json'),row);records.append(row);print(json.dumps(row),flush=True)
            if active:time.sleep(1)
    finally:
        # Every worker owns one timed/reaped native child. Do not kill a worker
        # while its child is live: allow its bounded native deadline to finish.
        for c,cfg,fd,beg in active:
            c.wait(timeout=cfg['cap']+20);fd.close()
    en=[r for r in records if not r['tag'].startswith('null')];null=next(r for r in records if r['tag'].startswith('null'));l=sum(r['certified'] for r in en if r['arm']=='lns');c=sum(r['certified'] for r in en if r['arm']=='control');go=l>=2 and c<l and not null['readability']['readable']
    dump('STAGE2',dict(status='GO' if go else 'STOP',lns_certified=l,control_certified=c,runs_per_arm=6,null=null,rows=records,awake_seconds=clock('stage2_after')))
    checkpoint('Stage 2 '+('GO' if go else 'STOP'))

if __name__=='__main__':
    if sys.argv[1]=='child':child(sys.argv[2])
    else:globals()[sys.argv[1]]()
