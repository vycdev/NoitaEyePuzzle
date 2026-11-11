"""Timed two-worker puzzle pilot, independent grading and frozen job rule."""
from tt1298_common import *
import numpy as np
defs(ROOT/'scripts/tq1283_model.py',{'lm_score','source','Union'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'parse'},globals())
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection'},globals())
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
JOB_RULE='let gap(t) = true LM - best LM at time t. A rung qualifies if (a) in both seeds gap(2,400 s) <= 0.6 x gap(300 s), and (b) a least-squares line of gap against log2(t) over 300-2,400 s, taken from the slower seed, reaches 0 by 14 worker-hours; or if any pilot run returns a certified legal key with at least 1,007/1,027 correct. If several rungs qualify, the job uses the one with the fewest known letters. If none qualifies, request no job.'
def selected(a,b):
    if a is None:return b
    if a['certificate']!=b['certificate']:return b if b['certificate'] else a
    field='lm' if a['certificate'] else 'objective'
    return b if b[field]>a[field] else a
def grade(p,ans,out):
    cert=certificate(p,out['key'],out['plaintext']);assert cert==out['certificate']
    proj=projection(p,out['key']);assert proj['text']==out['plaintext'] and abs(proj['objective']-out['objective'])<1e-7
    if cert:assert physical(out['plaintext'],out['key'],29)==p['ciphertext']
    lm=lm_score(out['plaintext'],p['language']);assert abs(lm-out['lm'])<1e-7
    return dict(LM=lm,gap=lm_score(ans['plaintext'],p['language'])-lm,correct=sum(x==y for rr,tt in zip(ans['plaintext'],out['plaintext']) for x,y in zip(rr,tt)),names=sum(x==y for x,y in zip(ans['key']['q'],out['key']['q'])),legal=cert,legal_move_table=legal(out['key'],29),reader_hits=out['reader_hits'],crib_hits=out['crib_hits'])
def launch(specs,cap=1200,segment=1):
    children=[]
    try:
        for s in specs:
            tag=s['tag'];clock('launch',solver=True,tag=tag,segment=segment)
            op=G/'outputs'/f'{tag}_seg{segment}.json';assert not op.exists()
            fd=op.with_suffix('.log').open('w');start=time.monotonic();env=os.environ.copy();env['TT1298_STARTED_MONO']=str(start)
            args=[PY,'-B','scripts/tt1298_child.py',str(G/'inputs'/(s['input']+'.json')),str(op),str(cap),str(s['seed']+100000*(segment-1))]
            if segment>1 and segment%2:args.append(str(G/'outputs'/(tag+'_best.json')))
            c=subprocess.Popen(args,stdout=fd,stderr=subprocess.STDOUT,env=env)
            children.append(dict(tag=tag,c=c,fd=fd,start=start,op=op,spec=s));event('CHILDREN',dict(event='launch',tag=tag,segment=segment,pid=c.pid,cap=cap))
        assert len(children)<=2
        while any(x['c'].poll() is None for x in children):
            for x in children:
                if x['c'].poll() is None and time.monotonic()-x['start']>cap:x['c'].terminate()
            time.sleep(1)
        for x in children:
            rc=x['c'].wait();x['fd'].close();event('CHILDREN',dict(event='reap',tag=x['tag'],segment=segment,pid=x['c'].pid,returncode=rc,seconds=time.monotonic()-x['start']))
            assert rc==0 and x['op'].exists(),('CHILD_FAILED',x['tag'],str(x['op'].with_suffix('.log')))
        seal=[dict(tag=x['tag'],output=pin(x['op'])) for x in children]
        dump('SEAL_'+str(segment)+'_'+'_'.join(s['tag'] for s in specs),dict(utc=utc(),rows=seal))
        for x in children:
            s=x['spec'];p=read(G/'inputs'/(s['input']+'.json'));ans=read(G/'answers'/(s['input']+'.json'));out=read(x['op']);bp=G/'outputs'/(s['tag']+'_best.json');best=read(bp) if bp.exists() else None
            trajectory_path=R/(s['tag']+'_TRAJECTORY.json');rows=read(trajectory_path)['rows'] if trajectory_path.exists() else []
            stem=x['op'].with_suffix('');native=Path(str(stem)+'.native_output')
            for t in range(150,int(cap),150):
                sample=Path(str(native)+'.at'+str(t))
                if not sample.exists():continue
                v=parse(sample);v['certificate']=certificate(p,v['key'],v['plaintext']);v=selected(best,v)
                rows.append(dict(t=1200*(segment-1)+t,**grade(p,ans,v)))
            best=selected(best,out);write(bp,best);rows.append(dict(t=1200*(segment-1)+cap,**grade(p,ans,best)))
            dump(s['tag']+'_TRAJECTORY',dict(spec=s,rows=rows,selected_state='Unchanged penalized-objective incumbent; complete certificates take priority, then LM. Not an LM-only search.',true_LM=lm_score(ans['plaintext'],p['language'])))
            if s.get('rung')=='null':
                f=features(best['plaintext']);ind=independent_features(best['plaintext']);assert all(abs(f[k]-ind[k])<1e-7 for k in f)
                dump('NULL_SEGMENT_'+str(segment),dict(certificate=best['certificate'],readability_A27v3=f,FI_validated=False))
                assert not best['certificate'] and not f['accepted_v3'],'NULL_CERTIFICATE_OR_READABLE_PROJECTION'
        return children
    finally:
        for x in children:
            if x['c'].poll() is None:x['c'].terminate();x['c'].wait(timeout=15)
            x['fd'].close()
def stage0():
    clock('stage0_replay_before');assert read(R/'STAGE0_PRECHECK.json')['status']=='PASS'
    launch([dict(tag='stage0_en50',input='p29_en_known50',seed=1283)])
    row=read(R/'stage0_en50_TRAJECTORY.json')['rows'][-1]
    dump('STAGE0',dict(status='PASS',pins_and_roundtrips='PASS',reference_correct=691,reference_LM=-4254.8,replay=row,exact_reproduction=row['correct']==691 and abs(row['LM']+4254.8)<.1,reference_EN50_correct_spread=[668,713],in_reference_correct_spread=668<=row['correct']<=713,limit='Single-thread, time-limited heuristic: changing wall-time throughput can change iteration count and the 120s smoother restart reached; no deterministic cross-load guarantee. Search decisions and RNG law unchanged.'))
    clock('stage0_after');checkpoint('stage0 pins round trips and instrumented replay')
def freeze():
    clock('stage1_before');assert read(R/'STAGE0.json')['status']=='PASS'
    # Rebuild in the explicitly local compiler scratch/cache environment.
    subprocess.run(['clang++','-O3','-std=c++17','scripts/tt1298_search.cpp','-o',str(G/'search')],check=True,timeout=120)
    model();readability=read(ROOT/'results/tcladder_1283_20261110/READABILITY.json')
    assert pin(G/'lm27.npy')['sha256']==readability['table']['sha256']
    dump('READABILITY',dict(origin=pin(ROOT/'results/tcladder_1283_20261110/READABILITY.json'),table=pin(G/'lm27.npy'),FI_limit=readability['FI_limit']))
    specs=[dict(tag=f'{rung}_seed{i}',input=ip,seed=1298000+i,rung=rung,known=known) for rung,ip,known in [('en0','p29_en',0),('fi25','fi25',257),('en50','p29_en_known50',511)] for i in (1,2)]
    null=dict(tag='fi25_shuffle',input='fi25_shuffle',seed=1298010,rung='null',known=257)
    dump('PROTOCOL',dict(frozen_utc=utc(),start_utc=START.isoformat(),job_rule=JOB_RULE,long_run_form='Back-to-back inclusive 1200s calls; segment1 uses original initialization; odd segments>=3 warm-start from retained best; every even segment uses a fresh restart instead; retain the better under original certificate/objective selection. Original internal 100k-proposal reheat and 3-best/1-fresh cycle unchanged. Each fresh known-prefix call retains <=120s/480-iteration smoother and exact rounding. 3s end reserve unchanged.',pilot=specs,null=null,segments=2,segment_seconds=1200,workers=2,seed_rule='Both smoother and native RNG use listed seed+100000*(segment-1); original replay uses1283.',selection='Best LM in the job rule means LM of the unchanged selected best-score state, with certificate priority; trajectory logs every150 inclusive seconds. Final3s release reserve holds the final candidate through nominal segment endpoint.',known25='257 prefix characters: floor(length/4) per message, then add four prefix cells by decreasing fractional remainder, message index breaks ties; no hidden suffix or true names supplied.',slower_seed='Seed with larger gap at2400; ties larger gap300 then seed number. OLS uses all150s snapshots from300 through2400 inclusive. Nonnegative slope has no finite crossing unless gap already<=0.',pins=[pin(p) for p in sorted((ROOT/'scripts').glob('tt1298*'))],binary=pin(G/'search'),original_protocol=pin(OLD/'PROTOCOL.json'),LM=read(R/'LM.json'),owner_gate_credit=0,p83_credit=0,null_readability='1283 frozen A27v3; on FI diagnostic only, v4 ready:false. Stop on any null certificate or accepted projection. No validated FI readable-null claim.',fresh_job='Only if rule qualifies:4 fresh source-disjoint plants(2EN2FI),2nulls,14worker-hours/case,at most2workers; answers never opened by job;48h request.'))
    checkpoint('freeze time scaling protocol before pilots')
    # Dev inputs are regenerated only after the freeze; answers are permitted dev material.
    p=read(G/'inputs/p29_fi.json');ans=read(G/'answers/p29_fi.json')
    def crib25(pt):
        counts=[n//4 for n in L]
        for i in sorted(range(9),key=lambda i:(-(L[i]%4),i))[:257-sum(counts)]:counts[i]+=1
        return [[x if t<counts[b] else None for t,x in enumerate(rr)] for b,rr in enumerate(pt)]
    p['crib']=crib25(ans['plaintext']);assert sum(x is not None for rr in p['crib'] for x in rr)==257
    write(G/'inputs/fi25.json',p);write(G/'answers/fi25.json',ans)
    b=next(b for b in read(R/'SOURCES.json')['books'] if b['id']==ans['book']);seed=1283060029012
    pt,draws=source((ROOT/b['body']['path']).read_text(),seed,True);key,tries=keygen(seed+10**13,29)
    p=dict(n=29,a=27,readers=readers(29),ciphertext=encrypt(pt,key,29),crib=crib25(pt),language='fi')
    write(G/'inputs/fi25_shuffle.json',p);write(G/'answers/fi25_shuffle.json',dict(key=key,plaintext=pt,seed=seed,draw_offsets=draws))
    dump('PILOT_INPUTS',dict(rows=[dict(tag=s['tag'],input=pin(G/'inputs'/(s['input']+'.json')),answer=pin(G/'answers'/(s['input']+'.json'))) for s in specs+[null]]));clock('stage1_after')
def verdict():
    protocol=read(R/'PROTOCOL.json');rungs=[];allruns=[]
    for rung in ('en0','fi25','en50'):
        runs=[]
        for s in protocol['pilot']:
            if s['rung']!=rung:continue
            tr=read(R/(s['tag']+'_TRAJECTORY.json'));d={v['t']:v for v in tr['rows']};xs=np.array([math.log2(t) for t in sorted(d) if 300<=t<=2400]);ys=np.array([d[t]['gap'] for t in sorted(d) if 300<=t<=2400]);slope,intercept=np.polyfit(xs,ys,1)
            exponent=-intercept/slope if slope<0 else None;cross=2.**exponent if exponent is not None and exponent<1000 else None
            rr=dict(tag=s['tag'],rung=rung,seed=s['seed'],gap300=d[300]['gap'],gap2400=d[2400]['gap'],gap_ratio=d[2400]['gap']/d[300]['gap'],nats_per_doubling=-float(slope),crossing_worker_seconds=cross,**{k:d[2400][k] for k in ('correct','names','legal','LM')});runs.append(rr);allruns.append(rr)
        slower=max(runs,key=lambda r:(r['gap2400'],r['gap300'],r['seed']));a=all(r['gap2400']<=.6*r['gap300'] for r in runs);b=slower['crossing_worker_seconds'] is not None and slower['crossing_worker_seconds']<=14*3600;recovered=any(r['legal'] and r['correct']>=1007 for r in runs)
        rungs.append(dict(rung=rung,condition_a=a,condition_b=b,slower_seed=slower['seed'],qualifies=(a and b) or recovered,certified_recovery_override=recovered,runs=runs))
    ns=protocol['null'];out=read(G/'outputs'/(ns['tag']+'_best.json'));f=features(out['plaintext']);ind=independent_features(out['plaintext']);assert all(abs(f[k]-ind[k])<1e-7 for k in f)
    null=dict(certificate=out['certificate'],readability_A27v3=f,FI_validated=False,stop_bug=out['certificate'] or f['accepted_v3']);assert not null['stop_bug'],'NULL_CERTIFICATE_OR_READABLE_PROJECTION'
    passing=[r for r in rungs if r['qualifies']];chosen=min(passing,key=lambda r:next(s['known'] for s in protocol['pilot'] if s['rung']==r['rung']))['rung'] if passing else None
    dump('VERDICT',dict(rungs=rungs,runs=allruns,null=null,chosen_rung=chosen,job_requested=False));return chosen
def pilot():
    clock('stage2_before');protocol=read(R/'PROTOCOL.json')
    for i in range(0,6,2):
        pair=protocol['pilot'][i:i+2]
        for seg in (1,2):launch(pair,segment=seg)
        clock('stage2_pair_after',rung=pair[0]['rung']);checkpoint('pilot '+pair[0]['rung']+' two seeds two segments')
    for seg in (1,2):launch([protocol['null']],segment=seg)
    chosen=verdict();clock('stage2_after');checkpoint('pilot null and frozen qualifying verdict');print(json.dumps(dict(chosen_rung=chosen)))
if __name__=='__main__':globals()[sys.argv[1]]()
