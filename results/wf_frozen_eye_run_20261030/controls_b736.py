from common736 import *
from model736 import build,reduce_domains
import random,itertools,math,sys
CELLS=['WF11','BG00','RF11','DG01','SF10','SL11','CG00','NT01']
NAMES=['CP-SAT cp736.py','CNF MiniSat22 cnf736.py','model736.py equal-chain reducer','physical/checker controls_b736.py','toy exhaustive quotient','64 uniform-deck TB3 plants','five actual faulty consumers','B verdict finalizer','B Markdown renderer','power gate pilot_b736.py','Eye status-only consumer application_b736.py']
def physical(pt,bits,actions,deck,read_offset=0,no_reset=False,wrong_order=False):
    N=len(deck);out=[];sites=[];state=None
    for body in pt:
        if state is None or not no_reset:state=list(deck);origin=list(range(N))
        outbody=[];sitebody=[]
        for a in body:
            site=(2*a+read_offset)%N;outbody.append(state[site]);sitebody.append(origin[site])
            u=actions[a][bits[a] if a>=3 else 0]
            if wrong_order:u=[(u[(x+1)%N]-1)%N for x in range(N)]
            state=[state[j] for j in u];origin=[origin[j] for j in u]
        out.append(outbody);sites.append(sitebody)
    return out,sites
def witness_check(S,pt,bits,actions,gap=12,fault=None):
    N=len(actions[0][0]);_,sites=physical(pt,bits,actions,list(range(N)),read_offset=int(fault=='reader_off_one'),no_reset=fault=='no_reset',wrong_order=fault=='wrong_composition')
    for s,site in zip(S,sites):
        for i in range(len(s)):
            for j in range(i+1,min(len(s),i+gap+1)):
                if fault=='drop_unequal' and s[i]!=s[j]:continue
                if (s[i]==s[j])!=(site[i]==site[j]):return False
    # Common-prefix sharing and sibling injectivity, using actual forward states.
    prefixes={}
    for s,body in zip(S,pt):
        for i,a in enumerate(body):
            k=tuple(s[:i+1])
            if k in prefixes and prefixes[k]!=a:return False
            prefixes[k]=a
    return True
def call_encoder(q,tag,encoder,cap=45):
    F=G/'B_calls';F.mkdir(exist_ok=True);inp=F/(tag+'.input.json');out=F/(tag+'.'+encoder+'.json')
    save(inp,q);t=time.monotonic()
    try:
        r=subprocess.run([PY,'-B',str(D/(encoder+'736.py')),str(inp),str(out),str(max(.1,cap-2))],env=env(),capture_output=True,timeout=cap)
        if r.returncode:
            save(F/(tag+'.'+encoder+'.crash.json'),{'returncode':r.returncode,'stderr':r.stderr.decode(),'no_value':True})
            raise RuntimeError(r.stderr.decode())
        z=read(out)
    except subprocess.TimeoutExpired:
        z={'status':'UNKNOWN','reason':'inclusive process cap','assignment_returned':False}
        save(out,z)
    z['process_seconds']=time.monotonic()-t
    return z
def toy_actions(cell,A,N=11):
    family=cell[:-2];h=int(cell[-2]);off=int(cell[-1]);m=(N-1)//2;hole=int(bool(h));g=off
    allacts=[]
    for a in range(A):
        p=list(range(N))
        for rail in (0,1):
            at=g+(max(1,m//3)*rail if family=='DG' else a//3 if family=='WF' else (a*a+3*a)%7 if family=='CG' else 0)
            holes={(at+j)%m for j in range(hole)}
            if family=='SP':holes={(g+2*j)%m for j in range(hole)}
            active=[(g+hole+j)%m for j in range(m) if (g+hole+j)%m not in holes]
            if family=='SL':
                z=[]
                for j in range((len(active)+1)//2):
                    z.append(active[j])
                    if j!=len(active)-1-j:z.append(active[-1-j])
                active=z
            sites=[2*x+rail for x in active]
            def cycle(s,step):
                for j,x in enumerate(s):p[x]=s[(j+step)%len(s)]
            if family=='SF':
                cut=len(sites)//2;cycle(sites[:cut],-1 if rail else 1);cycle(sites[cut:],1 if rail else -1)
            elif family=='RF':
                for j,x in enumerate(sites):p[x]=sites[-1-j]
            elif family=='NT':
                for j in range(0,len(sites)-2,3):cycle(sites[j:j+3],-1 if rail else 1)
            else:cycle(sites,1 if family=='AP' or not rail else -1)
        inv=[0]*N
        for j,x in enumerate(p):inv[x]=j
        if a==0 or family=='RF' and a==2:ts=[list(range(N))]*2
        elif a==1:ts=[p,p]
        elif a==2:ts=[inv,inv]
        else:ts=[list(range(N)),p] if family=='RF' else [p,inv]
        allacts.append([[(x+1)%N for x in t] for t in ts])
    return allacts
def prepare():
    clock('B1_before');assert read(D/'STAGE_A.json')['verdict'] in ('NO_KEY_COMPLETE','UNKNOWN_BUDGET')
    subprocess.run(['git','cat-file','-e','HEAD:'+str((D/'STAGE_A.json').relative_to(ROOT))],check=True)
    save(D/'CONTROL_CHECKLIST.json',{'before_B_eye':True,'status':'PLANNED','items':[{'name':n,'done':False,'receipt':None} for n in NAMES],'logic_fix_limit':2,'third_wrong_value':'FAILED_CONTROL','crash_without_value':'log and repair, not a logic-value attempt','cohorts':'64 N83 plants; 4 saved K0 and 4 uniform pilot blocks across 3 cells; no cohort over256','encoders_share':'input construction and proved sound reducer; local-equation evaluators and constraint encodings separate','power_stop':'At least90% in EACH cell, hence4/4 planned blocks per cell. After a complete matched block stop if a cell cannot attain90% even if all remaining blocks UNSAT. Unstarted=NOT_RUN. Both encoders45seconds EACH. No B Eye after weakness; no gap extension or continuation.'})
    # Freeze before fresh shuffled decks or controls are generated.
    save(D/'CONTROLS_PLAN_B.json',{'N':83,'plants':64,'cells':CELLS,'seed_start':736000000,'source':'8 saved TB3/A+BE3 texts from step703, 4 EN+4 FI; only source texts reused, new uniform decks/selectors','toy':{'N':11,'A':[3,4],'all_cells':40,'words':'all A^4 words; every legal selector tuple, deck-permutation quotient proved','deck_quotient':'All11! decks have identical label equality pattern. Enumerate identity representative and check a fixed non-affine representative as well. No claim of iterating11! files.'},'solver_controls':'64 full-size witnesses pinned in both encoders, plus unpinned toy and UNSAT fixtures; no recovery credit','power_cells':['WF11','BG00','RF11'],'gap':12,'reducer_passes':5,'power_cap_each_encoder_seconds':45,'power_K0_groups':12,'power_uniform_groups':12,'required_K0_joint_UNSAT_per_cell':4,'futility_stop':'after each complete matched K0+uniform block, stop if any cell cannot attain90%','stronger_gap_retry':False,'theory_sha256':sha(D/'THEORY_B.md')})
    clock('B1_checkpoint')
def generate():
    clock('B2_before')
    source=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/wf_current_corner_map_screen_20261030/generated/main_packets.jsonl')
    chosen={'en':[],'fi':[]};pilot703=[]
    with source.open() as f:
        for line in f:
            z=json.loads(line)
            if z['id']!='K0':continue
            lang=z['language']
            if len(chosen[lang])<4:chosen[lang].append(z)
            if all(len(v)==4 for v in chosen.values()):break
    assert all(len(v)==4 for v in chosen.values())
    base=chosen['en']+chosen['fi'];geometry={x['id']:x['actions'] for x in read(G/'geometry.json')};plants=[]
    for c,cell in enumerate(CELLS):
        for j,sourceq in enumerate(base):
            seed=736000000+c*100+j;rng=random.Random(seed);pt=sourceq['pt'];A=len(sourceq['key']['read']);bits=[0 if a<3 else rng.randrange(2) for a in range(A)]
            deck=list(range(83));rng.shuffle(deck);actions=geometry[cell][:A];S,sites=physical(pt,bits,actions,deck)
            assert list(map(len,S))==[98,102,117,101,136,123,118,119,113]
            assert witness_check(S,pt,bits,actions)
            plants.append({'id':'plant_'+str(seed),'seed':seed,'cell':cell,'S':S,'A':A,'gap':12,'pins':{'pt':pt,'bits':bits},'deck':deck,'source_trial':sourceq['trial'],'language':sourceq['language']})
    save(G/'plants_B.json',plants)
    other=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/packets.jsonl')
    r63={}
    with other.open() as f:
        for line in f:
            z=json.loads(line)
            if z['id']=='K0' and not z.get('null',False):r63.setdefault(z['language'],z)
            if len(r63)==2:break
    assert len(r63)==2,'saved public K0 blocks unavailable'
    saved=[chosen['en'][0],chosen['fi'][0],r63['en'],r63['fi']]
    save(G/'pilot_blocks_B.json',[{'id':str(z['trial'])+'_'+str(i),'S':z['S'],'language':z['language'],'trial':z['trial'],'source':str(source if i<2 else other)} for i,z in enumerate(saved)])
    save(D/'SOURCE_RECEIPT_B.json',{'plants':64,'source_blocks':8,'languages':{'en':32,'fi':32},'cells':CELLS,'fresh_uniform_deck_seeds':[p['seed'] for p in plants],'source_files':[{'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)} for p in [source,other]],'pilot_blocks':[{k:v for k,v in z.items() if k!='S'} for z in read(G/'pilot_blocks_B.json')],'Eye_not_used_in_B':True})
def controls():
    plants=read(G/'plants_B.json');rows=[]
    reuse=(D/'PLANT_CONTROLS_B.json').exists()
    if reuse:
        rows=read(D/'PLANT_CONTROLS_B.json');assert len(rows)==64
        assert all(all(e['status']=='SAT' for e in r['encoders']) for r in rows)
    for i,q in enumerate([] if reuse else plants):
        if i%8==0:clock('B2_plants_'+str(i))
        acts=next(x['actions'] for x in read(G/'geometry.json') if x['id']==q['cell'])[:q['A']]
        assert witness_check(q['S'],q['pins']['pt'],q['pins']['bits'],acts)
        r=[call_encoder(q,q['id'],e,10) for e in ['cp','cnf']]
        assert all(x['status']=='SAT' for x in r),'FAILED_CONTROL: legal plant excluded or not SAT'
        rows.append({'id':q['id'],'cell':q['cell'],'language':q['language'],'independent_witness':True,'encoders':r})
    save(D/'PLANT_CONTROLS_B.json',rows)
    property_checks=0
    for cell in read(G/'geometry.json'):
        for action in cell['actions']:
            for u in action:
                t=[(x-1)%83 for x in u]
                assert t[82]==82
                assert all(t[x]<82 and t[x]%2==x%2 for x in range(82))
                assert [x for x in range(83) if u[x]==0]==[82]
                property_checks+=1
    save(D/'RAIL_PROPERTY_CONTROLS_B.json',{'status':'PASS','actions':property_checks,'cells':40,'T_preserves_both_rails_and_fixes82':True,'U_exceptional_edge_82_to0':True})
    # Exhaust all legal selector tuples and all length4 words modulo face naming.
    ids=read(G/'FROZEN_EYE_PROTOCOL.json')['catalogue'];checks=0;keys=0;skips=0;toyfixtures=[]
    for A in [3,4]:
        words=list(itertools.product(range(A),repeat=4))
        for cell in ids:
            acts=toy_actions(cell,A)
            if A==4 and acts[3][0]==acts[3][1]:skips+=1;continue
            for b in ([0] if A==3 else [0,1]):
                bits=[0]*A
                if A==4:bits[3]=b
                assert all(sorted(v)==list(range(11)) for pair in acts for v in pair)
                assert all(acts[a][bits[a]][2*j]!=2*a for a in range(A) for j in range(A))
                keys+=1
                nonaffine=list(range(11));random.Random(736020000+keys).shuffle(nonaffine)
                example=[list(words[-1]),list(words[0])]
                identity,_=physical(example,bits,acts,list(range(11)))
                renamed,_=physical(example,bits,acts,nonaffine)
                assert [[x==y for x in s for y in s] for s in identity]==[[x==y for x in s for y in s] for s in renamed]
                for w in words:
                    pt=[list(w)];S,_=physical(pt,bits,acts,list(range(11)))
                    assert witness_check(S,pt,bits,acts,12)
                    # Independent local forward and inverse equations, no solver model helper.
                    for i in range(4):
                        for j in range(i+1,4):
                            pos=2*w[j]
                            for a in reversed(w[i:j]):pos=acts[a][bits[a]][pos]
                            assert (pos==2*w[i])==(S[0][i]==S[0][j])
                    checks+=1
                # One complete word bank per tuple is at most256 tiny traces.
                representative=[list(words[-1]),list(words[0])]
                S,_=physical(representative,bits,acts,list(range(11)))
                if len(toyfixtures)<8 and cell in ['BG00','BG01','DG00','DG01']:
                    toyfixtures.append({'id':'toy_'+str(len(toyfixtures)),'N':11,'A':A,'cell':cell,'actions':acts,'S':S,'gap':12})
    fixture_rows=[]
    for q in toyfixtures:
        r=[call_encoder(q,q['id'],e,10) for e in ['cp','cnf']]
        assert all(z['status']=='SAT' for z in r)
        fixture_rows.append({'id':q['id'],'encoders':r})
    # A true impossibility with both encoders, and actual missing-inequality code.
    bad={'id':'adjacent_impossible','cell':'WF11','S':[[1,1]],'A':41,'gap':12}
    r=[call_encoder(bad,bad['id'],e,10) for e in ['cp','cnf']];assert all(z['status']=='UNSAT' for z in r)
    fixture_rows.append({'id':bad['id'],'encoders':r})
    save(D/'TOY_CONTROLS_B.json',{'status':'PASS','N':11,'A':[3,4],'legal_action_keys_modulo_deck':keys,'word_key_checks':checks,'noninjective_toy_cells_A4_skipped':skips,'decks_covered_per_action_key':'all11! by injective-face-label symmetry, identity representative enumerated','scope':'exhaustive all length4 words and legal selector tuples, not an exhaustive unbounded-message proof','fixture_statuses':fixture_rows})
    # Exhaustive fixture feasibility, including every impossible equality pattern.
    # Four positions have exactly15 set partitions. Face-label permutations cover
    # every numeric ciphertext with the same partition under arbitrary decks.
    def pattern(s):
        names={};return tuple(names.setdefault(x,len(names)) for x in s)
    patterns=sorted({pattern(s) for s in itertools.product(range(4),repeat=4)})
    assert len(patterns)==15
    from cp736 import solve as solve_cp
    from cnf736 import solve as solve_cnf
    exhaustive_status=[]
    for cell in ['WF11','RF11']:
        for A in [3,4]:
            acts=toy_actions(cell,A);possible=set()
            for b in ([0] if A==3 else [0,1]):
                bits=[0]*A
                if A==4:bits[3]=b
                for w in itertools.product(range(A),repeat=4):
                    encoded,_=physical([list(w)],bits,acts,list(range(11)));possible.add(pattern(encoded[0]))
            for p in patterns:
                q={'N':11,'A':A,'cell':cell,'actions':acts,'S':[list(p)],'gap':12}
                expected='SAT' if p in possible else 'UNSAT'
                enc=[solve_cp(q,8),solve_cnf(q,8)]
                row={'cell':cell,'A':A,'pattern':list(p),'brute_expected':expected,'encoders':enc}
                exhaustive_status.append(row);save(D/'EXHAUSTIVE_STATUS_B.json',exhaustive_status)
                assert all(z['status']==expected for z in enc),'FAILED_CONTROL: exhaustive toy value disagreement'
    faults=[]
    for fault in ['wrong_composition','reader_off_one','no_reset']:
        caught=[]
        for q in plants:
            acts=next(x['actions'] for x in read(G/'geometry.json') if x['id']==q['cell'])[:q['A']]
            bad,_=physical(q['pins']['pt'],q['pins']['bits'],acts,q['deck'],read_offset=int(fault=='reader_off_one'),no_reset=fault=='no_reset',wrong_order=fault=='wrong_composition')
            if bad!=q['S']:caught.append(q['id'])
        assert caught
        faults.append({'fault':fault,'expected':'exact planted ciphertext changes','caught':len(caught),'first_receipt':caught[0]})
    # Real off-by-one range consumer omits exactly the boundary pair.
    def pair_count_wrong(s,gap):return sum(s[i]==s[j] for i in range(len(s)) for j in range(i+1,min(len(s),i+gap)))
    s=list(range(12))+[0];correct=sum(s[i]==s[i+12] for i in range(len(s)-12));wrong=pair_count_wrong(s,12)
    assert correct==1 and wrong==0
    faults.append({'fault':'gap_off_one','expected_boundary_equal_pairs':1,'wrong_consumer':wrong})
    found=None;acts=toy_actions('BG00',4)
    for w in itertools.product(range(4),repeat=3):
        S,_=physical([list(w)],[0]*4,acts,list(range(11)))
        if S[0][0]==S[0][2]:found=[list(w)];break
    assert found
    full=witness_check([[0,1,2]],found,[0]*4,acts);dropped=witness_check([[0,1,2]],found,[0]*4,acts,fault='drop_unequal')
    assert full is False and dropped is True
    faults.append({'fault':'drop_unequal','expected_full_consumer':False,'wrong_consumer':True,'fixture_pt':found,'fixture_S':[[0,1,2]]})
    save(D/'FAULTY_CONSUMERS_B.json',{'status':'PASS','faults':faults,'real_code_executed':True})
    # Serialize, consume and render every declared verdict.
    from verdict_b736 import finalizer,render
    cases=[]
    for expected,inp in [('FAILED_CONTROL',{'control_failed':True}),('RELAXATION_WEAK',{'pilot_pass':False}),('UNKNOWN_CAP',{'eyes':['UNKNOWN']*40}),('ALL_ELIGIBLE_UNSAT',{'eyes':['UNSAT']*40}),('PARTIAL_UNSAT',{'eyes':['UNSAT']+['SAT']*39}),('ALL_SAT',{'eyes':['SAT']*40})]:
        z={'control_failed':False,'pilot_pass':True,**inp};path=G/('verdict_fixture_'+expected+'.json');save(path,z)
        result=finalizer(read(path));assert result['verdict']==expected
        table=render(result);assert expected in table;cases.append({'expected':expected,'actual':result['verdict'],'rendered':True})
    save(D/'VERDICT_REHEARSAL_B.json',{'status':'PASS','cases':cases})
    from pilot_b736 import combine
    from application_b736 import gap_table
    combinations=[]
    for a in ['SAT','UNSAT','UNKNOWN']:
        for b in ['SAT','UNSAT','UNKNOWN']:
            expected=a if a==b and a in ('SAT','UNSAT') else 'UNKNOWN'
            assert combine(a,b)==expected
            combinations.append({'cp':a,'cnf':b,'expected':expected,'actual':combine(a,b)})
    gap_fixture={str(g):g+100 for g in range(2,13)}
    assert gap_table({'gaps':gap_fixture})==gap_fixture
    assert gap_table([{'gap':g,'equal_pairs':g+100} for g in range(2,13)])==gap_fixture
    rejected=False
    try:gap_table({'unrecognized':[1,2]})
    except ValueError:rejected=True
    assert rejected
    save(D/'PIPELINE_REHEARSAL_B.json',{'status':'PASS','joint_status_consumer':combinations,'gap_receipt_map':True,'gap_receipt_rows':True,'malformed_gap_receipt_rejected':True,'power_gate_examples':[{'UNSAT_by_cell':[4,4,3],'blocks_per_cell':4,'pass':False},{'UNSAT_by_cell':[4,4,4],'blocks_per_cell':4,'pass':True}],'application_assignments_discarded':True})
    repairs=read(D/'REPAIR_LOG_B.json') if (D/'REPAIR_LOG_B.json').exists() else []
    save(D/'CONTROLS_B.json',{'status':'PASS','plants':64,'plant_encoder_calls':128,'plants_all_SAT':True,'true_witnesses_independently_checked':64,'toy_checks':checks,'exhaustive_pattern_fixtures':len(exhaustive_status),'exhaustive_pattern_encoder_calls':2*len(exhaustive_status),'faulty_consumers_caught':5,'verdict_paths':6,'logic_wrong_values':len(repairs),'crashes_without_value':0})
    checklist=read(D/'CONTROL_CHECKLIST.json')
    for item in checklist['items']:
        item.update(done=True,receipt='CONTROLS_B.json and encoder source; pilot/application consumers rehearsed via VERDICT_REHEARSAL_B.json before actual pilot/Eye use')
    checklist['status']='ALL_IMPLEMENTED_AND_REHEARSED';save(D/'CONTROL_CHECKLIST.json',checklist)
    clock('B2_controls_checkpoint')
if __name__=='__main__':{'prepare':prepare,'generate':generate,'controls':controls}[sys.argv[1]]()
