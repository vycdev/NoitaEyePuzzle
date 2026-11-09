"""Frozen powered M1-6 C12 real/paired-decoy menu with eight parents."""
from cb1236_common import *
from cb1236_runtime import Native,fullcrib
from cb1236_model import config,check
from cb1236_prefilter import prefilter
from cb1236_collect import summary,replay
from cb1236_pilot import runner_tick

def main():
    setup();clock('stage3c_start');assert read(R/'PILOT1236.json')['status']=='POWERED';pushed('FREEZE_BANK1236_SP');f=read(R/'FREEZE_BANK1236_SP.json')
    for k in('bank','decoys'):assert pin(ROOT/f[k]['path'])==f[k]
    assert pin(ROOT/f['decoder']['path'])==f['decoder'];assert pin(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md')['sha256']==RULE
    old=read(ROOT/'results/cribrecap_1235_20261109/FREEZE_JOB1235.json');ep=Path(old['eye_output']['path']);pp=Path(old['parents_output']['path']);assert pin(ep)==old['eye_output']and pin(pp)==old['parents_output']
    z=read(ep);eye=z.get('ct',z.get('ciphertext'));parents=read(pp);assert len(parents)==8
    bank=read(ROOT/f['bank']['path'])['entries'];decoy=read(ROOT/f['decoys']['path'])['entries'];cfg=config(6);end=START+dt.timedelta(hours=3,minutes=30);path=G/'menu_state.json';state=read(path)if path.exists()else dict(rows={},outputs={});caps=[];sat=[]
    def call(j):
        id=j['id']
        if id in state['rows']:return state['rows'][id]
        runner_tick();clock('stage3c_call');disk('stage3c_call');pf=prefilter(j['ct'],[[ABC.index(c)for c in s]for s in j['letters']]);beg=time.monotonic()
        if pf['status']=='UNSAT':o=dict(status='UNSAT',source='frozen_sound_prefilter')
        else:
            if(end-dt.datetime.now(dt.timezone.utc)).total_seconds()<126:return None
            child=Native(dict(config=cfg,ct=j['ct'],crib=fullcrib(j['letters'])),120,'menu_'+id)
            try:
                while not child.poll():time.sleep(.5)
                assert child.resource['reason']in('EXIT','TIME');o=child.output;event('CHILDREN1236',child.resource)
            finally:child.stop()
        check(o,cfg,j['ct']);r={k:v for k,v in j.items()if k not in('ct','letters')};r.update(status=o['status'],prefilter=pf,wall_seconds=time.monotonic()-beg,output=o.get('output'),resource=o.get('resource'))
        if o['status']=='SAT':
            op=ROOT/o['output']['path'];assert pin(op)==o['output'];assert replay(o)==j['ct'];assert all(row[:12]==[ABC.index(c)for c in text]for row,text in zip(o['plaintext'],j['letters']))
            from cb1236_readability import score
            sf=score(o['plaintext']);r.update(independent_physical_reencryption=True,characters=1027,A27_v3=sf,readable=bool(sf['accepted_v3']))
        state['rows'][id]=r;state['outputs'][id]=o;write(path,state);print(id,o['status'],flush=True)
        if r.get('readable')and r['kind']=='real':
            dump('ALERT1236_MENU',r|dict(plaintext=o['plaintext'],key=o['key'],tau=o['tau'],sigma=o['sigma']));raise RuntimeError('TIER2_READABLE_REAL_STOP')
        return r
    stop=False
    for i,(a,b)in enumerate(zip(bank,decoy)):
        if dt.datetime.now(dt.timezone.utc)>=end:break
        done=[]
        for kind,entry in [('real',a),('decoy',b)]:
            j=dict(id=f'{kind}_{i}',kind=kind,index=i,letters=entry['letters'],ct=eye);r=call(j)
            if r is None:stop=True;break
            done.append((r,entry))
        if stop:break
        needed=[a]if i<8 else[]
        for r,entry in done:
            if r['status']=='SAT'and entry not in needed:needed.append(entry)
        for entry in needed:
            label='decoy_'if entry is b else''
            for p,parent in enumerate(parents):
                j=dict(id=f'parent_{label}{p}_{i}',kind='parent',index=i,parent=p,paired_kind='decoy'if label else'real',letters=entry['letters'],ct=parent['ct']);r=call(j)
                if r is None:stop=True;break
            if stop:break
        if stop:break
    ss=summary(state['rows']);ex=[]
    for i,a in enumerate(bank):
        r=state['rows'].get(f'real_{i}',{});d=state['rows'].get(f'decoy_{i}',{})
        if r.get('status')=='UNSAT'and d.get('status')in('SAT','UNSAT'):ex.append(dict(index=i,entry_id=a['id']))
    for id,r in state['rows'].items():
        if r['status']!='CAPPED':continue
        opening=(decoy if r['kind']=='decoy'or r.get('paired_kind')=='decoy'else bank)[r['index']]['letters'];caps.append(dict(id=id,kind=r['kind'],index=r['index'],parent=r.get('parent'),letters=opening,cap_seconds=1800,previous_status='CAPPED'))
    dump('EYE_MENU1236',dict(utc=utc(),summary=ss,planned_pairs=len(bank),rows=list(state['rows'].values()),exclusions=len(ex),SAT_verifications=[r for r in state['rows'].values()if r['status']=='SAT'],unrun_pairs=len(bank)-sum(f'real_{i}'in state['rows']and f'decoy_{i}'in state['rows']for i in range(len(bank))),caps_are_UNKNOWN=True,matched_first8={k:dict(collections.Counter(r['status']for r in state['rows'].values()if r['kind']==k and r['index']<8))for k in('real','decoy','parent')},no_readable_Eye=not any(r.get('readable')and r['kind']=='real'for r in state['rows'].values())))
    dump('EXCLUSIONS1236_BANK1236',dict(utc=utc(),entries=ex,count=len(ex),scope='Only frozen literalBANK1236M1-6C12 openers with realUNSATand decidedpaireddecoy; capsUNKNOWN.'))
    write(G/'inputs/capped_calls_1800.json',caps);dump('REQUEST_DRAFT_1236',dict(utc=utc(),status='UNSUBMITTED',submitted=False,cap_seconds=1800,calls=caps,inputs=pin(G/'inputs/capped_calls_1800.json'),freeze=pin(R/'FREEZE_BANK1236_SP.json'),note='No job submission; currenttransportrequest retains the slot. Fresh longer-cap power calibration is required before promoting this draft to a runnable request.'))
    checkpoint('stage3c BANK1236 Eye pairedmenu parents and unsubmittedcapped draft')

if __name__=='__main__':main()
