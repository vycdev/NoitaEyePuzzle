"""One authorized public framed Eye import after a pushed FREEZE1169.

All Eye-bearing reads, solver-key physical checks, null seed replays and
readability checks occur inside this stage. Closeout uses compact receipts.
"""
from m100_1169_common import *
from m100_1169_named import consume_named,prefix,physical
from m100_1169_models import random_packet
from m100_1169_nulls import strict_null
from m100_1169_readability import score
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
STAGE_END=START+dt.timedelta(seconds=11700)

def import_once():
    candidates=['results/c1k1_eye_run_20261102/generated/EYE_INPUT.json','results/redteam_invariant_1065_20261105/generated/packet1065.json']
    for lane in [ROOT,*[ROOT.with_name('NoitaEyePuzzle-lane'+str(i)) for i in range(2,16)]]:
        for rel in candidates:
            p=lane/rel
            if p.is_file():
                raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA
                return json.loads(raw)['ciphertext'],dict(source=str(p),sha256=PACKET_SHA,bytes=len(raw),source_content_reads=1)
    p=ROOT/'data/derived/messages.json';raw=p.read_bytes();sha=hashlib.sha256(raw).hexdigest();assert sha=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    x=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[x[n]['values'][1:] for n in names];canonical=(json.dumps(dict(ciphertext=ct),sort_keys=True,indent=2)+'\n').encode();assert hashlib.sha256(canonical).hexdigest()==PACKET_SHA
    return ct,dict(source=str(p),source_sha256=sha,sha256=PACKET_SHA,bytes=len(canonical),source_content_reads=1,public_framed_packet_regenerated=True)

def room(cap):return (STAGE_END-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+15

def run(name,ct,horizon,tag,cap):
    if not room(cap):return dict(status='UNRUN_TIME_LIMIT',horizon=horizon,cap_seconds=cap,reason='The fixed Stage5 awake boundary leaves less than this full frozen cap plus sealing reserve; no smaller replacement call.')
    call_tick=time.monotonic();packet=prefix(ct,horizon);ip=G/f'inputs/eye_stage_{tag}_{name}_{horizon}.json';op=G/f'outputs/eye_stage_{tag}_{name}_{horizon}.json';write(ip,dict(name=name,ct=packet,seconds=cap-8,horizons=False))
    clock('eye_call_before',design=name,kind=tag,horizon=horizon,cap=cap);mon=child('scripts/m100_1169_named.py',[ip,op],cap,'eye_'+tag+'_'+name+'_'+str(horizon))
    seal=pin(op) if op.exists() else None;out=read(op) if seal and mon['final']['reason']=='EXIT' else dict(status='CAPPED',solved_horizon=0)
    row=dict(status=out['status'],horizon=horizon,output=seal,monitor=mon['final'],solved_horizon=out.get('solved_horizon',0),first_death_cell=out.get('first_death'),first_death_bracket=out.get('first_death_bracket'))
    if out['status']=='UNSAT':
        lo=0;hi=horizon;trace=[]
        # Deterministic first-death localization within the original call budget.
        # A capped subquery stops localization; the full UNSAT verdict remains exact.
        while hi-lo>1:
            remaining=cap-(time.monotonic()-call_tick);subcap=min(45,int(remaining-5))
            if subcap<10 or not room(subcap):break
            mid=(lo+hi)//2;sip=G/f'inputs/eye_firstdeath_{tag}_{name}_{horizon}_{mid}.json';sop=G/f'outputs/eye_firstdeath_{tag}_{name}_{horizon}_{mid}.json'
            write(sip,dict(name=name,ct=prefix(ct,mid),seconds=subcap-5,horizons=False))
            sm=child('scripts/m100_1169_named.py',[sip,sop],subcap,'eye_firstdeath_'+tag+'_'+name+'_'+str(horizon)+'_'+str(mid))
            so=read(sop) if sop.exists() and sm['final']['reason']=='EXIT' else dict(status='CAPPED')
            item=dict(horizon=mid,status=so['status'],monitor=sm['final'],output=pin(sop) if sop.exists() else None)
            if so['status']=='SAT':
                assert physical(name,so['key'],so['sigma'],so['plaintext'])==prefix(ct,mid);lo=mid;item['exact_reencryption']=True
            elif so['status']=='UNSAT':hi=mid
            trace.append(item)
            if so['status']=='CAPPED':break
        row.update(first_death_cell=hi if hi==lo+1 else None,first_death_bracket=[lo+1,hi],first_death_trace=trace,largest_certified_sat_prefix=lo,total_call_seconds=time.monotonic()-call_tick)
    if out['status']=='SAT':
        assert physical(name,out['key'],out['sigma'],out['plaintext'])==packet;row['exact_reencryption']=True
        if horizon==1027:
            row['A27_v3_report_only']=score(out['plaintext']);row['text_artifact']=seal
            print('FULL_SAT_RETURN',tag,name,str(op),flush=True)
            print(json.dumps([''.join(ABC[a] for a in body) for body in out['plaintext']]),flush=True)
            if row['A27_v3_report_only']['accepted_v3']:print('READABILITY_CANDIDATE',tag,name,str(op),flush=True)
    write(R/f'EYE_SEAL_{tag}_{name}_{horizon}_1169.json',dict(input=pin(ip),output=seal,row=row))
    return row

def main():
    clock('stage5_freeze_before');assert not (R/'EYE_IMPORT1169.json').exists(),'Original Eye import already consumed; repair from the Stage5cache only'
    assert (R/'LONGJOB1169.json').exists(),'Stage4 must be complete'
    probes=read(R/'DECODE_PROBES1169.json');gates=read(R/'OWNER_GATE1169.json');powered=[g for g in gates['rows'] if g['status']=='PASS'];order=probes['selected'];ls=read(R/'LADDER1169.json')['Lstar'];names=sorted(order,key=lambda n:(0 if any(g['id']==n and g.get('rung')=='R' for g in powered) else 1 if any(g['id']==n for g in powered) else 2 if ls.get(n) else 3 if n in probes['survivors'] else 4,order.index(n)));route='GATED_DECODE' if any(g.get('rung')=='R' for g in powered) else 'CRIB_MENU_DRAFT_READY_PLUS_LEGALITY' if powered else 'UNGATED_EXACT_LEGALITY'
    protocol=dict(route=route,designs=names,primary=names[0],selection='R-gated first, then crib-gated, then ladder-powered, then remaining probe survivors and decode-walled models; paid-bits order breaks ties. Chosen from synthetic receipts before Eye access.',framing='933/959 canonical nine reset bodies, c0 dropped',packet_sha256=PACKET_SHA,known_all_nine_facts='Lengths,36opening forks,E1/W1mask,83labels,no adjacent doubles,18published copied patterns and core diagnostics already exposed; no fresh ninth-message claim.',caps=dict(eye_each=600,random_each=60,parent_null_each=60,constructor=120),first_death='After UNSAT only, deterministic bisection using at most45second subqueries inside the original total call budget; stop at the first capped subquery and retain a bracket. No added search budget or SAT selection change.',horizons=[49,98,255,1027],schedule='Primary full Eye first, then49/98, round-robin4parent-null/8iid/8opening-conditioned calls, then255if room. Remaining designs use the same order. Full declared caps only; no shortened rescue. Unrun slots remain explicit at the Stage5boundary.',random_seeds_iid=list(range(1169600000,1169600008)),random_seeds_conditioned=list(range(1169600100,1169600108)),eye_parent_null_seeds=list(range(1169300000,1169300004)),success='SAT only after complete legal recovered key independently re-encrypts every observed cell. UNSAT is exact scoped model impossibility. CAPPED/UNRUN never count as rejection. A27v3 report-only; full SAT is read immediately.',stage5_end=STAGE_END.isoformat(),input_access='This pushed FREEZE1169 authorizes exactly one public original packet import; no raw/cached Eye bytes are imported by any other stage.',code=[pin(ROOT/p) for p in ['scripts/m100_1169_named.py','scripts/m100_1169_models.py','scripts/m100_1169_eye.py','scripts/m100_1169_nulls.py','scripts/m100_1169_null_replay.py','scripts/m100_1169_readability.py']])
    write(R/'FREEZE1169.json',protocol)
    if any(g.get('rung')!='R' for g in powered):write(R/'CRIB_MENU_DRAFT_1169_READY.json',dict(models=[dict(id=g['id'],rung=g['rung']) for g in powered if g.get('rung')!='R'],cap_seconds=600,grading='At least3/4fresh plants at>=1007/1027, every residual jointly certified under a legal key, exact re-encryption of all messages, all4matched nulls unreadable. This pass used UNSAT null certificates.',kind='Weaker opening-crib gate; no ciphertext-only recovery credit.',menu=None,rule='No opening menu is generated or run; actual stage uses exact legality only.'))
    checkpoint('FREEZE1169 one Eye import exact legality and matched controls')
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]
    if commit!=remote:
        subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main']).returncode==0
    ct,receipt=import_once();assert list(map(len,ct))==L and sum(map(len,ct))==1027
    cache=G/'inputs/eye_once.json';write(cache,dict(ciphertext=ct));write(R/'EYE_IMPORT1169.json',receipt|dict(freeze_commit=commit,remote_checked=remote,route=route,cached_packet=pin(cache)))
    # All4strict Eye-parent nulls and their seed replays happen before cached data closes.
    nulls=[]
    for i,seed in enumerate(range(1169300000,1169300004)):
        if not room(120):nulls.append(dict(status='UNRUN_TIME_LIMIT',seed=seed));continue
        ip=G/f'inputs/eye_null_build_{i}.json';op=G/f'outputs/eye_null_build_{i}.json';write(ip,dict(parent=ct,seed=seed))
        mon=child('scripts/m100_1169_null_replay.py',[ip,op],120,'eye_null_build_'+str(i))
        if mon['final']['reason'] in ('TIME','MEMORY') and room(600):mon=child('scripts/m100_1169_null_replay.py',[ip,op],600,'eye_null_build_rerun_'+str(i))
        obj=read(op) if op.exists() and mon['final']['reason']=='EXIT' else dict(status='CAPPED')
        if obj['status']=='PASS':
            path=G/f'inputs/eye_parent_null_{i}.json';write(path,obj);nulls.append(dict(status='PASS',seed=seed,artifact=pin(path),seed_replayed=True,changes=obj['certificate']['changes'],monitor=mon['final']))
        else:nulls.append(dict(status='CAPPED',seed=seed,reason=obj.get('reason',mon['final']['reason']),monitor=mon['final']))
    write(R/'EYE_PARENT_NULLS1169.json',dict(rows=nulls))
    results=[]
    for name in names:
        row=dict(id=name,route='GATED_DECODE' if any(g['id']==name and g.get('rung')=='R' for g in powered) else 'UNGATED_EXACT_LEGALITY',eye=[],iid=[],opening_conditioned=[],parent_null=[])
        for h in (1027,49,98):row['eye'].append(run(name,ct,h,'eye',600))
        for j in range(8):
            if j<4:
                null=nulls[j]
                if null['status']=='PASS':row['parent_null'].append(run(name,read(ROOT/null['artifact']['path'])['ciphertext'],1027,'parent_null_'+str(j),60))
                else:row['parent_null'].append(dict(status='UNRUN_NULL_UNAVAILABLE',constructor=null))
            for kind,seed in [('iid',1169600000+j),('opening_conditioned',1169600100+j)]:
                a=random_packet(seed,kind=='opening_conditioned');assert a==random_packet(seed,kind=='opening_conditioned')
                row[kind].append(run(name,a,1027,kind+'_'+str(seed),60)|dict(seed=seed))
        row['eye'].append(run(name,ct,255,'eye',600));row['eye'].sort(key=lambda r:r['horizon'])
        results.append(row);write(R/'EYE_VERDICTS1169.json',dict(rows=results,import_receipt=receipt,route=route,partial=len(results)<len(names)))
    # Physical verification and exact input/output pins were completed in run().
    # Later stages may read these compact receipts but must not reopen Eye payloads.
    eye_files=[]
    for p in (G/'inputs').glob('eye*'):eye_files.append(pin(p))
    for p in (G/'outputs').glob('eye*'):eye_files.append(pin(p))
    write(R/'EYE_STAGE_PAYLOAD_PINS1169.json',dict(files=eye_files,stage5_only_hashes=True,physical_reencryption_checked_on_every_SAT=True,original_source_reads=1))
    clock('stage5_complete');checkpoint('stage5 frozen Eye verdicts and matched horizon controls')
if __name__=='__main__':main()
