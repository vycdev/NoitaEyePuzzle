"""One separately frozen Eye import; no crib guessing or post-target tuning."""
from tc1154_campaign import *
from tc1154_readability import score

def freeze():
    remaining=clock('stage4_freeze_before');f=check_freeze()
    assert remaining>1900,'INSUFFICIENT_STAGE4_AND_CLOSEOUT_TIME'
    assert read(R/'CONTROLS1154.json')['status']=='PASS' and read(R/'RECOUNT1154.json')['status']=='PASS'
    assert not (R/'FAILED_CONTROL1154.json').exists(),'FAILED_CONTROL_STOPS_STEP'
    assert read(R/'READABILITY1154.json')['status']=='PASS'
    gate=read(R/'OWNER_GATE1154.json')
    # A crib-conditioned gate cannot invent a real Eye crib. No template menu
    # is authorized by this task; only an R2 gate enables its fitted decode.
    mode='GATED_CIPHERTEXT_ONLY_DECODE' if gate['status']=='PASS' and gate.get('rung',{}).get('id')=='R2' else 'UNGATED_EXACT_TC4_LEGALITY'
    write(R/'FREEZE1154.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),decoder=pin(R/'DECODER_FREEZE1154.json'),ladder=pin(R/'LADDER1154.json'),gate=pin(R/'OWNER_GATE1154.json'),mode=mode,implementation=[pin(ROOT/'scripts/tc1154_eye.py'),pin(ROOT/'scripts/tc1154_readability.py')],source='data/derived/messages.json exactlyone original read; order east1,west1,east2,west2,east3,west3,east4,west4,east5; dropc0, bodyresetat0; all1027cells.',raw_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',unexamined_prediction='Existence of any legal key in the full free-naming TC4 fixed-frame endpoint language on this1027cell Eye packet; CAPPED supplies no existence or exclusion verdict. No previous1154Eye read or hash.',prior='All published83glyph/no-double/shared-opening/copy facts and1152counting boundary are known; none is a fresh held-out prediction. No numeric glyph naming is supplied or fitted before freeze.',permission='This owner/orchestrator task explicitly authorizes one ungated exact TC4 legality call after this freeze is pushed; it grants no owner recovery credit. Recovery remains gated separately.',call_cap_seconds=20,solver_budget_seconds=18,cap_scope='Every Eye, strict-null, iid and opening-conditioned call uses the identical20second foreground-child wall cap, with18seconds internal budget including model construction. All calls use all1027cells and the same unknown-key domains. Cheap proved no-double contradictions are exact UNSAT.',stage_cap_seconds=1500,random=dict(iid_seeds=list(range(1154220000,1154220064)),opening_conditioned_seeds=list(range(1154230000,1154230064)),iid='Uniform independent83glyphs, same9lengths. No opening or no-double conditioning.',opening_conditioned='Uniform no-double paths on the declared shared-opening trie; distinct sibling forks, no fixed Eye numeric values, no copied passages imposed.'),strict_Eye_null_seeds=list(range(1154300000,1154300004)),nulls='Unchanged904/759kernel; preserve histograms, actual openings/forks, no doubles and detected parent isomorphs and borders. Native generation is itself a bounded/reaped child.',selection='First complete exact legal witness only; same frozen SAT solver, no language guidance or crib.',readability='Unchanged A27v3 report-only check and independent scalar agreement for any complete output. If substantive readable Eye text appears, stop and report every selected body exactly.',stop='Any readable complete Eye output stops further trials. CAPPED is never UNSAT. No replacement or second Eye call; no solver tuning after access.'))
    clock('stage4_freeze_checkpoint',mode=mode)

def run():
    clock('stage4_before');check_freeze();f=read(R/'FREEZE1154.json')
    for p in f['implementation']:assert pin(ROOT/p['path'])==p
    assert not (R/'EYE_IMPORT1154.json').exists(),'ONE_ORIGINAL_EYE_IMPORT_ONLY'
    # Confirm the exact freeze blob and all implementation blobs are already
    # reachable from origin/main. This read does not fetch or open the target.
    remote=subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip()
    committed=subprocess.check_output(['git','show',remote+':'+str((R/'FREEZE1154.json').relative_to(ROOT))],cwd=ROOT)
    assert committed==(R/'FREEZE1154.json').read_bytes(),'FREEZE_NOT_PUSHED'
    for p in read(R/'DECODER_FREEZE1154.json')['implementation']+f['implementation']:
        blob=subprocess.check_output(['git','show',remote+':'+p['path']],cwd=ROOT)
        assert hashlib.sha256(blob).hexdigest()==p['sha256'],('IMPLEMENTATION_NOT_PUSHED',p['path'])
    begin=time.monotonic();stage_deadline=begin+f['stage_cap_seconds']
    def call_ct(ct,name):
        assert time.monotonic()+f['call_cap_seconds']+1<stage_deadline,'STAGE4_TIME_LIMIT'
        ip=G/f'inputs/{name}.json';op=G/f'outputs/{name}.json'
        assert not ip.exists();write(ip,dict(ciphertext=ct,cap=f['solver_budget_seconds']))
        r,receipt=child(ENGINE,[ip,op],f['call_cap_seconds'],op,name)
        write(G/f'outputs/{name}_seal.json',dict(output=pin(op),before_readability=True))
        row=dict(name=name,status=r['status'],seconds=receipt['seconds'],solver_seconds=r['seconds'],nodes=r.get('nodes',r.get('progress',{}).get('nodes')),witnesses=len(r['keys']),input=pin(ip),output=pin(op),progress=r.get('progress',{}),A27_v3=None,readable=False)
        if r['keys']:
            k=r['keys'][0];assert legal(k['T']) and physical(k['plaintext'],k['T'],k['q'])==ct
            row['A27_v3']=score(k['plaintext']);row['readable']=bool(row['A27_v3']['accepted_v3'])
        return row,r
    write(R/'EYE_IMPORT1154.json',dict(status='ONE_READ_STARTING',utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze=pin(R/'FREEZE1154.json'),pushed_origin=remote))
    raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==f['raw_sha256']
    data=json.loads(raw)['messages'];ct=[data[x]['values'][1:] for x in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]
    framing(ct);assert list(map(len,ct))==L and len(set(sum(ct,[])))==83
    eye,result=call_ct(ct,'Eye');write(R/'EYE_OUTPUT_SEAL1154.json',eye)
    if eye['readable']:
        text=[''.join(ABC[x] for x in row) for row in result['keys'][0]['plaintext']]
        write(R/'READABLE1154.json',dict(text=text,key=result['keys'][0],features=eye['A27_v3']))
        print('READABLE_EYE_TEXT',json.dumps(text),flush=True)
        write(R/'EYE_VERDICT1154.json',dict(mode=f['mode'],eye=eye,readable=True,text=text,nulls=[],random=[],original_imports=1,stage_seconds=time.monotonic()-begin));return
    nulls=[]
    for i,seed in enumerate(f['strict_Eye_null_seeds']):
        ip=G/f'inputs/Eye_null{i}_request.json';op=G/f'outputs/Eye_null{i}_build.json'
        write(ip,dict(parent=ct,seed=seed));nr,_=child('tc1154_source.py',['null',ip,op],20,op,f'Eye_null{i}_build')
        if nr['status']!='PASS':
            nulls.append(dict(seed=seed,status='NOT_GENERATED_'+nr['status'],certificate=pin(op),reason='The bounded native null-generation child did not complete; no null legality verdict is inferred.'))
            continue
        row,_=call_ct(nr['ciphertext'],f'Eye_null{i}');row['seed']=seed;row['certificate']=pin(op);nulls.append(row)
    write(R/'EYE_VERDICT1154.json',dict(mode=f['mode'],eye=eye,readable=False,nulls=nulls,random='IN_PROGRESS',original_imports=1,stage_seconds=time.monotonic()-begin))
    rates=[]
    for conditioned,key in [(False,'iid_seeds'),(True,'opening_conditioned_seeds')]:
        rows=[]
        for i,seed in enumerate(f['random'][key]):
            packet=random_packet(seed,conditioned);row,_=call_ct(packet,f'random_{int(conditioned)}_{i}');row['seed']=seed;rows.append(row)
            if i%8==7:
                write(R/'RANDOM_PROGRESS1154.json',dict(completed_laws=rates,current_law=key,current_rows=rows));clock('stage4_random_progress',law=key,complete=i+1)
        rates.append(dict(kind=key,denominator=64,counts=dict(collections.Counter(r['status'] for r in rows)),rows=rows))
        write(R/'RANDOM_RATES1154.json',dict(rates=rates,horizon=1027,common_cap_seconds=f['call_cap_seconds']))
    write(R/'EYE_VERDICT1154.json',dict(mode=f['mode'],eye=eye,readable=False,nulls=nulls,random=rates,original_imports=1,stage_seconds=time.monotonic()-begin,scope='CAPPED excludes nothing. Any settled UNSAT covers precisely the TC4 fixed-frame endpoint language with free83glyph naming; no wider-family exclusion or Eye-specific statistical signal is inferred.'))
    clock('stage4_checkpoint',eye=eye['status'],readable=False,stage_seconds=time.monotonic()-begin)

if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze()
    elif sys.argv[1]=='run':run()
