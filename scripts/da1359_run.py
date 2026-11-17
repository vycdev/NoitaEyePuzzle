"""DISAGREE1359 controls and input-only restart panel; task-local writes."""
import da1359_common as c
from da1359_common import *
from da1359_select import disagreement, selectors

def stage0():
    # Replay the already-audited controls with this module's own storage/clock.
    c.defs(ROOT/'scripts/sl1357_run.py',{'stage0'})
    c.stage0()
    states=read(ROOT/'results/confsel_1356_20261117/DEV_STATES.json')['states']
    rows=[]
    for s in states:
        p=read(ROOT/s['packet']); out=read(ROOT/s['state'])
        # Only source metadata is retained here, no error grading.
        ans=read(ROOT/s['answer'])
        rows.append(dict(s,plant_seed=ans['seed'],book=ans['book'],
                         search_seed=out.get('seed',out.get('fresh_config',{}).get('seed')),
                         packet_pin=pin(ROOT/s['packet']),state_pin=pin(ROOT/s['state']),
                         known=sum(x is not None for rr in p['crib'] for x in rr)))
    dump('DEV_STATES',dict(states=rows,metadata_only=True,all_known_449=all(s['known']==449 for s in rows)))
    checkpoint('Stage 0 development plant and seed inventory')

def exhaustive():
    clock('disagreement_check_before',True)
    n,a=7,3; key,_=keygen(1359007,n,a); rows=[]
    # An independent physical push representation is converted back to pull
    # rows, exhaustively for every legal seven-card row at each reader.
    for x in range(a):
        cat=[list(t) for t in itertools.permutations(range(n))
             if defect(t) in (0,2) and not any((t[r]+1)%n==readers(n,a)[x] for r in readers(n,a))]
        ref=key['T'][x]; count=0
        for t in cat:
            push=inverse([(v+1)%n for v in t])
            reconstructed=[(push.index(r)-1)%n for r in range(n)]
            assert reconstructed==t
            other=dict(q=key['q'],T=[r[:] for r in key['T']]);other['T'][x]=t
            dr,dn=disagreement(key,[other])
            assert dr[x]==float(any(push[r]!=inverse([(v+1)%n for v in ref])[r] for r in range(n)))
            assert not any(dn);count+=1
        rows.append(dict(letter=x,legal_rows=count))
    count=0
    for q in itertools.permutations(range(n)):
        other=dict(q=list(q),T=key['T']);dr,dn=disagreement(key,[other]);pos=inverse(q)
        assert not any(dr)
        assert dn==[float(pos[key['q'][r]]!=r) for r in range(n)]
        count+=1
    # All fractions for panels K2..4 and all 2^3 disagreement patterns.
    fraction_checks=0
    for pattern in itertools.product((0,1),repeat=3):
        others=[]
        for bit in pattern:
            z=dict(q=key['q'][:],T=[r[:] for r in key['T']])
            if bit:z['q'][0],z['q'][1]=z['q'][1],z['q'][0]
            others.append(z)
        for k in (1,2,3):
            assert disagreement(key,others[:k])[1][0]==sum(pattern[:k])/k
            fraction_checks+=1
    dump('SELECTOR_CHECK',dict(status='PASS',cards=n,names_exhausted=count,legal_row_checks=rows,
                              fraction_checks=fraction_checks,coordinates='q[initial physical origin], T[letter][physical pull destination]'))

def freeze():
    clock('stage1_before',True);exhaustive()
    states=read(R/'DEV_STATES.json')['states'];panels=[];jobs=[]
    for plant in ('en0_r716','en1_r716','fresh0_en','fresh1_en'):
        s=next(s for s in states if Path(s['packet']).stem==plant)
        members=[]
        if plant.startswith('en'):
            for j in range(3):
                path=f'generated/rg1346/outputs/{plant}_s{j}.json';out=read(ROOT/path)
                assert 1190<out['seconds']<=1200
                members.append(dict(tag=f'{plant}_s{j}',path=path,seed=out['seed'],cap=1200,reused=True,pin=pin(ROOT/path)))
        elif plant=='fresh0_en':
            path='generated/ln1350/outputs/fresh0_en_plain.json';out=read(ROOT/path)
            assert out['phase_cap_seconds']==1200 and 1190<out['seconds']<=1200
            members.append(dict(tag='fresh0_en_plain',path=path,seed=1350040000,cap=1200,reused=True,pin=pin(ROOT/path)))
        for j in range(len(members),3):
            tag=f'{plant}_d{j}';seed=135900000+100*len(panels)+j
            path=f'generated/da1359/outputs/{tag}.json'
            job=dict(tag=tag,packet=s['packet'],path=path,seed=seed,cap=1200,reused=False)
            members.append(job);jobs.append(job)
        panels.append(dict(plant=plant,packet=s['packet'],members=members))
    assert len(jobs)==5
    dump('FREEZE',dict(frozen_utc=utc(),K=3,K4='NOT_RUN: nine missing1200s calls require five waves=6000s >4500s stage cap',
        family='L1249 p29 A27 readers floor(29x/27), unknown names/moves; reset; emit then cyclic advance then legal move',
        known=449,total=1027,states=states,panels=panels,jobs=jobs,workers=2,threads_each=1,
        selectors=dict(D_RANK='Fraction of other independent panel restarts differing from target at each exact T row and q initial origin; descending fraction, descending1357S-CF score, lower ID;16rows/13names.',
            D_ALL='Every nonfixed row/name with positive disagreement; uncapped diagnostic plus cuts16/13 and19/9, the two separately demonstrated1350 envelopes; same ranking asD-RANK.',
            K_curve='K2,K3 only. If target is a panel member, use it plus firstK-1 other canonical members; otherwise compare target to firstK members. K4 unmeasured; no extrapolation.',
            controls='Reuse literal1357 sealed S-CF16/13 and1350v2 first ranked12row/uncapped name closure. For each state,selector,K:1024 uniform random blocks with exactly the selected sizes; seed135920000+state_index*10000+K*100+selector_index.'),
        control_seals=pin(ROOT/'results/suffixloc_1357_20261117/STAGE1_SEALS.json'),
        grading='Seal+commit every block and random-draw hash before loading development error sets. Mean row/name recalls across8 states; combined equal mean of those two.',
        stage1_go='D-RANK or cappedD-ALL contains ALL planted wrong rows+names in>=3/8 including en0 or priorfreshEN and combined recall>v2; select by complete count then combined recall thenD-RANK,16x13,19x9.',
        stage2=dict(on='Stage1GO',cap_per_state=900,states=8,loop='unchanged1350v2full_child; replace block() only with winning disagreement selector; fixed restart reference panel, recompute disagreement and S-CF after each iteration, selector time included in900s;20srefill+60sanneal; retain highestLM physical certificate.',
            control='saved1350v2sixEN; freshEN rerun900s each if time allows',null='1350null_en1 shuffled-suffix packet;900s same selector usingen1 panel',
            go='>=4/8 certified>=1007characters with legal full-ciphertext equivalence, control lower, null no readable certificate',seed='135930000+state_index*100'),
        stage3='Stage2GO only: write resumableFRESH_HANDOFF for four sealed1356plants+null, never parse fresh answers',
        pins=[pin(ROOT/f'scripts/{name}') for name in ('da1359_common.py','da1359_run.py','da1359_select.py','tt1298_search.cpp','tt1298_child.py','ln1350_lns_v2.py','ln1350_lns.py','sl1357_select.py')],
        binary=pin(G/'search'),refill=pin(G/'refill'),fresh_answers_parsed=False,stage1_start_monotonic=time.monotonic()))
    checkpoint('freeze K3 restart panel and disagreement selectors',extras=['scripts/da1359_select.py'])

def child():
    import signal
    from scipy.optimize import linear_sum_assignment
    c.signal=signal;c.linear_sum_assignment=linear_sum_assignment
    for path,names in [('rx1254_soft.py',{'sinkhorn','evidence','initialise'}),
                       ('nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'}),
                       ('tt1298_child.py',{'prepare','solve'})]:c.defs(ROOT/'scripts'/path,names)
    c.solve(sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5]))

def panel():
    f=read(R/'FREEZE.json');clock('stage1_panel_before',True)
    for p in f['pins']+[f['binary'],f['refill']]:assert pin(ROOT/p['path'])==p
    active=[];pending=f['jobs'][:];seals=[]
    try:
        while pending or active:
            while pending and len(active)<2:
                j=pending.pop(0);clock('panel_launch_'+j['tag'],True)
                assert time.monotonic()-f['stage1_start_monotonic']+1200<4500
                fd=(G/'tmp'/(j['tag']+'.log')).open('w');beg=time.monotonic();env=os.environ.copy();env['TT1298_STARTED_MONO']=str(beg)
                proc=subprocess.Popen([PY,'-B',str(Path(__file__)), 'child',str(ROOT/j['packet']),str(ROOT/j['path']),'1200',str(j['seed'])],stdout=fd,stderr=subprocess.STDOUT,env=env)
                active.append((proc,j,fd,beg));event('WORKERS',dict(event='launch',pid=proc.pid,**j))
            for proc,j,fd,beg in active[:]:
                if proc.poll() is None:
                    assert time.monotonic()-beg<1210,('OWN_WORKER_WATCHDOG',j['tag'])
                    continue
                proc.wait();fd.close();active.remove((proc,j,fd,beg));event('WORKERS',dict(event='reap',pid=proc.pid,returncode=proc.returncode,seconds=time.monotonic()-beg,tag=j['tag']))
                assert proc.returncode==0,(j['tag'],(G/'tmp'/(j['tag']+'.log')).read_text()[-3000:])
                out=read(ROOT/j['path']);assert out['seed']==j['seed'] and 1190<out['seconds']<=1200
                seals.append(dict(tag=j['tag'],output=pin(ROOT/j['path']),seconds=out['seconds'],seed=j['seed']))
                event('PANEL_SEALS',seals[-1]);print(json.dumps(seals[-1]),flush=True)
            if active:time.sleep(3)
    finally:
        for proc,j,fd,beg in active:
            # Each worker owns a bounded native child; let it reap that child.
            proc.wait(timeout=max(1,1210-(time.monotonic()-beg)));fd.close()
    dump('PANEL',dict(K=3,new=seals,panels=f['panels'],seconds=time.monotonic()-f['stage1_start_monotonic'],answers_parsed=False))
    checkpoint('completed input-only K3 restart panel',extras=['scripts/da1359_select.py'])

if __name__=='__main__':globals()[sys.argv[1]]()
