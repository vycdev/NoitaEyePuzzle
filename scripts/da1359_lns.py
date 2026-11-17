"""GO-only1350v2 refills with a frozen cross-restart block selector."""
import da1359_common as c
from da1359_common import *
from da1359_select import selectors

def selected_block(p,out,rng,iteration):
    cfg=c.ACTIVE_JOB;tag=cfg['tag']+f'_select{iteration:02d}'
    remain=cfg['cap']-(time.monotonic()-c.ACTIVE_STARTED)
    if remain<8 and hasattr(c,'LAST_BLOCK'):
        return c.LAST_BLOCK
    native=G/'inputs'/(tag+'.txt');dest=G/'outputs'/(tag+'.json')
    c.suffix_input(p,out['key'],native)
    cap=max(.1,min(180.,remain-6.))
    timed([G/'suffix',native,G/f'lm_{p["language"]}.bin',dest,str(cap),'1'],tag,cap+1)
    evidence=read(dest);cfB=[-1e99]*p['a'];cfN=[-1e99]*p['n']
    for row in evidence['rows']:cfB[row['letter']]=row['delta']
    for r,s,delta in evidence['name_pairs']:
        cfN[r]=max(cfN[r],delta);cfN[s]=max(cfN[s],delta)
    others=[read(ROOT/path)['key'] for path in cfg['references']]
    result=selectors(out['key'],others,cfB,cfN)['blocks'][cfg['selector']]
    event('LNS_SELECTIONS',dict(tag=cfg['tag'],iteration=iteration,evidence=pin(dest),B=result['B'],N=result['N']))
    c.LAST_BLOCK=(result['B'],result['N'])
    return c.LAST_BLOCK

def worker(config_path):
    # AST-load unchanged loop/native helpers into task-owned globals. No old
    # common module is imported and no historical directory can receive writes.
    for path,names in [('ln1350_lns.py',{'timed_native','anneal'}),
                       ('sl1357_select.py',{'suffix_input'}),
                       ('ln1350_lns_v2.py',{'full_child'})]:c.defs(ROOT/'scripts'/path,names)
    c.ACTIVE_JOB=read(config_path);c.ACTIVE_STARTED=time.monotonic()
    c.block=selected_block
    c.full_child(config_path)

def prepare():
    # This budget detail must be committed while all new restart outputs are
    # still ungraded. Eight900s arms take four waves; the null gets540s, leaving
    #60s orchestration margin inside the4200s Stage2 ceiling. Fresh v2 controls
    #are optional and do not fit that worst-case ceiling on two workers.
    clock('stage2_implementation_freeze')
    assert not (R/'STAGE1.json').exists()
    src=ROOT/'generated/sl1357/suffix';expected=read(ROOT/'results/suffixloc_1357_20261117/FREEZE.json')['binary']
    assert pin(src)==expected
    shutil.copyfile(src,G/'suffix');(G/'suffix').chmod(0o755)
    dump('STAGE2_FREEZE',dict(frozen_utc=utc(),script=pin(Path(__file__)),suffix=pin(G/'suffix'),
                            native_loop=pin(ROOT/'scripts/ln1350_lns_v2.py'),selector=pin(ROOT/'scripts/da1359_select.py'),
                            row_language_max_seconds=180,selection_included_in_state_cap=True,
                            state_cap_seconds=900,null_cap_seconds=540,stage_cap_seconds=4200,
                            budget='8states900s=3600s two-worker wall; null540s;60s overhead margin. Reuse six1350v2 controls; fresh controls not scheduled unless space opens.',
                            changes='Replace only block() in1350full_child. Fixed independent restart panel, recompute disagreement+single-changeLM scores at each iteration; retain last block in final<8s to reserve refill/reaping time. All other loop, acceptance,certificate,readability,20srefill,60sanneal rules unchanged.',
                            control='historical1350v2 two ofsix>=98%; fresh controls optional, unrun if stage cap prevents them'))
    checkpoint('freeze GO-only selector LNS implementation and null budget',extras=['scripts/da1359_lns.py','scripts/da1359_select.py','scripts/da1359_evaluate.py'])

def run():
    clock('stage2_before',True);start=time.monotonic();s1=read(R/'STAGE1.json');assert s1['GO']
    frozen=read(R/'STAGE2_FREEZE.json')
    for field in ('script','suffix','native_loop','selector'):assert pin(ROOT/frozen[field]['path'])==frozen[field]
    f=read(R/'FREEZE.json');seals=read(R/'STAGE1_SEALS.json');jobs=[]
    for i,s in enumerate(f['states']):
        blockseal=next(z for z in seals['rows'] if z['tag']==s['tag'] and z['K']==3)
        pp=next(p for p in seals['panels'] if p['packet']==s['packet'])
        refs=[m['path'] for tag in blockseal['references'] for m in pp['members'] if m['tag']==tag]
        jobs.append(dict(tag=s['tag']+'_disagree',packet=s['packet'],state=s['state'],selector=s1['winner'],references=refs,seed=135930000+i*100,cap=900))
    nullstate=f['states'][3];en1=next(p for p in seals['panels'] if p['plant']=='en1_r716')
    jobs.append(dict(tag='null_en1_disagree',packet='generated/ln1350/inputs/null_en1.json',state=nullstate['state'],selector=s1['winner'],references=[m['path'] for m in en1['members'] if m['path']!=nullstate['state']],seed=135931000,cap=540))
    dump('STAGE2_JOBS',dict(jobs=jobs,start_monotonic=start,control='six historical1350v2 arms, fresh controls unrun unless time permits'))
    active=[];pending=jobs[:];done=[]
    try:
        while pending or active:
            while pending and len(active)<2:
                cfg=pending.pop(0);clock('lns_'+cfg['tag'],True)
                assert time.monotonic()-start+cfg['cap']<4190
                cp=G/'inputs'/(cfg['tag']+'_JOB.json');write(cp,cfg);fd=(G/'tmp'/(cfg['tag']+'_worker.log')).open('w');beg=time.monotonic()
                proc=subprocess.Popen([PY,'-B',__file__,'worker',str(cp)],stdout=fd,stderr=subprocess.STDOUT)
                active.append((proc,cfg,fd,beg));event('LNS_WORKERS',dict(event='launch',tag=cfg['tag'],pid=proc.pid))
            for item in active[:]:
                proc,cfg,fd,beg=item
                if proc.poll() is None:
                    assert time.monotonic()-beg<cfg['cap']+15
                    continue
                proc.wait();fd.close();active.remove(item);event('LNS_WORKERS',dict(event='reap',tag=cfg['tag'],pid=proc.pid,returncode=proc.returncode,seconds=time.monotonic()-beg))
                assert proc.returncode==0,(cfg['tag'],(G/'tmp'/(cfg['tag']+'_worker.log')).read_text()[-3000:])
                op=G/'outputs'/(cfg['tag']+'_FINAL.json');done.append(dict(tag=cfg['tag'],output=pin(op)));event('LNS_SEALS',done[-1])
            if active:time.sleep(2)
    finally:
        for proc,cfg,fd,beg in active:proc.wait(timeout=max(1,cfg['cap']+20-(time.monotonic()-beg)));fd.close()
    dump('STAGE2_SEALS',dict(rows=done,all_outputs_sealed_before_grading=True))
    checkpoint('seal GO selector LNS outputs',extras=['scripts/da1359_lns.py','scripts/da1359_select.py','scripts/da1359_evaluate.py'])
    records=[]
    for cfg in jobs:
        op=G/'outputs'/(cfg['tag']+'_FINAL.json');out=read(op);p=read(ROOT/cfg['packet']);pr=projection(p,out['key'])
        assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
        rec=dict(tag=cfg['tag'],output=pin(op),seconds=out['seconds'],readability=readability(p,out))
        if not cfg['tag'].startswith('null'):
            original=next(s for s in f['states'] if s['state']==cfg['state']);ans=read(ROOT/original['answer'])
            rec.update(grade(p,ans,out));rec['residuals_equivalent']=rec['certified'] and certificate(p,ans['key'],ans['plaintext']) and physical(out['plaintext'],out['key'],29)==p['ciphertext']
            rec['pass_rule']=rec['correct']>=1007 and rec['residuals_equivalent']
        records.append(rec)
    plants=records[:-1];null=records[-1];passes=sum(r['pass_rule'] for r in plants)
    go=passes>=4 and passes>2 and not null['readability']['readable'] and not null['readability']['certified']
    dump('STAGE2',dict(status='GO' if go else 'STOP',GO=go,certificates=passes,attempts=8,rows=records,
                      control=dict(certificates=2,attempts=6,fresh_control_attempts=0,source=pin(ROOT/'results/lnsrepair_1350_20261117/STAGE2_V2.json')),
                      seconds=time.monotonic()-start,awake_seconds=clock('stage2_after')))
    checkpoint('Stage 2 '+('GO' if go else 'STOP'),extras=['scripts/da1359_lns.py','scripts/da1359_select.py','scripts/da1359_evaluate.py'])

if __name__=='__main__':
    if sys.argv[1]=='worker':worker(sys.argv[2])
    else:globals()[sys.argv[1]]()
