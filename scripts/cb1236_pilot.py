"""Fresh reserved-source pilot, output sealing before exact-answer grading."""
from cb1236_common import *
from cb1236_bank import tie_filter,errors,history_collisions,segment_shuffle
from cb1236_sources import source_packet
from cb1236_model import config,draw,encode,replay,legal,result_key,check
from cb1236_runtime import Native,fullcrib
from cb1236_prefilter import prefilter

def runner_tick():
    from cb1236_collect import watch,collect,submit,acceptance
    s=watch()
    if 'cribrecap_job_1235 finished,'in s and not(R/'JOBCOLLECT1236.json').exists():
        collect()
        try:submit()
        except Exception as e:
            dump('JOB_STATUS1236',dict(utc=utc(),status='VERIFICATION_FAILED_NO_SUBMISSION',submitted=False,accepted=False,reason=repr(e)));checkpoint('stage2 draft verification failed no submission')
    if (R/'JOB_STATUS1236.json').exists():
        x=read(R/'JOB_STATUS1236.json')
        if x.get('submitted') and not x.get('accepted'):acceptance()

def build():
    setup();clock('stage3b_build');pushed('FREEZE_BANK1236');f=read(R/'FREEZE_BANK1236.json');cfg=config(6);specs=[];true_kept=[]
    for i,seed in enumerate(f['pilot']['seeds']):
        lang='EN'if i%2==0 else'FI'
        for j in range(1000):
            draw_seed=612360300000+i*1000+j;pt,prov=source_packet(lang,draw_seed);opening=[''.join(ABC[a]for a in row[:12])for row in pt]
            if not errors(opening) and not history_collisions(opening):break
        else:raise RuntimeError(('SOURCE_REJECTION_EXHAUSTED',i))
        tf=tie_filter(opening);fulltf=tie_filter(pt,True);true_kept.append(tf['kept']);assert fulltf['kept']
        key,sig=draw(seed,cfg);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
        write(G/f'answers/pilot{i}.json',dict(plaintext=pt,key=key,sigma=sig,config=cfg,provenance=prov,seed=seed,source_seed=draw_seed,language=lang))
        decoy,n=segment_shuffle(opening,612360100000+i)
        for kind,letters in [('true',opening),('decoy',decoy)]:
            pf=prefilter(ct,[[ABC.index(c)for c in s]for s in letters]);assert kind!='true'or pf['status']=='SURVIVES'
            specs.append(dict(id=f'{kind}_{i}',kind=kind,plant=i,language=lang,ct=ct,letters=letters,tie_filter=tie_filter(letters),prefilter=pf))
    write(G/'inputs/pilot_specs.json',specs)
    dump('PILOT_INPUT_SEAL1236',dict(utc=utc(),specs=pin(G/'inputs/pilot_specs.json'),answers=[pin(G/f'answers/pilot{i}.json')for i in range(8)],true_prefilter_kept=sum(true_kept),no_answer_grading=True))

def run():
    setup();clock('stage3b_start');started=dt.datetime.now(dt.timezone.utc);end=started+dt.timedelta(seconds=1500);end=min(end,START+dt.timedelta(hours=3,minutes=15))
    if not(G/'inputs/pilot_specs.json').exists():build()
    specs=read(G/'inputs/pilot_specs.json');statepath=G/'pilot_state.json';outs=read(statepath)if statepath.exists()else{};unrun=[];cfg=config(6)
    for s in specs:
        if s['id']in outs:continue
        runner_tick();clock('stage3b_call');disk('stage3b_call')
        if(end-dt.datetime.now(dt.timezone.utc)).total_seconds()<126:unrun=[q['id']for q in specs if q['id']not in outs];break
        if s['prefilter']['status']=='UNSAT':o=dict(status='UNSAT',source='frozen_sound_prefilter')
        else:
            child=Native(dict(config=cfg,ct=s['ct'],crib=fullcrib(s['letters'])),120,'pilot_'+s['id'])
            try:
                while not child.poll():time.sleep(.5)
                assert child.resource['reason']in('EXIT','TIME');o=child.output;event('CHILDREN1236',child.resource)
            finally:child.stop()
        check(o,cfg,s['ct']);outs[s['id']]=o;write(statepath,outs);print(s['id'],o['status'],o.get('seconds'),flush=True)
    seal=G/'outputs/pilot_seal.json';write(seal,outs);dump('PILOT_OUTPUT_SEAL1236',dict(utc=utc(),outputs=pin(seal),before_answer_grading=True,unrun=unrun))
    checkpoint('stage3b allpilot outputs sealed before answers')
    from cb1236_readability import score
    rows=[]
    for s in specs:
        o=outs.get(s['id']);r=dict(id=s['id'],kind=s['kind'],plant=s['plant'],language=s['language'],status=o['status']if o else'UNRUN',exact=False,qualifier=False)
        if o and o['status']=='SAT':
            check(o,cfg,s['ct']);assert list(map(len,o['plaintext']))==L
            assert pin(ROOT/o['output']['path'])==o['output']
            from cb1236_collect import replay as independent_replay
            assert independent_replay(o)==s['ct']
            a=read(G/f'answers/pilot{s["plant"]}.json');correct=sum(x==y for u,v in zip(o['plaintext'],a['plaintext'])for x,y in zip(u,v));eq=legal(cfg,result_key(o),o['sigma'])and replay(cfg,result_key(o),o['sigma'],o['plaintext'])==s['ct'];assert eq
            sf=score(o['plaintext']);r.update(correct=correct,exact=correct==1027,equivalence_certified=True,independent_physical_reencryption=True,A27_v3=sf,qualifier=correct>=1007 or bool(sf['accepted_v3']))
        rows.append(r)
    exact=sum(r['kind']=='true'and r['exact']for r in rows);dq=sum(r['kind']=='decoy'and r['qualifier']for r in rows);kept=read(R/'PILOT_INPUT_SEAL1236.json')['true_prefilter_kept'];powered=kept==8 and exact>=6 and dq==0 and not unrun
    dump('PILOT1236',dict(utc=utc(),status='POWERED'if powered else'BANK_UNPOWERED',true_prefilter_kept=kept,true_exact=exact,decoy_qualifiers=dq,rows=rows,seconds=(dt.datetime.now(dt.timezone.utc)-started).total_seconds(),unrun=unrun,all_outputs_sealed_before_answers=True,gate_credit=False))
    checkpoint('stage3b freshpilot '+('POWERED'if powered else'BANK_UNPOWERED'))

if __name__=='__main__':run()
