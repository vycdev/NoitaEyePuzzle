"""Single frozen public Eye legality run and identically budgeted comparisons."""
from cm1164_common import *
from cm1164_ladder import call,compact
def summary(rows):
    N=len(rows);counts={s:sum(r['status']==s for r in rows) for s in ('SAT','UNSAT','CAPPED','UNRUN_TIME_LIMIT')}
    deaths=sorted(r['first_death'] for r in rows if r.get('first_death') is not None)
    return dict(total=N,counts=counts,exact_first_deaths=deaths,SAT_rate_bounds=[counts['SAT']/N,(counts['SAT']+counts['CAPPED']+counts['UNRUN_TIME_LIMIT'])/N] if N else None,max_proven_sat_horizon=max((r.get('proven_sat_horizon',0) for r in rows),default=0),exceed_255=sum(r.get('proven_sat_horizon',0)>255 for r in rows))
def run():
    clock('stage3_before');assert (R/'OWNER_GATE1164.json').exists();assert (R/'LADDER1164.json').exists()
    frozen=read(R/'DECODER_FREEZE1164.json')
    for rel in ('scripts/cm1164_z83.py','scripts/cm1164_inputs.py'):
        assert pin(ROOT/rel)==next(x for x in frozen['code'] if x['path']==rel),'Frozen numerical code changed'
    repair=read(R/'SCORER_DELTA1164.json');assert pin(ROOT/'scripts/cm1164_readability.py')==repair['corrected_code']
    run=child('scripts/cm1164_readability.py',[],120,'scorer_exact_validation');assert run['reason']=='EXIT';assert read(R/'READABILITY1164.json')['table_equals_historical']
    gate=read(R/'OWNER_GATE1164.json');gated=gate.get('authorizes_ciphertext_only_eye',False)
    freeze=dict(status='FROZEN_BEFORE_STAGE3_EYE_IMPORT',utc=dt.datetime.now(dt.timezone.utc).isoformat(),design='ADDITIVE_Z83',route='GATED_DECODE' if gated else 'UNGATED_EXACT_LEGALITY',public_packet_sha256=PACKET_SHA,Eye_source_reads_planned=1,prior_detector_imports=1,model=pin(ROOT/'scripts/cm1164_z83.py'),decoder_freeze=pin(R/'DECODER_FREEZE1164.json'),scorer_correction=pin(R/'SCORER_DELTA1164.json'),scorer=pin(R/'READABILITY1164.json'),owner_gate=pin(R/'OWNER_GATE1164.json'),code=[pin(ROOT/'scripts/cm1164_eye.py'),pin(ROOT/'scripts/cm1164_measure.py'),pin(ROOT/'scripts/cm1164_inputs.py'),pin(ROOT/'scripts/cm1164_readability.py'),pin(ROOT/'scripts/cm1164_null_replay.py')],known_letters=0,naming_supplied=False,language='FrozenA27v3reportonly;no selection or fitting;onlycompletephysicallyreencryptingcandidateisscored',Eye_cap_seconds=600,parent_null_cap_seconds=300,random_cap_seconds=300,eye_parent_null_seeds=list(range(1164300000,1164300004)),random_iid_seeds=list(range(1164250000,1164250008)),random_conditioned_seeds=list(range(1164260000,1164260008)),random_law='Iiduniform83;openingconditioned1151sequentialallowedcolourwithfull49-cellmask,forks,adjacency,withoutcopiesorhistograms.8ofeach;no redraw.',parent_null_law='Samefrozenstrict1084blocknullasladder;all detectedspansandborders,first49,openingforks,bodyhistograms,nodoubles,>=30changes,not globalrename;10000constructiveattempts;two exact seed replays insideeachconstructorchild.',first_death='ExactCPprefixUNSATandbisectionwhencompleted;anyunfinishedfirst-deathsearchisreportedasaninterval,neverexact. FullCAPPEDisUNKNOWN.',free_naming_bound='Report whether an actualSATprefixwitness exceeds255cells; searchhorizonwithoutaSATwitnessdoesnotcount.',unexamined_prediction='Full physical additive-puzzle legality and readable text under the frozen decoder. All-nine framing, opening masks, copy detector counts and full passage data are previously published; no new held-out message9claim.',memory_cap_bytes=6*1024**3,numerical_workers=1,threads=1,hard_stop_utc=DEADLINE.isoformat(),closeout_reserve_seconds=900)
    write(R/'FREEZE1164.json',freeze);checkpoint('FREEZE1164 before single ungated Eye legality import and matched comparisons')
    assert subprocess.check_output(['git','show','origin/main:results/commute_1164_20261107/FREEZE1164.json'])==(R/'FREEZE1164.json').read_bytes()
    assert not (R/'EYE_IMPORT_STARTED1164.json').exists()
    write(R/'EYE_IMPORT_STARTED1164.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),source_reads=1))
    from cm1164_measure import eye_import
    from cm1164_inputs import random_packet
    from cm1164_readability import score
    ct,source=eye_import();ep=G/'inputs/EYE_INPUT1164.json';write(ep,dict(ciphertext=ct));write(R/'EYE_INPUT_SEAL1164.json',dict(source=source,cache=pin(ep),single_stage3_import=True))
    rows=[];artifacts=[pin(ep)]
    def safe_call(cy,cap,tag):
        left=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
        if left<cap+900:return dict(status='UNRUN_TIME_LIMIT',complete=False,first_death=None,reason='3.5hourhardlimitwith15minutecloseoutreserve'),None
        o,seal=call(dict(ciphertext=cy),cap,tag)
        if o['status']=='SAT':
            from cm1164_z83 import verify
            verify(o['key'],o['plaintext'],cy);o['A27_v3']=score(o['plaintext']);write(G/f'outputs/{tag}_scored.json',o)
            if o['A27_v3']['accepted_v3'] and tag=='eye_parent':
                alert=dict(plaintext=[''.join(ABC[a] for a in row) for row in o['plaintext']],key=o['key'],output=pin(G/f'outputs/{tag}_scored.json'),freeze=pin(R/'FREEZE1164.json'),commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),exact_reencryption=True)
                write(R/'READABLE_ALERT1164.json',alert);(ROOT/'notes/ALERT_COMMUTE_1164.md').write_text('# Readable Eye candidate\n\n'+json.dumps(alert,indent=2)+'\n');print('READABLE_EYE_TEXT',json.dumps(alert['plaintext']),flush=True)
        return o,seal
    parent,seal=safe_call(ct,600,'eye_parent');rows.append(dict(kind='eye',case=0,**compact(parent)));artifacts.append(pin(G/'outputs/eye_parent_seal.json') if seal else dict(status='UNRUN_TIME_LIMIT'))
    write(R/'EYE_VERDICTS1164.json',dict(route=freeze['route'],rows=rows,Eye=compact(parent),readable_eye_text=parent.get('A27_v3',{}).get('accepted_v3',False)))
    for case,seed in enumerate(freeze['eye_parent_null_seeds']):
        clock('stage3_parentnull_before',case=case);np=G/f'inputs/eye_null{case}.json'
        left=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
        if left<1050:null=dict(status='CAPPED',reason='Hardtimecloseoutreserve')
        else:
            mon=child('scripts/cm1164_null_replay.py',[ep,np,seed],120,f'eye_nullbuild{case}')
            null=read(np) if mon['reason']=='EXIT' and np.exists() else dict(status='CAPPED',reason=mon['reason'])
        if null['status']=='PASS':
            o,seal=safe_call(null['ciphertext'],300,f'eye_parentnull{case}');artifacts.append(pin(np));cert=null['certificate']
        else:o=dict(status='UNRUN_TIME_LIMIT' if null.get('reason')=='Hardtimecloseoutreserve' else 'CAPPED',complete=False,first_death=None,reason='Parentnullconstruction:'+null.get('reason','unknown'));cert=null
        rows.append(dict(kind='parent_null',case=case,seed=seed,construction=cert,**compact(o)));write(R/'EYE_VERDICTS1164.json',dict(route=freeze['route'],rows=rows,Eye=compact(parent),readable_eye_text=parent.get('A27_v3',{}).get('accepted_v3',False)))
    for conditioned in (False,True):
        kind='opening_conditioned' if conditioned else 'iid';seeds=freeze['random_conditioned_seeds' if conditioned else 'random_iid_seeds']
        for case,seed in enumerate(seeds):
            clock('stage3_random_before',kind=kind,case=case);cy=random_packet(seed,conditioned);ip=G/f'inputs/eye_random_{kind}{case}_packet.json';write(ip,dict(ciphertext=cy,seed=seed,conditioned=conditioned));artifacts.append(pin(ip))
            o,seal=safe_call(cy,300,f'eye_random_{kind}{case}');rows.append(dict(kind=kind,case=case,seed=seed,**compact(o)))
            write(R/'EYE_VERDICTS1164.json',dict(route=freeze['route'],rows=rows,Eye=compact(parent),readable_eye_text=parent.get('A27_v3',{}).get('accepted_v3',False)))
    summaries={k:summary([r for r in rows if r['kind']==k]) for k in ('parent_null','iid','opening_conditioned')}
    write(R/'EYE_VERDICTS1164.json',dict(route=freeze['route'],rows=rows,Eye=compact(parent),summaries=summaries,readable_eye_text=parent.get('A27_v3',{}).get('accepted_v3',False),horizon_note='Only provenSATprefixescounttoward255cells;CAPPEDfull1027isnotalegalityverdict.'))
    # Authenticate Eye-derived files inside this authorized stage. Closeout
    # reuses these pins instead of reading or hashing the Eye packet again.
    pins=[]
    for p in sorted(G.rglob('*')):
        if p.is_file() and 'eye' in p.name.lower():pins.append(pin(p))
    write(R/'EYE_STAGE_ARTIFACTS1164.json',dict(files=pins,hashes_taken_inside_stage3=True,source_content_reads=1))
    with (ROOT/'notes/COMMUTE_20261107.md').open('a') as f:f.write('\nStage 3: one public Eye import after pushed FREEZE1164; '+freeze['route']+'. Eye '+str(compact(parent))+'. Comparison summaries '+str(summaries)+'. No capped call is a rejection.\n')
    clock('stage3_complete',eye_status=parent['status'],readable=parent.get('A27_v3',{}).get('accepted_v3',False));checkpoint('stage3 frozen Eye legality random and parent-null comparison outcomes')
if __name__=='__main__':run()
