"""Stage controls and answer-free selector orchestration for SUFFIXLOC1357."""
from sl1357_common import *
from sl1357_select import suffix_input, selections

def stage0():
    clock('stage0_before',True)
    pins={}
    for binary,sha in [('search','a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba'),('refill','11babad34fa3b06a5c864fb68d69b97616badeb5a99be44a47f5cbd11bcb697a')]:
        src=ROOT/'generated/cs1356'/binary
        assert pin(src)['sha256']==sha
        shutil.copyfile(src,G/binary); (G/binary).chmod(0o755)
        assert pin(G/binary)['sha256']==sha; pins[binary]=pin(G/binary)
    for lang in ('en','fi'):
        for ext in ('npz','bin'):
            src=ROOT/f'generated/cs1356/lm_{lang}.{ext}'
            shutil.copyfile(src,G/src.name); pins[src.name]=pin(G/src.name)
    spec=read(ROOT/'results/confsel_1356_20261117/DEV_STATES.json')['states'][0]
    p=read(ROOT/spec['packet']); out=read(ROOT/spec['state']); pr=projection(p,out['key'])
    assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
    assert abs(lm_score(out['plaintext'])-out['lm'])<1e-7
    # A plateau is prefix-inconsistent: exact refill correctly says UNSAT.
    # A zero-search 1298 call replays its saved projected score without mutation.
    ni=G/'inputs/dev_replay.native_input'; warm=G/'inputs/dev_replay.warm'; dest=G/'outputs/dev_replay.native_output'
    native_input(p,ni); warm.write_text(' '.join(map(str,out['key']['q']+sum(out['key']['T'],[])))+'\n')
    timed([G/'search',ni,G/'lm_en.bin',dest,'0','135700',warm],'dev_replay_zero_search',15)
    native=parse(dest)
    assert native['key']==out['key'] and native['plaintext']==out['plaintext'] and abs(native['objective']-out['objective'])<1e-7
    old=ROOT/'results/lnsrepair_1350_20261117/en1_r716_s0_lns_v2_FINAL.json'; receipt=read(old)
    assert pin(ROOT/receipt['output']['path'])==receipt['output']
    cert=read(ROOT/receipt['output']['path']); pp='generated/rg1346/inputs/en1_r716.json'; packet=read(ROOT/pp)
    assert legal(cert['key'],29) and certificate(packet,cert['key'],cert['plaintext'])
    assert physical(cert['plaintext'],cert['key'],29)==packet['ciphertext']
    cfg=dict(tag='certificate_replay',packet=pp,state=receipt['output']['path'],B=[],N=[],cap=15,seed=135701)
    dest=G/'outputs/certificate_replay.json';timed([G/'refill',serialize(cfg),dest,'keys'],'certificate_replay',15)
    data=read(dest); got=asout(data['certified_best'])
    assert data['status']=='ALL' and data['prefix_completions']==1
    assert got['key']==cert['key'] and got['plaintext']==cert['plaintext'] and abs(got['lm']-cert['lm'])<1e-7
    k,_=keygen(1357007,7,3); text=[[1,2,0,1,2,2,1],[2,0,1,1,0,2]]
    ct=encrypt(text,k,7,3); assert decrypt(ct,k,7,3)==text
    seals=read(ROOT/'results/confsel_1356_20261117/FRESH_INPUTS.json'); checked=[]
    for row in seals['rows']:
        # Integrity hashes only: never parse any sealed fresh answer.
        for field in ('input','answer'):
            if field in row:
                assert pin(ROOT/row[field]['path'])==row[field]; checked.append(dict(tag=row['tag'],field=field,**row[field]))
    assert len(seals['rows'])==5 and len(checked)==9
    elapsed=clock('stage0_after');assert elapsed<=1500,'STAGE0_TIME_LIMIT'
    dump('STAGE0',dict(status='PASS',pins=pins,dev=dict(tag=spec['tag'],objective=pr['objective'],reader_hits=pr['reader_hits'],crib_hits=pr['crib_hits'],text_key_score_exact=True),certificate=dict(saved=receipt['output'],native=pin(dest),physical_all_nine=True,readability=readability(packet,cert)),toy=dict(cards=7,letters=3,characters=sum(map(len,text)),known_key_roundtrip=True),fresh_integrity=checked,fresh_answers_parsed=False,corrected_helper='Initial fixed-key refill of the inconsistent plateau correctly returned UNSAT; switched to zero-search 1298 replay, no successful selector or answer grading occurred before correction.',awake_seconds=elapsed))
    checkpoint('Stage 0 pinned tools and synthetic replay PASS')
    print(json.dumps(dict(stage0='PASS',awake_seconds=elapsed)),flush=True)

def check_selector():
    clock('selector_check_before',True)
    n,a=7,3;key,_=keygen(1357010,n,a);text=[[1,2,1,0,2,2,1],[2,0,1,2,1,0,2]]
    p=dict(n=n,a=a,readers=readers(n,a),language='en',ciphertext=encrypt(text,key,n,a),crib=[r[:3]+[None]*4 for r in text])
    ni=G/'inputs/check.txt';dest=G/'outputs/check.json';suffix_input(p,key,ni)
    timed([G/'suffix',ni,G/'lm_en.bin',dest,'30','1'],'selector_tiny',35);got=read(dest)
    def score(k):
        total=0;tables=tables_for('en');lookup={r:x for x,r in enumerate(p['readers'])};pt=[]
        for ct,cr in zip(p['ciphertext'],p['crib']):
            deck=k['q'][:];row=[]
            for y,forced in zip(ct,cr):
                r=deck.index(y);x=lookup.get(r);t=len(row);vals=tables[f'lp{min(t+1,4)}'][tuple(row[max(0,t-3):t])]
                if forced is not None:total+=20*(r==p['readers'][forced]);x=forced
                else:
                    if x is None:x=int(np.argmax(vals[:a]))
                    total+=float(vals[x])
                row.append(x);deck=[deck[(v+1)%n] for v in k['T'][x]]
            pt.append(row)
        return total,pt
    base,pt=score(key);assert abs(base-got['baseline'])<1e-7 and pt==[r['text'] for r in got['trace']]
    checks=[]
    for x in (1,2):
        vals=[]
        for t in itertools.permutations(range(n)):
            if list(t)==key['T'][x] or defect(t) not in (0,2) or any((t[r]+1)%n==p['readers'][x] for r in p['readers']):continue
            k=dict(q=key['q'],T=[r[:] for r in key['T']]);k['T'][x]=list(t);vals.append(score(k)[0]-base)
        row=next(r for r in got['rows'] if r['letter']==x)
        assert len(vals)==row['evaluated'] and abs(max(vals)-row['delta'])<1e-7
        checks.append(dict(letter=x,candidates=len(vals),best_delta=row['delta']))
    for r,s,delta in got['name_pairs']:
        k=dict(q=key['q'][:],T=key['T']);k['q'][r],k['q'][s]=k['q'][s],k['q'][r]
        assert abs(score(k)[0]-base-delta)<1e-7
    dump('SELECTOR_CHECK',dict(status='PASS',independent_pull_score_and_projected_decode=True,rows=checks,name_swaps=len(got['name_pairs']),binary=pin(G/'suffix'),source=pin(ROOT/'scripts/sl1357_suffix.cpp'),awake_seconds=clock('selector_check_after')))

def freeze():
    clock('stage1_freeze_before')
    assert read(R/'STAGE0.json')['status']=='PASS' and read(R/'SELECTOR_CHECK.json')['status']=='PASS'
    old=read(ROOT/'results/confsel_1356_20261117/DEV_STATES.json')['states'];states=[]
    for i,s in enumerate(old):
        states.append(dict(tag=s['tag'],packet=s['packet'],state=s['state'],v2_seed=135610000+i*100,packet_pin=pin(ROOT/s['packet']),state_pin=pin(ROOT/s['state'])))
    dump('FREEZE',dict(frozen_utc=utc(),family='L1249,29cards,27letters,reader floor(29x/27),reset per message,emit then pull(T+1),unknown names and moves',known_characters=449,total_characters=1027,states=states,selectors=dict(primary='S-LOC frozen first',S_LOC='Frozen1298 projected decode; first pair of consecutive8char suffix windows both mean surprisal>4.5nats; no onset if absent. Score each row and emitted initial name origin in positions onset-12 through onset, weight1/(1+distance), divided by sqrt(total decoded usage across all messages). Higher scores first; lowerID ties. Pick16 nonfixed rows and13names.',S_CF='Enumerate every legal different identity/3cycle/two-swap row with other key entries fixed; then all406name-pair swaps. Joint score20*known-prefix reader matches+redecoded unknown-suffix frozenLM; no projection invalid-reader penalty or distance term. Best change per row/name endpoint, descending, lowerID ties; cap180s/state for row search; always finish name swaps. Unevaluated row score-1e99. Pick16rows/13names.',S_HYB='S-LOC rows, priority to all letters absent from supplied prefixes when within16. Names:1350v2 name_block closure for those16rows, ordered by S-LOC name scores, trim13, backfill from same rank only if closure smaller.'),two_block_upper_bound='Freeze both blocks on initial input-only ranks. Second takes unselected entries before backfilling:16rows/13names each. Grade union as an optimistic two-round coverage ceiling for THIS nonadaptive schedule if first refill fixes everything inside it. No claim to bound adaptive re-ranking or actual refill success.',v2_control='Literal1350v2 block loop0..6 with unchanged RNG advancement and1356 per-state seeds;12row first ranked block and uncapped original27..29name closure; deliberately report unequal cut. 1356 blocks reused unchanged; random1024uniform16of26/13of29 blocks per state seed135720000+i.',grading='After all24first blocks and24second blocks sealed+committed, open only eight previously graded development answers; mean combined recall=(row recall+name recall)/2 averaged across8.',stage1_go='One frozen selector contains EVERY wrong row and name in>=3/8,including>=1en0 or prior-freshEN,and mean combined recall>v2.',stage2=dict(on='Stage1GO',seconds_per_arm_state=900,states=8,workers=2,seeds='135610000+i*100 for both arms',selector='Winning frozen selector; tie by complete count,mean recall,LOC/CF/HYB order. Recompute after each refill/anneal; cap selector by remaining total time.16/13cut.',control='Unchanged1350v2fullbudgetLNS',go='>=4/8certified98percent+equivalence,includingen0orpriorfreshEN,control lower;1350null uncertified/unreadable',readability='physical legal all-nine certificate AND unknown suffix LM mean>=-3.5'),stage3=dict(on='Stage2GO and>=6600seconds remain',fresh_manifest='results/confsel_1356_20261117/FRESH_INPUTS.json',seconds_plain=1200,seconds_selector=1200,cases='2EN,2FI,1null',sealing='all5outputs before answer reveal',pass_rule='>=3/4>=98percent with residual legal-key ciphertext equivalence and exact all-nine re-encryption;null uncertified and unreadable',less_time='FRESH_HANDOFF.json for lane3longjob, no fresh unseal here'),pins=[pin(ROOT/f'scripts/{s}') for s in ('sl1357_common.py','sl1357_run.py','sl1357_select.py','sl1357_suffix.cpp','tt1298_search.cpp','ln1350_refill.cpp','ln1350_lns.py','ln1350_lns_v2.py')],binary=pin(G/'suffix'),LM=[pin(G/f'lm_{l}.{ext}') for l in ('en','fi') for ext in ('npz','bin')],fresh_answers_opened=False,workers=2,all_writes='generated/sl1357,results/suffixloc_1357_20261117,task scripts and requested documentation'))
    checkpoint('freeze three suffix selectors and stop rules before answers',extras=['scripts/sl1357_select.py','scripts/sl1357_suffix.cpp'])

def select_all():
    clock('stage1_selection_before',True);f=read(R/'FREEZE.json')
    for p in f['pins']+[f['binary']]+f['LM']:assert pin(ROOT/p['path'])==p
    pending=f['states'][:];active=[];seals=[]
    try:
        while pending or active:
            while pending and len(active)<2:
                cfg=pending.pop(0);clock('launch_'+cfg['tag'],True)
                for field in ('packet','state'):assert pin(ROOT/cfg[field])==cfg[field+'_pin']
                p=read(ROOT/cfg['packet']);out=read(ROOT/cfg['state']);base=G/'workerroots'/cfg['tag'];base.mkdir(parents=True,exist_ok=True)
                suffix_input(p,out['key'],base/'input.txt');dest=base/'evidence.json';fd=(G/'tmp'/(cfg['tag']+'.log')).open('w');beg=time.monotonic()
                args=[str(G/'suffix'),str(base/'input.txt'),str(G/'lm_en.bin'),str(dest),'180','1']
                c=subprocess.Popen(args,cwd=base,stdout=fd,stderr=subprocess.STDOUT);active.append((c,cfg,fd,beg,dest,p,out))
                event('CHILDREN',dict(event='launch',tag=cfg['tag'],pid=c.pid,cap=190,args=args))
            for item in active[:]:
                c,cfg,fd,beg,dest,p,out=item
                if c.poll() is None and time.monotonic()-beg>190:c.kill()
                if c.poll() is None:continue
                c.wait();fd.close();active.remove(item);event('CHILDREN',dict(event='reap',tag=cfg['tag'],pid=c.pid,returncode=c.returncode,seconds=time.monotonic()-beg));assert c.returncode==0,(cfg['tag'],(G/'tmp'/(cfg['tag']+'.log')).read_text())
                data=read(dest);assert [r['text'] for r in data['trace']]==out['plaintext'] and abs(data['projection_objective']-out['objective'])<1e-7
                selected=selections(p,out,data,cfg['v2_seed']);sp=G/'outputs'/(cfg['tag']+'_SELECTED.json');write(sp,selected)
                seals.append(dict(tag=cfg['tag'],output=pin(sp),evidence=pin(dest),selectors=selected['selectors'],v2_control=selected['v2_control'],cf_status=data['status'],seconds=data['seconds'],evaluated=selected['evaluated']))
                print(json.dumps(dict(tag=cfg['tag'],seconds=data['seconds'],cf_status=data['status'],evaluated=selected['evaluated'])),flush=True)
            if active:time.sleep(.5)
    finally:
        for c,cfg,fd,beg,dest,p,out in active:
            if c.poll() is None:c.kill()
            c.wait();fd.close();event('CHILDREN',dict(event='reap',tag=cfg['tag'],pid=c.pid,returncode=c.returncode,exception=True))
    assert len(seals)==8
    dump('STAGE1_SEALS',dict(sealed_utc=utc(),rows=seals,all24first_and24second_blocks_sealed_before_answers=True,native_answer_files_supplied=False))
    checkpoint('seal all suffix selector blocks before development grading',extras=['scripts/sl1357_select.py','scripts/sl1357_suffix.cpp'])

if __name__=='__main__': globals()[sys.argv[1]]()
