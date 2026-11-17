"""Controls, saved-state pilot and frozen independent practice restarts."""
import pf1360_common as c
from pf1360_common import *

def start():
    assert not (R/'START.json').exists()
    start=dt.datetime.fromisoformat('2026-11-17T07:15:33+00:00')
    dump('START',dict(start_utc=start.isoformat(),start_monotonic=time.monotonic()-(dt.datetime.now(dt.timezone.utc)-start).total_seconds(),hard_cap=14400,stage0_cap=1200,stage1_cap=2400,close_reserve=1500,workers=2,threads_per_worker=1,scope='synthetic only; no Eye input; no prohibited lane paths; no other-clone writes',owned=['scripts/pf1360_*','generated/pf1360/','results/portfolio_1360_20261117/','notes/PORTFOLIO_20261117.md','notes/IDEAS.md','notes/pending/','README.md','research map']))
    clock('start')

def stage0():
    clock('stage0_before',True)
    previous=read(ROOT/'results/disagree_1359_20261117/STAGE0.json');pins=[]
    for name in ('search','lm_en.bin','lm_en.npz','lm_fi.bin','lm_fi.npz'):
        rec=previous['pins'][name];assert pin(ROOT/rec['path'])==rec
        dest=G/name;shutil.copyfile(ROOT/rec['path'],dest)
        if name=='search':dest.chmod(0o755)
        assert pin(dest)['sha256']==rec['sha256'];pins.append(pin(dest))
    assert pin(G/'search')['sha256']=='a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba'
    panel=read(ROOT/'results/disagree_1359_20261117/PANEL.json')
    rec=next(r for r in panel['new'] if r['tag']=='fresh1_en_d1')['output'];assert pin(ROOT/rec['path'])==rec
    out=read(ROOT/rec['path']);p=read(ROOT/'generated/ln1350/inputs/fresh1_en.json')
    report=assess(p,out,-3.5);assert report['accepted']
    answer=read(ROOT/'generated/ln1350/answers/fresh1_en.json')
    correct=sum(x==y for rr,ss in zip(out['plaintext'],answer['plaintext']) for x,y in zip(rr,ss));assert correct==1027
    ni=G/'inputs/certificate.native_input';warm=G/'inputs/certificate.warm';dest=G/'outputs/certificate.native_output'
    native_input(p,ni);warm.write_text(' '.join(map(str,out['key']['q']+sum(out['key']['T'],[])))+'\n')
    timed([G/'search',ni,G/'lm_en.bin',dest,'0','1360000',warm],'exact_certificate_replay',30)
    got=parse(dest)
    assert got['key']==out['key'] and got['plaintext']==out['plaintext'] and abs(got['objective']-out['objective'])<1e-7
    assert assess(p,got,-3.5)['exact_reencrypt']
    k,_=keygen(1360007,7,3);text=[[1,2,0,1,2,2,1],[2,0,1,1,0,2]];ct=encrypt(text,k,7,3)
    assert decrypt(ct,k,7,3)==text and legal(k,7,3)
    seals=read(ROOT/'results/confsel_1356_20261117/FRESH_INPUTS.json');checked=[]
    for row in seals['rows']:
        for field in ('input','answer'):
            if field in row:
                assert pin(ROOT/row[field]['path'])==row[field]
                checked.append(dict(tag=row['tag'],field=field,**row[field]))
    assert len(seals['rows'])==5 and len(checked)==9
    elapsed=clock('stage0_after');assert elapsed<=1200
    dump('STAGE0',dict(status='PASS',pins=pins,certificate=dict(source=rec,replay=pin(dest),correct=correct,**report),tiny=dict(cards=7,letters=3,characters=13,roundtrip=True),seals=checked,fresh_answer_content_opened=False,free_bytes=shutil.disk_usage(ROOT).free,awake_seconds=elapsed))
    checkpoint('Stage 0 pinned replay and five seals PASS')

def dev_specs():
    rows=[]
    def add(path,packet,answer=None,field=None,label=None):
        rows.append(dict(state=path,packet=packet,answer=answer,field=field,label=label or Path(path).stem))
    for panel in read(ROOT/'results/disagree_1359_20261117/PANEL.json')['panels']:
        ap=panel['packet'].replace('/inputs/','/answers/')
        for member in panel['members']:add(member['path'],panel['packet'],ap,label='1359_'+member['tag'])
    for lang in ('en','fi'):
        for i in range(2):
            for j in range(3):
                base=f'{lang}{i}_r716';add(f'generated/rg1346/outputs/{base}_s{j}.json',f'generated/rg1346/inputs/{base}.json',f'generated/rg1346/answers/{base}.json',label=f'1346_{base}_s{j}')
    # Every saved 1350 final endpoint, including controls and historical nulls.
    for path in sorted((ROOT/'generated/ln1350/outputs').glob('*_FINAL.json')):
        obj=read(path);cfg=obj.get('config') or obj.get('fresh_config') or {}
        packet=cfg.get('packet')
        if not packet:
            raise AssertionError(('ENDPOINT_PACKET_UNRESOLVED',str(path),list(obj)))
        # The remaining 1350 Finnish answer is never opened: it has no endpoint.
        null='null' in Path(packet).stem
        add(str(path.relative_to(ROOT)),packet,None if null else packet.replace('/inputs/','/answers/'),label='1350_'+path.stem)
    for path in sorted((ROOT/'generated/ln1350/outputs').glob('ORACLE*.json')):
        base=path.stem.removeprefix('ORACLE_').removesuffix('_PLUS3').rsplit('_s',1)[0]
        add(str(path.relative_to(ROOT)),f'generated/rg1346/inputs/{base}.json',f'generated/rg1346/answers/{base}.json',field='certified_best',label='1350_'+path.stem)
    for tag in ('fresh0_en','fresh1_en','fresh2_fi','fresh_null_en'):
        add(f'generated/ln1350/outputs/{tag}_plain.json',f'generated/ln1350/inputs/{tag}.json',None if 'null' in tag else f'generated/ln1350/answers/{tag}.json',label='1350_'+tag+'_plain')
    for s in read(ROOT/'results/confsel_1356_20261117/DEV_STATES.json')['states']:
        add(s['state'],s['packet'],s['answer'],label='1356_saved_'+s['tag'])
    # Saved full-key certificate replays are endpoints, not selector-score arrays.
    for folder,filenames in [('cs1356',['replay_oracle.json','replay_blind_v2.json']),('sl1357',['certificate_replay.json'])]:
        for filename in filenames:
            add(f'generated/{folder}/outputs/{filename}','generated/rg1346/inputs/en1_r716.json','generated/rg1346/answers/en1_r716.json',field='certified_best',label=f'{folder}_{filename}')
    return rows

def pilot():
    begin=clock('stage1_before');rows=[];threshold=-2.46
    for s in dev_specs():
        p=read(ROOT/s['packet']);obj=read(ROOT/s['state']);out=asout(obj[s['field']]) if s['field'] else obj
        assert legal(out['key'],p['n'],p['a'])
        assert abs(lm_score(out['plaintext'],p['language'])-out['lm'])<1e-7
        report=assess(p,out,threshold)
        if s['answer']:
            answer=read(ROOT/s['answer']);correct=sum(x==y for rr,ss in zip(out['plaintext'],answer['plaintext']) for x,y in zip(rr,ss))
            target=correct>=1007
        else:correct=None;target=False
        rows.append(dict(**s,state_pin=pin(ROOT/s['state']),input_pin=pin(ROOT/s['packet']),correct=correct,target_at_least_98=target,**report))
    good=[r for r in rows if r['target_at_least_98']];bad=[r for r in rows if not r['target_at_least_98']]
    assert good and bad and any(r['correct'] is None for r in bad)
    errors=[r['label'] for r in rows if r['accepted']!=r['target_at_least_98']]
    go=not errors
    min_good=min(r['suffix_mean'] for r in good);max_bad=max(r['suffix_mean'] for r in bad)
    margin=dict(min_good_suffix_mean=min_good,max_bad_suffix_mean=max_bad,raw_lm_separation=min_good-max_bad,good_above_threshold=min_good-threshold,bad_below_threshold=threshold-max_bad,threshold=threshold,certified_bad_max=max((r['suffix_mean'] for r in bad if r['certified']),default=None))
    dump('DEV_SEPARATION',dict(status='GO' if go else 'STOP',rule=f'legal complete all-nine physical certificate and exact re-encryption; suffix conditional frozen 4gram LM mean >= {threshold} in packet language',threshold=threshold,rows=rows,total=len(rows),good=len(good),bad=len(bad),null_states=sum(r['correct'] is None for r in rows),errors=errors,margin=margin,seconds=clock('stage1_pilot_after')-begin,fresh_answers_parsed=False,development_only=True))
    assert clock('stage1_pilot_check')-begin<=2400
    if not go:
        dump('STAGE1',dict(status='STOP',reason='Development acceptance overlaps accuracy/null classes',errors=errors,margin=margin));checkpoint('Stage 1 STOP development accept overlap');return
    cases=read(ROOT/'results/confsel_1356_20261117/FRESH_INPUTS.json')['rows']
    for row in cases:
        shutil.copyfile(ROOT/row['input']['path'],G/'inputs'/Path(row['input']['path']).name)
    # Three null calls in waves 1,3,5. Plant queue order persists across waves;
    # accepted plants disappear only between waves. No answer affects allocation.
    freeze=dict(frozen_utc=utc(),status='GO',family='L1249,29 cards,27 letters including space,supplied readers floor(29x/27),reset per message,unknown names and moves',known=449,total=1027,threshold=threshold,rule='assess() in pinned pf1360_common.py; legal full physical certificate, exact all-nine re-encryption, suffix LM mean >= -3.5',accept_rule_source=pin(ROOT/'scripts/pf1360_common.py'),driver_source=pin(ROOT/'scripts/pf1360_run.py'),dev_separation=pin(R/'DEV_SEPARATION.json'),cases=cases,workers=2,threads_each=1,seconds_per_restart=1200,allocation='Waves of up to2: reserve one slot for null in waves1,3,5 (exactly3 null restarts even if accepted); other slots from persistent round-robin plant queue in manifest order, removing accepted plants between waves. No duplicate plant within a wave unless only one unresolved remains. Run all planned nulls even if plant gate already reached; stop after >=3 validated accepted plants plus3 nulls, or cannot launch full1200s wave before close reserve.',null_waves=[1,3,5],seeds={row['tag']:[136000000+10000*i+j for j in range(1,31)] for i,row in enumerate(cases)},gate='>=3/4 accepted and graded>=1007/1027, all residuals certified equivalent by legal planted+recovered witnesses for exact ciphertext; null3/3unaccepted and unreadable. Gate assessed at29card practice scope only; no Eye run.',seal='Commit each wave outputs and input-only decisions before accepted-answer reveal. Unresolved plants stay sealed if undecided; no accuracy-driven continuation or rule tuning.',budget='14400 awake seconds overall; no wave launches after elapsed+1200>12900;1200s includes relaxation/import/round/search; no warm-start or snapshot selection; endpoint only',pins=[pin(G/n) for n in ('search','lm_en.bin','lm_en.npz','lm_fi.bin','lm_fi.npz')]+[pin(ROOT/'scripts'/n) for n in ('tt1298_child.py','tt1298_search.cpp','rx1254_soft.py','nh1266_soft.py','tq1283_common.py','tq1283_child.py')],handoff_cap_per_unresolved_plant=30,stage1_start_awake=begin,fresh_answers_parsed=False)
    dump('FREEZE',freeze);dump('STAGE1',dict(status='GO',margin=margin,total=len(rows),good=len(good),bad=len(bad),null_states=sum(r['correct'] is None for r in rows),awake_seconds=clock('stage1_after')))
    dump('STATE',dict(wave=0,queue=[row['tag'] for row in cases if 'answer' in row],counts={row['tag']:0 for row in cases},accepted={},grades={},null_results=[],runs=[],verdict='UNDECIDED'))
    checkpoint('freeze input-only acceptance rule allocation and all seeds')

def child():
    import signal
    from scipy.optimize import linear_sum_assignment
    c.signal=signal;c.linear_sum_assignment=linear_sum_assignment
    for filename,names in [('rx1254_soft.py',{'sinkhorn','evidence','initialise'}),('nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'}),('tt1298_child.py',{'prepare','solve'})]:c.defs(ROOT/'scripts'/filename,names)
    c.solve(sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5]))

if __name__=='__main__':globals()[sys.argv[1]]()
