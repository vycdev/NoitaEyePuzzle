"""Resolve the passing P1 rung,gate once,or record the required cost draft."""
from ss1062_common import *

def freeze_gate():
    clock('stage3_before_gate_freeze');pilot=read(R/'P1_PILOT1062.json');baseline=next(x['owner_passes'] for x in pilot['arms'] if x['arm']=='baseline24')
    passing=[x['arm'] for x in pilot['arms'] if x['arm']!='baseline24' and x['null_emissions']==0 and (x['owner_passes']>=3 or x['owner_passes']>=baseline+2)]
    if not passing:
        write(R/'P1_STAGE3_STATUS1062.json',dict(status='NOT_AUTHORIZED',reason='No marks arm met the prospective MARKS_GAIN pilot rule.',pilot=pin(R/'P1_PILOT1062.json')))
        write(R/'P1_STAGE4_STATUS1062.json',dict(status='NOT_AUTHORIZED',eye_calls=0,reason='No qualifying pilot rung; owner gate not run.'))
        clock('stage3_and4_not_authorized');return False
    rung='marks0' if 'marks0' in passing else 'marks24'
    f=read(R/'P1_PILOT_FREEZE1062.json');f.update(phase='fresh_gate',before_plants=True,books=f['gate_books'],arms=[rung],selected_rung=rung,
       pilot=pin(R/'P1_PILOT1062.json'),source_seeds='1062600000+i',key_seeds='1062610000+i',null_seeds='1062620000+i',marks_seeds='1062630000+i',search_seeds='1062600000+i',success_rule='Same owner rule,>=3of4fresh recoveries;four nulls0legal emissions. Frozen P1 cap and sparse-crib model unchanged.')
    write(R/'P1_GATE_FREEZE1062.json',f);checkpoint('freeze fresh P1 mark owner gate at selected passing rung');return True

def after_gate():
    clock('stage4_p1_before')
    gate=read(R/'P1_GATE1062.json')
    if gate['verdict']!='GATE_PASS':
        write(R/'P1_STAGE4_STATUS1062.json',dict(status='NOT_AUTHORIZED',eye_calls=0,reason='Fresh P1 marks gate failed.'));return
    rung=read(R/'P1_GATE_FREEZE1062.json')['selected_rung']
    if rung=='marks0':return eye0()
    write(R/'REQUEST_DRAFT_1062.json',dict(status='DRAFT_ONLY_NOT_SUBMITTED',gate=pin(R/'P1_GATE1062.json'),rung=rung,
       requested_work='Exactly one frozen P1 Eye run after removing28/35,with14space-after cribs and four matched nulls first;no tuning.',
       menu='Frozen1051[24,24,0,...]menu,verbatim;pin exact menu metadata and regenerate missing public source menu before execution.',
       frozen_budget_per_call_seconds=300,cap_seconds=1500,
       reason='The nonzero-opening menu needs five packets times every eligible entry at300seconds;even two entries consume the entire two-worker25minute search capacity before overhead. Task directs a draft instead of this larger Eye run.',eye_calls=0))
    write(R/'P1_STAGE4_STATUS1062.json',dict(status='REQUEST_DRAFT',eye_calls=0,request=pin(R/'REQUEST_DRAFT_1062.json')))
    clock('stage4_p1_draft_complete');checkpoint('record P1 Eye cost draft under25minute stage limit')

def eye0():
    from ss1062_prun import default,portfolio,verify
    from ss1062_pcampaign import null
    from concurrent.futures import ThreadPoolExecutor,as_completed
    from ss1062_readability import prepare,features
    clock('stage4_p1_cribfree_freeze_before');prepare()
    write(R/'P1_EYE_FREEZE1062.json',dict(gate=pin(R/'P1_GATE1062.json'),rung='marks0',packet_sha256=PACKET_SHA,
       controller=pin(Path(__file__)),pilot_model=pin(R/'P1_PILOT_FREEZE1062.json'),gate_model=pin(R/'P1_GATE_FREEZE1062.json'),
       caps=dict(per_call=300,total_wall=1500),workers=2,nulls=4,null_seeds='1062860000+i',search_seed=1062870000,
       selection='Frozen P1 first complete legal witness.14SPACE after marks cribs only;all729pairs/free83naming. Four certified nulls all searched/sealed first,then exactly one parent. Native budget900wallseconds at two workers plus setup/verification reserve.',
       readability=pin(R/'READABILITY_CARD1062.json')))
    checkpoint('freeze single-use crib-free P1 marks Eye run after fresh gate')
    assert not (R/'P1_EYE_ACCESS1062.json').exists();write(R/'P1_EYE_ACCESS1062.json',dict(status='STARTED',utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    raw=(G/'inputs/framed_eye.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;marked=json.loads(raw)['ciphertext'];ct=[];sites=[]
    for row in marked:
        out=[];ps=[]
        for y in row:
            if y in [28,35]:ps.append(len(out))
            else:out.append(y)
        assert all(p<len(out) for p in ps);ct.append(out);sites.append(ps)
    cr=[[-1]*len(row) for row in ct]
    for b,ps in enumerate(sites):
        for p in ps:cr[b][p]=26
    jobs=[]
    for i in range(4):
        child,cert=null(ct,1062860000+i,sites);cp=R/f'P1_EYE_NULL_{i}_1062.json';write(cp,cert);p=default(child,cr);p['seed']=1062870000
        jobs.append(dict(case=i,p=p,certificate=pin(cp)))
    def work(j):
        clock('stage4_p1_before_null',case=j['case']);out,op=portfolio(j['p'],f'p1_eye_null_{j["case"]}')
        return dict(case=j['case'],output=op,witnesses=len(out['witnesses']),certificate=j['certificate'])
    nulls=[]
    with ThreadPoolExecutor(max_workers=2) as ex:
        for future in as_completed([ex.submit(work,j) for j in jobs]):nulls.append(future.result())
    write(R/'P1_EYE_NULL_SEAL1062.json',dict(nulls=nulls,before_parent=True));checkpoint('seal four P1 actual-parent null searches before parent')
    if any(x['witnesses'] for x in nulls):
        write(R/'P1_STAGE4_STATUS1062.json',dict(status='BLOCKED_NULL_EMISSION',eye_calls=0,nulls=nulls));return
    clock('stage4_p1_before_parent');p=default(ct,cr);p['seed']=1062870000;out,op=portfolio(p,'p1_eye_parent');texts=[]
    if out['witnesses']:
        plain=verify(out['witnesses'][0],p);text=[''.join('abcdefghijklmnopqrstuvwxyz '[x] for x in row) for row in plain];card=features(plain);texts.append(dict(plaintext=text,card=card,exact_ordinary_reencryption=1013,restored_fixed_mark_cells=14));print('P1_EYE_TEXT',texts,flush=True)
    write(R/'P1_STAGE4_STATUS1062.json',dict(status='LEGAL_WITNESS_REVIEW' if texts else 'EYE_NO_WITNESS',eye_calls=1,nulls=nulls,output=op,witnesses=texts,
       limit='A capped no-witness result is UNKNOWN for model exclusion. Exactly one authorized run consumed.'))
    write(R/'P1_EYE_ACCESS1062.json',dict(status='COMPLETE',utc=dt.datetime.now(dt.timezone.utc).isoformat()));clock('stage4_p1_complete');checkpoint('complete single frozen crib-free P1 marks Eye run')

if __name__=='__main__':
    if sys.argv[1]=='gatefreeze':print(freeze_gate())
    else:after_gate()
