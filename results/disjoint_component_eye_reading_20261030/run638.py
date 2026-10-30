import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[_k]='1'
import sys
sys.dont_write_bytecode=True
import collections,datetime as dt,hashlib,itertools,json,pathlib,statistics,subprocess,time
from stats638 import *
from second523 import verify
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';PY='/Users/vycdev/eyeloop/venv/bin/python'
START=dt.datetime.fromisoformat('2026-10-30T09:50:59+00:00')
try:os.nice(5)
except OSError:pass
def canonical(obj):return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)
def save(name,obj,base=D):
    p=base/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(pathlib.Path(p).read_text())
def clock(stage,delivery=False):
    now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds();r=dict(stage=stage,utc=now.isoformat(),awake_seconds=used,remaining_seconds=10800-used)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(canonical(r)+'\n')
    print(canonical(r),flush=True)
    if used>10800-(60 if delivery else 1200):raise TimeoutError(stage)
    return 10800-used
def env():
    e=os.environ.copy();e.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='523000000',PYTHONDONTWRITEBYTECODE='1');return e
def node(script,*args,timeout=1800):
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/script),*map(str,args)],cwd=ROOT,env=env(),timeout=timeout,check=True)
def pins():
    return [dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(D.iterdir()) if p.suffix in ('.py','.cjs') or p.name in ('PROTOTYPES.json','FAMILY.json','INPUTS.json','PROTOCOL.json','EXPECTED_CONTROLS.json','FINALIZER_FIXTURES.json')]
def checkfreeze():
    for x in read(D/'FREEZE.json')['files']:
        p=ROOT/x['path'];assert p.stat().st_size==x['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],x['path']
def balanced(base,n):
    g=[]
    for count,mods in [(n//2,list(range(3))),(n//2,list(range(3,9)))]:
        g.append([base+(mods[i%len(mods)]-base%9)%9+9*(i//len(mods)) for i in range(count)])
    return [t for pair in zip(*g) for t in pair]
def fixture_rows(en_d,en_k,fi_d=None,fi_k=None,n=100):
    rows=[]
    for arm in ARMS:
        for lang,count in [('en',en_d if arm=='DICE24' else en_k),('fi',(fi_d if fi_d is not None else en_d) if arm=='DICE24' else (fi_k if fi_k is not None else en_k))]:
            for i in range(n):
                f=20 if i<count else 40
                r=dict(id=arm,trial=(0 if lang=='en' else 1000)+i,language=lang,book={'id':1},J5=True,passages=18,extras=13,closures=70,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,S2=60,occupancy=[.02,.1])
                for t in ('A','B','F'):r[t]=dict(component=81 if t=='A' else f,edges=0,cross=0,guaranteed=0)
                rows.append(r)
    return rows
def setup():
    clock('stage1_before')
    for x in read(D/'INPUTS.json')['files']:
        p=ROOT/x['path'];assert p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],p
    expected=dict(carriers={'hand':[4,4,1],'guaranteed':[42,42,42],'cross':[48,48,48]},tiny=dict(overlap=[2,2,1],disjoint=[2,2,2],one_shared_overlap=[2,2,1],different_bodies=[2,2,2],reversal=[2,1,1],duplicate=[2,1,1],loop=[1,1,1],empty=[1,1,1]),saved593='all A/B/F components equal on eight paired blocks, 4EN4FI',saved616='all five counters and J5 equal on eight paired blocks, 4EN4FI',nine_body='saved 593 and616 packets independently re-detected exactly; physical re-encryption/decode exact; lengths/openings/no doubles verified',faults=['overlap','isolates','weights','bin','inverse'],finalizer='all verdicts, empty class, stop before Eye, actual arm names; one frozen serialized list',repair_budget=dict(logic_or_numerical=1,formatting_only=3))
    save('EXPECTED_CONTROLS.json',expected)
    fixtures=[]
    eye=dict(A=dict(component=81),B=dict(component=70),F=dict(component=20),passages=18,extras=13)
    for name,args,stop in [('FAVOURS_DICE24_STRONG',(90,1),None),('FAVOURS_DICE24',(60,15),None),('FAVOURS_K0_STRONG',(1,90),None),('FAVOURS_K0',(15,60),None),('UNINFORMATIVE',(40,40),None),('UNSTABLE',(99,0,1,2),None),('FAILED_CONTROL',(40,40),'FAILED_CONTROL'),('UNPOWERED',(40,40),'UNPOWERED'),('UNPOWERED_LR',(40,40),'UNPOWERED_LR'),('STOP_BEFORE_EYE',(40,40),None),('EMPTY_R0',(40,40),None)]:
        rows=fixture_rows(*args)
        if name=='EMPTY_R0':
            for r in rows:r['J5']=False
        fixtures.append(dict(name=name,expected='UNINFORMATIVE' if name=='EMPTY_R0' else name,rows=rows,eye=None if name=='STOP_BEFORE_EYE' else eye,stop=stop))
    # Fixture bulk stays ignored; committed list includes its content hash and schema.
    save('finalizer_fixtures.json',fixtures,G)
    save('FINALIZER_FIXTURES.json',dict(list=[dict(name=x['name'],expected=x['expected'],rows_sha256=hashlib.sha256(canonical(x['rows']).encode()).hexdigest()) for x in fixtures],path='generated/finalizer_fixtures.json',regeneration='run638.py setup; deterministic frozen literal counts'))
    save('PROTOCOL.json',dict(step=638,start_utc=START.isoformat(),cap_s=10800,delivery_reserve_s=1200,one_worker=True,below_normal_priority=True,edit_namespace=523000000,pilot=dict(namespace=638000000,pairs=32,en=16,fi=16,excluded=True,gate='exact one-sided paired signed-rank K0 minus DICE24 F, p<=.05'),main=dict(namespace=638100000,pairs=256,en=128,fi=128,reference_groups=128,reference_en=64,reference_fi=64,arms=ARMS,books='593 balanced round-robin separately over three EN and six FI books',drop_order=['BLOCK79','BLOCK72','BLOCK55','LOCK18','HARP83']),detector='unchanged canonical two-sided maximal bijective windows: length>=24, strength>=3, literal equalities<=one quarter, unchanged prefix trimming',statistics='A full union; B support>=2 distinct canonical windows; F two distinct windows disjoint half-open intervals in every shared body; all83 labels including loops/isolates',bins=['F<=10','11<=F<=29','F>=30'],smoothing='Add0.5 once to each bin per arm. For pooled classes, assign EN rows N/(2*N_EN) and FI rows N/(2*N_FI) before smoothing. Missing language -> unavailable pooled LR. EN andFI alone use unit weights.',classes=dict(R0='J5: passages>=18, extras>=13, closures>=69 with known closure status, partial-map noncommutation>=119, triangle support>=25,zero conflicts',R1='R0 and18<=passages<=30',R2='R0 andA>=70',EN='R0 EN',FI='R0 FI'),power='8 folds stratified by arm and language, sort trial then round-robin fold; train on7; correctly directed heldout LR>=3 for DICE24 or <=1/3 for K0; equal-language rates each>=.40; each R0 n>=32',verdict_order=['FAILED_CONTROL','UNPOWERED','UNPOWERED_LR','FAVOURS_DICE24_STRONG ifLR>=8','FAVOURS_DICE24 ifLR>=3','FAVOURS_K0_STRONG ifLR<=1/8','FAVOURS_K0 ifLR<=1/3','UNINFORMATIVE'],stability='Any FAVOURS needs R1,EN,FI on same side of1 else UNSTABLE; R2 report only',eye='Single data/derived/messages.json read only after controls/replay and power gate on disk. Strip first symbol in each body; compute A and canonical count/extras first; require81,18,13 before B/F. No plaintext/key fitting. Prior published full graph81,18 maps,13extras; F andB unexamined.',tails='Equal-language weighted add-one upper tail per arm at Eye F; B* smallest tested largest block withtail>=.05; unknown partition removeszero key bits; no exclusion',validation='all R0 DICE24/K0 physical replay, first8 perlanguage perotherarm; slow literal F16balanced blocks; all tables empty rebuild; regenerate8balanced blocks; saved nine-body controls beforepilot',repair_budget=expected['repair_budget'],no_running_steps=[613,622,628,632,633,634],owned_paths=['results/disjoint_component_eye_reading_20261030/','notes/DISJOINT_COMPONENT_EYE_READING_20261030.md','notes/pending/step638_IDEAS_ROWS.md']))
    save('FREEZE.json',dict(files=pins(),utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    clock('stage1_checkpoint')
def selected_packets(path,n=8,arms=('DICE24','K0')):
    counts=collections.Counter();trials=set();out=[]
    with pathlib.Path(path).open() as f:
        for line in f:
            q=json.loads(line)
            if q['id'] not in arms:continue
            if q['trial'] in trials:out.append(q);continue
            if counts[q['language']]<n//2:trials.add(q['trial']);counts[q['language']]+=1;out.append(q)
    assert counts=={'en':n//2,'fi':n//2} and len(out)==n*len(arms)
    return out
def controls():
    clock('stage2_before');checkfreeze();expected=read(D/'EXPECTED_CONTROLS.json');print(canonical({'expected':expected}),flush=True)
    node('fixtures638.cjs',G/'carriers.json');carriers={}
    for name,q in read(G/'carriers.json').items():
        z,es=components(q['H']);assert [z[t]['component'] for t in ('A','B','F')]==expected['carriers'][name]
        e,n=literal(q['H']);assert e==es['F'] and n==z['F']['component'];carriers[name]=z
    def h(i=0,j=1,a=0,b=0,edge=(0,1)):return dict(i=i,j=j,start=a,other_start=b,length=10,arrows=[list(edge)])
    tiny={'overlap':[h(),h(a=5,b=5)],'disjoint':[h(),h(a=10,b=10)],'one_shared_overlap':[h(),h(j=2,a=5)],'different_bodies':[h(),h(i=2,j=3)],'reversal':[h(),h(i=1,j=0)],'duplicate':[h(),h()],'loop':[h(edge=(2,2))],'empty':[]};tiny_results={}
    for name,H in tiny.items():
        z,es=components(H);assert [z[t]['component'] for t in ('A','B','F')]==expected['tiny'][name],name
        e,n=literal(H);assert e==es['F'] and n==z['F']['component'];rel=[dict(hh,arrows=[[(7*x+3)%83,(7*y+3)%83] for x,y in hh['arrows']]) for hh in H];assert [components(rel)[0][t]['component'] for t in ('A','B','F')]==expected['tiny'][name];tiny_results[name]=z
    saved={};nine=[];chars=0
    for label,packetpath,rowpath in [('593','/Users/vycdev/code/NoitaEyePuzzle-lane9/results/disjoint_filter_independent_replication_20261030/generated/main/packets.jsonl',ROOT/'results/disjoint_filter_independent_replication_20261030/MAIN_ROWS.json'),('616','/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030/generated/main.jsonl',ROOT/'results/dice24_five_six_floor_fresh_20261030/ROWS.json')]:
        lookup={(q['id'],q['trial']):q for q in read(rowpath)};saved[label]=[]
        for q in selected_packets(packetpath):
            assert len(q['S'])==9 and list(map(len,q['S']))==[98,102,117,101,136,123,118,119,113]
            assert all(all(a!=b for a,b in zip(s,s[1:])) for s in q['S']);chars+=verify(q);old=lookup[q['id'],q['trial']];z=score(q,False)
            if label=='593':assert all(z[t]['component']==old[t]['component'] for t in ('A','B','F'))
            else:
                for k in ('passages','extras','noncommuting','triangle_agreements','triangle_failures','closures','closure_status','J5','S2'):assert z[k]==old[k],(q['id'],q['trial'],k,z[k],old[k])
            e,n=literal(q['H']);assert n==z['F']['component'];saved[label].append(dict(id=q['id'],trial=q['trial'],language=q['language'],F=n,J5=z['J5']));nine.append({k:q[k] for k in ('id','trial','S','H')})
    save('nine_body_input.json',nine,G);node('detect638.cjs',G/'nine_body_input.json',G/'nine_body_detected.json')
    assert [r['H'] for r in nine]==[r['H'] for r in read(G/'nine_body_detected.json')]
    # Actual functions, deliberately wrong modes: every fault must be caught.
    caught={}
    def reject(name,fn):
        try:fn()
        except AssertionError:caught[name]=True
        else:raise AssertionError('fault not caught: '+name)
    reject('overlap',lambda:assertion(components(tiny['overlap'],fault='overlap')[0]['F']['component']==1))
    reject('isolates',lambda:assertion(components([],fault='isolates')[0]['F']['component']==1))
    imbalanced=fixture_rows(90,5)
    imbalanced=[r for r in imbalanced if r['language']=='en' or r['trial']%5==0]
    reject('weights',lambda:assertion(probs(imbalanced,'DICE24','R0','weights')==probs(imbalanced,'DICE24','R0')))
    reject('bin',lambda:assertion([bin_index(x,'bin') for x in [10,11,29,30]]==[0,1,1,2]))
    reject('inverse',lambda:assertion(likelihood(fixture_rows(90,1),'R0',20,'inverse')>8))
    fixtures=read(G/'finalizer_fixtures.json');rehearsals=[]
    for case in fixtures:
        final=finalizer(case['rows'],case['eye'],case['stop']);assert final['verdict']==case['expected'],(case['name'],final)
        tables=describe(case['rows']);gate=power(case['rows']);text=markdown(final,tables,gate)
        assert all(a in text for a in ARMS);save(case['name']+'.json',dict(final=final,tables=tables,gate=gate),G/'fixtures');(G/'fixtures'/ (case['name']+'.md')).write_text(text)
        reread=read(G/'fixtures'/(case['name']+'.json'));assert markdown(reread['final'],reread['tables'],reread['gate'])==text
        rehearsals.append(dict(name=case['name'],verdict=final['verdict'],markdown_sha256=hashlib.sha256(text.encode()).hexdigest()))
    assert power(fixture_rows(100,0))['status']=='PASS';assert power(fixture_rows(50,50))['status']=='UNPOWERED_LR'
    for v in [[0,0],[1,-1,2],[1,1,-2,0],[-3,-3,2,0],[1,2,3,4]]:
        z=signed_rank(v);values=[x for x in v if x];weights_=[2*sum(abs(y)<abs(x) for y in values)+sum(abs(y)==abs(x) for y in values)+1 for x in values];observed=sum(w for x,w in zip(values,weights_) if x>0);num=sum(sum(w for b,w in zip(bits,weights_) if b)>=observed for bits in itertools.product((0,1),repeat=len(values)));assert num==z['numerator']
    save('CONTROLS.json',dict(status='PASS',carriers=carriers,tiny=tiny_results,saved=saved,nine_body=dict(packets=len(nine),physical_characters=chars,detectors='PASS'),faults_caught=caught,serialized_finalizer=rehearsals,power_instrument='PASS',logic_repairs=0,formatting_repairs=0));clock('stage2_checkpoint')
def assertion(test):assert test
def generate(stage,trials,arms,dest):
    dest.mkdir(parents=True);jobs=[dict(id=a,trial=t,stage=stage) for t in trials for a in arms];save('jobs.json',jobs,dest)
    with (dest/'worker.log').open('w') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker638.cjs'),str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(START.timestamp()+9500)],cwd=ROOT,env=env(),check=True,stderr=log,timeout=max(1,min(3500,clock(stage+'_generation_before')-1200)))
    return jobs
def process(dest,physical_all=False):
    rows=[];checks=collections.Counter();slow=collections.Counter()
    with (dest/'packets.jsonl').open() as f:
        for line in f:
            q=json.loads(line);z=score(q);rows.append(z);lang=q['language'];arm=q['id']
            if physical_all or (arm in ('DICE24','K0') and z['J5']) or (arm not in ('DICE24','K0') and checks[(arm,lang,'packets')]<8):
                checks[(arm,lang,'characters')]+=verify(q);checks[(arm,lang,'packets')]+=1
            if arm in ('DICE24','K0') and slow[(arm,lang)]<8:
                e,n=literal(q['H']);assert e==components(q['H'])[1]['F'] and n==z['F']['component'];slow[arm,lang]+=1
    save('rows.json',rows,dest)
    return rows,dict(physical=[dict(arm=a,language=l,kind=k,count=v) for (a,l,k),v in sorted(checks.items())],slow_F=[dict(arm=a,language=l,packets=v) for (a,l),v in sorted(slow.items())])
def pilot():
    clock('stage3_before');checkfreeze();assert read(D/'CONTROLS.json')['status']=='PASS';t=time.monotonic();dest=G/'pilot';generate('pilot',balanced(638000000,32),ARMS[:2],dest);rows,validation=process(dest,True);elapsed=time.monotonic()-t
    diff=[b['F']['component']-a['F']['component'] for a,b in zip(rows[::2],rows[1::2])];rank=signed_rank(diff);arms=ARMS[:];per_packet=elapsed/64;forecast=2*per_packet*(512+128*9);remaining=clock('pilot_forecast_before')
    dropped=[]
    for arm in ['BLOCK79','BLOCK72','BLOCK55','LOCK18','HARP83']:
        if forecast<=3600 and forecast+1200<remaining:break
        arms.remove(arm);dropped.append(arm);forecast=2*per_packet*(512+128*(len(arms)-2))
    status='UNPOWERED' if rank['p']>.05 else 'TIME_LIMIT' if forecast>3600 or forecast+1200>remaining else 'PASS'
    save('PILOT_ROWS.json',rows);save('PILOT_GATE.json',dict(status=status,rank=rank,seconds=elapsed,paired_differences=diff,doubled_main_forecast_seconds=forecast,arms=arms,dropped=dropped,validation=validation));clock('stage3_checkpoint')
def main():
    clock('stage4_before');checkfreeze();pilot=read(D/'PILOT_GATE.json');assert pilot['status']=='PASS';arms=pilot['arms'];trials=balanced(638100000,256);d=G/'main';d.mkdir();jobs=[]
    # References use first64 EN/64FI of the same balanced round-robin draws.
    for i,t in enumerate(trials):
        for arm in arms:
            if arm in ('DICE24','K0') or i<128:jobs.append(dict(id=arm,trial=t,stage='main'))
    save('jobs.json',jobs,d)
    with (d/'worker.log').open('w') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker638.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl'),str(START.timestamp()+9500)],cwd=ROOT,env=env(),check=True,stderr=log,timeout=3500)
    clock('main_generated');rows,validation=process(d);save('MAIN_ROWS.json',rows);save('VALIDATION.json',validation);save('MAIN_TABLES.json',describe(rows));clock('main_counted')
    # Gate is sealed before any target read. Its full held-out predictions are saved.
    gate=power(rows);gate.update(utc=dt.datetime.now(dt.timezone.utc).isoformat(),no_eye_access=True);save('POWER_GATE.json',gate);clock('stage4_checkpoint')
def replay():
    clock('validation_before');checkfreeze();rows=read(D/'MAIN_ROWS.json');tables=describe(rows);empty=G/'empty_rebuild';empty.mkdir();save('MAIN_TABLES.json',tables,empty);assert canonical(read(empty/'MAIN_TABLES.json'))==canonical(read(D/'MAIN_TABLES.json'))
    jobs=read(G/'main/jobs.json');ts=[];counts=collections.Counter()
    for t in dict.fromkeys(j['trial'] for j in jobs):
        lang='en' if t%9<3 else 'fi'
        if counts[lang]<4:ts.append(t);counts[lang]+=1
    dest=G/'seed_replay';dest.mkdir();selected=[j for j in jobs if j['trial'] in ts];save('jobs.json',selected,dest)
    with (dest/'worker.log').open('w') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker638.cjs'),str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(START.timestamp()+9500)],cwd=ROOT,env=env(),check=True,stderr=log,timeout=1200)
    old={}
    with (G/'main/packets.jsonl').open() as f:
        for line in f:
            q=json.loads(line)
            if q['trial'] in ts:old[q['id'],q['trial']]=q
    lookup={(r['id'],r['trial']):r for r in rows};chars=0;n=0
    with (dest/'packets.jsonl').open() as f:
        for line in f:
            q=json.loads(line);assert canonical(q)==canonical(old[q['id'],q['trial']]);assert canonical(score(q))==canonical(lookup[q['id'],q['trial']]);chars+=verify(q);n+=1
    save('REPLAY.json',dict(status='PASS',empty_table_rebuild='canonical JSON exact',balanced_blocks=8,trials=ts,packets=n,physical_characters=chars,seed_regeneration='exact full packets/keys/source/detector/rows'))
    seal_files=[D/n for n in ['CONTROLS.json','POWER_GATE.json','REPLAY.json','VALIDATION.json','MAIN_ROWS.json','MAIN_TABLES.json','FREEZE.json']];save('PRE_EYE_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in seal_files],no_eye_access=True));clock('validation_checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
