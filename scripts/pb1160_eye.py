"""Single frozen Eye import and exact full-key legality, with explicit caps."""
from pb1160_campaign import call
from pb1160_solver import *
from pb1160_nulls import strict_null
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'

def freeze():
    processes('stage4_freeze');clock('stage4_freeze_before');ladder=read(R/'LADDER1160.json');gate=read(R/'GATE1160.json') if (R/'GATE1160.json').exists() else dict(rows=[]);routes=[]
    for d in DESIGNS:
        passed=any(r['host']==d['id'] and r['bank_rung']=='R2' and r['ladder']=='CO' and r['verdict']=='GATE_PASS' for r in gate['rows'])
        routes.append(dict(host=d['id'],bank_rung='R2',route='GATED_CIPHERTEXT_ONLY_DECODE' if passed else 'UNGATED_EXACT_FULL_LEGALITY',seconds=600,crib=None))
    for ep in read(R/'PROTOCOL1160.json')['files']+read(R/'PINS1160.json')['files']:assert pin(ROOT/ep['path'])==ep,ep
    files=['pb1160_common.py','pb1160_native.py','pb1160_solver.cpp','pb1160_model.py','pb1160_legacy.py','pb1160_cp.py','pb1160_solver.py','pb1160_campaign.py','pb1160_nulls.py','pb1160_detector.cpp','pb1160_readability.py','pb1160_eye.py']
    runtime=[pin(G/'solver'),pin(G/'independent.dylib'),pin(G/'calibration_lm.npy'),pin(G/'lm27.npy')]
    assert pin(ROOT/'scripts/pb1160_solver.cpp')==read(R/'BUILD1160.json')['source'];assert runtime[0]==read(R/'BUILD1160.json')['binary']
    write(R/'FREEZE1160.json',dict(runtime_pins=runtime,status='FROZEN_BEFORE_SINGLE_EYE_IMPORT',routes=routes,stage_seconds=2700,stage_deadline_awake_seconds=11400,parent_seconds=600,parent_null_seconds=60,random_seconds=30,R1_rule='Only if R2 returns SAT; same full legality with600secondcap ifstage timeremains.',ordering='BothR2parents;R1onlyforSATparents;4sharedcopy-preservingnullsperhost;8iid+8opening-conditionedperhostinterleavedbycaseandhost. Exactfirstdeathonlyiftimeremains. No assumptions from CAPPED or unrun.',Eye_source='data/derived/messages.json exactly once;dropfirstopenerfromeast1,west1,east2,west2,east3,west3,east4,west4,east5',raw_sha256=RAW_SHA,framed_sha256=PACKET_SHA,lengths=L,Eye_parent_null_seeds=list(range(1160300000,1160300004)),iid_seeds=list(range(1160200000,1160200008)),conditioned_seeds=list(range(1160250000,1160250008)),random_law='Unchangedpb1147_model.random_packet;conditionedpreservesforkprefixesandfirst49E1/W1mask. No source copy conditioning beyond that law.',null_law='Unchanged strict1084 block null, without truth conditioning; detected spans/borders,forks,E1W1first49,histograms,nodoubleslocked;>=30changedcells/globalpatternchanged. Correlated controls, not independent false-positive calibration.',success_and_readability='AnySATfulllegalkeyisindependentlyphysicalreencrypted,andA27v3reportedonly. UngatedSATisalead,notdecodecredit. SettledUNSATsharedbyrandomtextisakey-setexclusion,notmechanismevidence. EveryCAPPEDisUNKNOWN,neverUNSAT. No adaptation after import.',crib_gate_rule='Any opening-crib gate only produces a frozen new1869 crib-menu draft at Lstar; no actual Eye crib invented or tried here.',ladder=pin(R/'LADDER1160.json'),gate=pin(R/'GATE1160.json') if (R/'GATE1160.json').exists() else None,language=pin(R/'LANGUAGE1160.json'),readability=pin(R/'READABILITY1160.json'),solver_files=[pin(ROOT/'scripts'/p) for p in files],original_Eye_imports=0,all_nine_prior_facts='933/959framing,49openingreset,publiccharts,knownforks/mask/copies used in synthetic source/nulls and earlier disclosed results; no reserved held-out message prediction claimed.'))
    gp=read(R/'GATE_PROTOCOL1160.json');cribgates=[r for r in gate['rows'] if r['verdict']=='GATE_PASS' and r['ladder'] in ['C12','C24','C49']]
    if cribgates:write(R/'CRIB_MENU_DRAFT_1160_READY.json',dict(status='FROZEN_DRAFT_ONLY_NOT_EXECUTED',new_track=1869,rungs=[dict(host=r['host'],bank_rung=r['bank_rung'],Lstar=int(r['ladder'][1:]),gate_kind='WEAKER_OPENING_CRIB') for r in cribgates],menu=None,rule='Form-with-blanks track must supply/freeze its own prospective literal crib menu. This task does not invent or run an Eye menu.'))
    checkpoint('stage4 FREEZE1160 before single original Eye import')

def run():
    from pb1160_readability import features,independent_features
    processes('stage4');clock('stage4_before_import');fz=read(R/'FREEZE1160.json');frozen(R/'FREEZE1160.json');commit=subprocess.check_output(['git','log','-1','--format=%H','--',str((R/'FREEZE1160.json').relative_to(ROOT))],text=True).strip();subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True);assert not (R/'EYE_IMPORT1160.json').exists()
    tick=time.monotonic();deadline=min(tick+2700,tick+11400-(dt.datetime.now(dt.timezone.utc)-START).total_seconds());EG=G/'eye';EG.mkdir(exist_ok=True);write(R/'EYE_IMPORT1160.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=commit,original_imports=1))
    rawbytes=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(rawbytes).hexdigest()==RAW_SHA;data=json.loads(rawbytes)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:] for n in names];assert list(map(len,ct))==L;ip=EG/'parent.json';write(ip,dict(ciphertext=ct));assert pin(ip)['sha256']==PACKET_SHA
    nulls=[]
    for i,seed in enumerate(fz['Eye_parent_null_seeds']):
        childct,cert=strict_null(DESIGNS[0],ct,seed);replay,rc=strict_null(DESIGNS[0],ct,seed);assert replay==childct and rc==cert;np=EG/f'null{i}.json';cp=EG/f'null{i}_cert.json';write(np,dict(ciphertext=childct));write(cp,cert);nulls.append(dict(kind='Eye_parent_null',case=i,seed=seed,input=pin(np),certificate=pin(cp),changes=cert['changes'],seed_replay=True))
    randoms=[]
    for kind,seeds in [('iid',fz['iid_seeds']),('opening_conditioned',fz['conditioned_seeds'])]:
        for i,seed in enumerate(seeds):
            packet=random_packet(seed,kind=='opening_conditioned');assert packet==random_packet(seed,kind=='opening_conditioned');p=EG/f'{kind}{i}.json';write(p,dict(ciphertext=packet));randoms.append(dict(kind=kind,case=i,seed=seed,input=pin(p),seed_replay=True))
    write(R/'EYE_INPUT_SEAL1160.json',dict(parent=pin(ip),nulls=nulls,randoms=randoms,original_imports=1,freeze_commit=commit,before_solving=True))
    rows=[];readable=False
    def do(d,rung,kind,case,inp,seconds):
        nonlocal readable
        remaining=deadline-time.monotonic();row=dict(host=d['id'],bank_rung=rung,kind=kind,case=case,declared_seconds=seconds)
        if remaining<12:row.update(status='UNRUN_STAGE_TIME_LIMIT',external_blocker='Frozen45minute/3h10stage deadline');rows.append(row);return row
        packet=read(inp)['ciphertext'];seconds=min(seconds,remaining-3);row['requested_seconds']=seconds;tag=f'eye_{d["id"]}_{rung}_{kind}{case}';c=call(d,rung,packet,tag,seconds,support=True);o=read(ROOT/c['output']['path']);row.update(status=o['status'],call=c,seconds=c['seconds'],peak_rss_bytes=o.get('peak_rss_bytes'),attempt_returncodes=[a.get('call',{}).get('returncode') for a in o.get('attempts',[])])
        if o['status']=='SAT':
            verify(d,rung,packet,o);row['literal_reencrypts']=True
            if kind!='first_death_prefix':
                f=features(o['plaintext']);ff=independent_features(o['plaintext']);assert all(abs(f[k]-ff[k])<1e-7 for k in f);row.update(A27_v3=f,readable_v3=f['accepted_v3']);readable|=kind=='Eye' and f['accepted_v3']
                if kind=='Eye':print('EYE_COMPLETE_WITNESS',d['id'],rung,[''.join(ABC[x] for x in r) for r in o['plaintext']],f,flush=True)
        rows.append(row);write(R/'EYE_PROGRESS1160.json',dict(rows=rows));print('EYE_CALL',d['id'],rung,kind,case,row['status'],round(row['seconds'],3),flush=True);return row
    parents=[]
    for d in DESIGNS:parents.append(do(d,'R2','Eye',None,ip,600))
    for d,p in zip(DESIGNS,parents):
        if p['status']=='SAT':do(d,'R1','Eye',None,ip,600)
    for ent in nulls:
        for d in DESIGNS:do(d,'R2',ent['kind'],ent['case'],ROOT/ent['input']['path'],60)
    for ent in randoms:
        for d in DESIGNS:do(d,'R2',ent['kind'],ent['case'],ROOT/ent['input']['path'],30)
    # Only exact endpoint updates; no capped measurement becomes a death.
    brackets=[]
    for d,parent in zip(DESIGNS,parents):
        if parent['status']!='UNSAT':continue
        lo=0;hi=1027;calls=[]
        while hi-lo>1 and deadline-time.monotonic()>20:
            H=(lo+hi)//2;p=EG/f'prefix{H}.json';write(p,dict(ciphertext=prefix(ct,H)));r=do(d,'R2','first_death_prefix',H,p,min(60,deadline-time.monotonic()-5));calls.append(r)
            if r['status']=='SAT':lo=H
            elif r['status']=='UNSAT':hi=H
            else:break
        brackets.append(dict(host=d['id'],lower_SAT=lo,upper_UNSAT=hi,exact_first_death=hi if hi-lo==1 else None,calls=calls))
    # Finish every Eye-payload hash/replay/physical check inside the one stage.
    pins=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and (p.is_relative_to(EG) or p.name.startswith('eye_'))];write(R/'EYE_GENERATED_PINS1160.json',dict(stage='stage4',files=pins));write(R/'EYE_REENCRYPTION1160.json',dict(all_SAT_full_and_prefix_keys_physical_checked=True,original_imports=1,null_seed_replays=4,random_seed_replays=16,stage='stage4'))
    summary=[]
    for d in DESIGNS:
        r=dict(host=d['id'])
        for kind,total in [('Eye',1),('Eye_parent_null',4),('iid',8),('opening_conditioned',8)]:
            rs=[x for x in rows if x['host']==d['id'] and x['bank_rung']=='R2' and x['kind']==kind];r[kind]=dict(expected=total,counts=dict(collections.Counter(x['status'] for x in rs)),run=sum(not x['status'].startswith('UNRUN') for x in rs),unrun=sum(x['status'].startswith('UNRUN') for x in rs))
        summary.append(r)
    write(R/'EYE_VERDICTS1160.json',dict(rows=rows,summary=summary,first_death_brackets=brackets,readable_Eye_v3=readable,stage_seconds=time.monotonic()-tick,original_imports=1,statement='Exact UNSAT shared with random text is a frozen key-set exclusion, not mechanism evidence. CAPPED is UNKNOWN, and unrun is reported explicitly. No full Eye key-set exclusion is claimed for a CAPPED call. All payload access confined to stage4.'))
    clock('stage4_complete',seconds=time.monotonic()-tick,readable_v3=readable);checkpoint('stage4 one frozen Eye legality run with copy-preserving and random controls')
if __name__=='__main__':globals()[sys.argv[1]]()
