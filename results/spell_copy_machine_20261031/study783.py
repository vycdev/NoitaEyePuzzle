print('783_STUDY_ENTRY',flush=True)
import faulthandler; faulthandler.enable()
from base783 import *
import math, itertools, collections

def stage0():
    clock('stage0_before')
    save('START.json',dict(start_utc=START.isoformat(),deadline_utc=(START+datetime.timedelta(hours=4)).isoformat(),delivery_reserved_seconds=1500,namespace=783000000,awake_accounting='UTC elapsed charged conservatively on owner-described never-sleeping Mac',max_numerical_workers=1))
    search=[]; found=[]
    for lane in range(1,16):
        c=ROOT.parent/('NoitaEyePuzzle' if lane==1 else 'NoitaEyePuzzle-lane'+str(lane))
        for rel in ['results/historical_first_release_v1/generated','results/wand_deck_idea_20261023','data','scripts']:
            p=c/rel; n=0
            if p.is_dir():
                for parent,dirs,files in os.walk(p,followlinks=False):
                    dirs[:]=[d for d in dirs if d!='scratch']
                    for f in files:
                        if f in ['gun_actions.lua','gun.lua','data.wak']:
                            q=pathlib.Path(parent)/f; found.append(dict(path=str(q),bytes=q.stat().st_size,sha256=sha(q))); n+=1
            search.append(dict(root=str(p),exists=p.is_dir(),matches=n))
    assert not found, 'source found: inspect its pins and source before proceeding'
    save('SOURCE_SEARCH.json',dict(status='SOURCE_ABSENT',downloaded=False,search=search,found=found,October_archive_sha256='4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f',gun_actions_sha256='0d6a49a54a0a74bb747fc9ed22d861a15319facc04abdfb21dd196364aa20f4c',gun_sha256='706b18e8fdf3c6ad2441560690168143babaee058a6ea9d54bfddd141dfc2fbf',mechanics='Task wording assumed; native edge/reload/random/trigger details not authenticated'))
    earlier=[]
    for folder in ['tier1_may_spell_subsets_20261010','tier1_spell_subsets_20261010']:
        p=ROOT/'results'/folder; r=read(p/'RESULT.json'); inp=read(p/'INPUTS.json')
        matched=[]
        for lane in range(1,16):
            c=ROOT.parent/('NoitaEyePuzzle' if lane==1 else 'NoitaEyePuzzle-lane'+str(lane))
            q=c/'results'/folder/'generated/authored_metadata.json'
            if q.exists(): matched.append(str(q))
        # The retained RESULT contains aggregate type/level counts, not spell IDs.
        earlier.append(dict(folder=folder,authored_records=r.get('authored_records'),literal_types=r.get('literal_types'),input_sha256=sha(p/'INPUTS.json'),result_sha256=sha(p/'RESULT.json'),metadata_candidates=matched,listed_actions_settled=[],conclusion='No individual listed action is authenticated by the committed aggregate receipts. Missing ID-level metadata cannot narrow this menu. May precedes October; October is an availability upper bound.'))
    save('EARLIER_LISTS.json',earlier)
    dirs={'map_corner_redteam_20261031':['run759.py','core759.cpp','source759.py','stages759.py','decision759.py','validate759.py','keys759.cjs'], 'clean_class_corner_20261031':['base766.py','reduce766.py','cohort766.py'], 'floor_multiplicity_20261031':['common770.py','reduce770.py'], 'fair_back_text_20261031':['base775.py','reduce775.py','pre775.py','stages775.py'], 'site_lead_text_20261031':['base779.py','pre779.py','reduce779.py','cohort779.py'], 'flat_arm_redteam_20261030':['core751.cpp','run751.py','reduce751.py','law751.py'], 'key_selected_return_20261031':['boot754.py'], 'solver_portfolio_eye_20261031':['watch765.cpp']}
    pins={}
    for folder,names in dirs.items():
        for n in names:
            p=ROOT/'results'/folder/n; assert p.exists(),str(p); pins[str(p.relative_to(ROOT))]=sha(p)
    for n in ['WAND_DECK_IDEA_20261023','GAME_MECHANISMS_LOCAL','MAP_CORNER_REDTEAM_20261031','CLEAN_CLASS_CORNER_20261031','FLOOR_MULTIPLICITY_20261031','SITE_LEAD_TEXT_20261031','FLAT_ARM_REDTEAM_20261030','SPARSE_READER_DOSE_20261030']:
        p=ROOT/'notes'/(n+'.md');pins[str(p.relative_to(ROOT))]=sha(p)
    for n in ['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json','results/coded_reader_cover_20261030/EYE_GAPS.json']:
        pins[n]=sha(ROOT/n)
    save('INPUT_PINS.json',pins)
    path=ROOT/'results/map_corner_redteam_20261031/generated/main/packets.jsonl'
    if not path.exists():path=ROOT.parent/'NoitaEyePuzzle/results/map_corner_confirm_20261031/generated/main/packets.jsonl'
    chosen={}; selected=[]; counts=collections.Counter()
    for q in rows(path):
        if q['control'] or q['machine'] not in ['K0','R_6_3']:continue
        lang=q['language']; t=q['trial']
        if t not in chosen and counts[lang]<4:chosen[t]=dict(trial=t,index=q['index'],A=len(q['key']['read']));counts[lang]+=1
        if t in chosen and q['w']==2 and q['machine'] not in [x['machine'] for x in selected if x['trial']==t]:
            selected.append({k:q[k] for k in ['trial','id','machine','index','packet_hash','key_hash','source_hash','stage','w','language']})
        if len(chosen)==8 and len(selected)==16:break
    assert len(chosen)==8 and len(selected)==16 and counts=={'en':4,'fi':4}
    save('replay_jobs.json',list(chosen.values()),G)
    save('REFERENCE_REPLAY_SELECTION.json',dict(path=str(path),trials=8,language_trials=dict(counts),selection='First four distinct trials per language; w2 K0 and R_6_3 packets, frozen stream order',objects=selected,scope='Regenerate key from constructor seeds and entire emitted/decrypted packet from saved synthetic plaintext; source RNG object not regenerated. No study-arm cipher.'))
    checkpoint('stage0',source='SOURCE_ABSENT',pins=len(pins),replay_selected=16)

def replay():
    clock('reference_replay_before')
    z=read(D/'REFERENCE_REPLAY_SELECTION.json'); keys={x['trial']:x for x in rows(G/'replayed_keys.jsonl')}; wanted={(x['trial'],x['id']):x for x in z['objects']};done=[]
    for q in rows(z['path']):
        if (q['trial'],q['id']) not in wanted:continue
        k=keys[q['trial']]['keys'][q['machine']]; assert digest(k)==q['key_hash']
        ct=[];decoded=[]
        for pt,old in zip(q['pt'],q['S']):
            deck=k['deck'][:];queue=[-1]*k['d'];out=[]
            for a in pt:
                shift=sum(x+1 for x in queue if x>=0);sites=k['read'] if k['kind']=='K0' else [2*((b+shift)%41)for b in range(len(k['read']))]
                out.append(deck[sites[a]]);u=queue[0] if queue else a;U=k['S'] if u<0 else k['actions'][u];deck=[deck[p]for p in U]
                if queue:queue=queue[1:]+[a]
            assert out==old;ct.append(out)
            # Independent inverse-label-location decoder: never receives plaintext a.
            loc=[k['deck'].index(c)for c in range(83)];queue=[-1]*k['d'];inv=[]
            for U in k['actions']+[k['S']]:inv.append([U.index(p)for p in range(83)])
            dec=[]
            for c in old:
                shift=sum(x+1 for x in queue if x>=0);sites=k['read'] if k['kind']=='K0' else [2*((b+shift)%41)for b in range(len(k['read']))]
                a=sites.index(loc[c]);dec.append(a);u=queue[0]if queue else a;loc=[inv[len(k['read'])if u<0 else u][p]for p in loc]
                if queue:queue=queue[1:]+[a]
            assert dec==pt;decoded.append(dec)
        assert digest(ct)==digest(q['S']) and digest(decoded)==digest(q['pt'])
        rebuilt=digest([q['trial'],q['id'],q['stage'],digest(k),q['source_hash'],ct]);assert rebuilt==q['packet_hash']
        done.append(dict(trial=q['trial'],id=q['id'],machine=q['machine'],language=q['language'],key_hash=digest(k),packet_hash=rebuilt,plaintext_hash=digest(decoded),characters=sum(map(len,decoded))))
        if len(done)==16:break
    assert len(done)==16
    save('REFERENCE_REPLAY.json',dict(passed=True,trials=8,objects=done,characters=sum(x['characters']for x in done),source_rng_regenerated=False,scope=z['scope']))
    checkpoint('reference_replay',passed=True,objects=16)

def stage1():
    clock('stage1_before')
    from contracts783 import State, action, word, relabel, finish, MENU
    menu=MENU+['DRAW']; checks=0; zero=0; widths=collections.Counter()
    for N in range(2,7):
        for deck in itertools.permutations(range(N)):
            pi={x:(x+1)%N for x in range(N)}
            for cut in range(N+1):
                s=State(deck[cut:],(),deck[:cut],order=deck)
                for name in menu:
                    before=digest(s.__dict__);z,out=action(s,name)
                    assert digest(s.__dict__)==before
                    assert sorted(z.deck+z.hand+z.discard)==list(range(N))
                    assert set(out)<=set(range(N))
                    zz,oo=action(relabel(s,pi),name)
                    assert zz==relabel(z,pi) and oo==tuple(pi[c]for c in out),(N,cut,name)
                    if not out:
                        # This is the hypothesis of the word-normal-form theorem.
                        assert z==s,(name,s,z);zero+=1
                    widths[len(out)]+=1;checks+=1
    s=State(tuple(range(83)),order=tuple(range(83)))
    a=finish(action(s,'ALPHA')[0]);b=finish(action(s,'DRAW')[0]);left=[];right=[]
    for name in ['ALPHA','DRAW']:
        a,x=action(a,name);b,y=action(b,name);a=finish(a);b=finish(b);left+=x;right+=y
    assert left==[0,0] and right==[0,1]
    # A legal ordered 83-card draw schedule never doubles, but ignores plaintext.
    z=s;trace=[]
    for _ in range(249):z,out=action(z,'DRAW');trace+=out;z=finish(z)
    assert trace==list(range(83))*3 and all(x!=y for x,y in zip(trace,trace[1:]))
    rows_=[]
    for name in menu:
        st=State(tuple(range(3,83)),(0,1),(2,),order=tuple(range(83)))
        z,out=action(st,name)
        rows_.append(dict(action=name,source='SOURCE_ABSENT',trace_length=len(out),trace_prefix=list(out[:12]),state_changed=z!=st,edge= 'Empty target emits nothing; no copy-induced reload. DRAW/trigger assumed refill excludes hand; ordered finish/refill is separately explicit.',native_status='Assumed identity contract only; random selection/movement and trigger payload shape are not source checked.'))
    save('ACTION_CONTRACTS.json',dict(status='SOURCE_ABSENT',state_fields=list(s.__dict__),actions=rows_,inert_identity_projection='Every target leaf execution emits its card identity. All executions retained, including repeated leaves. No W5 sampler or imported reader bank.',unknown_native_details=['Random-call RNG seeding/advancement and target removal','Trigger carrier/payload scheduling and recursion','Greek recursion flags and exact nested DIVIDE trace','Mana/use skips, native timing, shuffle/reload scheduler'],generous_random_types=8))
    bits=lambda n:math.lgamma(n+1)/math.log(2)
    arith={str(A):dict(alphabet=A,primitive_command_upper_bound=len(menu),strictly_too_few=len(menu)<A,largest_collision_bucket_lower_bound=math.ceil(A/len(menu)),extra_observed_bits_lower_bound=math.log2(math.ceil(A/len(menu))),injected_reader_bank_key_bits=bits(83)-bits(83-A),secret_letter_naming_bits=bits(A))for A in [27,30]}
    save('PROOFS.json',dict(status='SOURCE_ABSENT',primitive_menu=menu,primitive_capacity=len(menu),arithmetic=arith,deck_key_bits=bits(83),copy_identity_conservation=True,word_normal_form=dict(statement='At a fixed state and fixed recursion arguments, every zero-output operation in these contracts is a state stutter. Delete them. A word with total output length exactly one contains exactly one positive-output operation; the output is one of at most 24 primitive command outputs. Therefore no total online 27/30-letter decoder exists for any fixed words in this contract model.',scope='Identity-level contracts. Does not cover silent RNG advancement, mana/use skips, effect-only interpretations or a new state register. Those mechanics require their own declared source-checked model; they are not assumed away in a native exclusion.'),randomness=dict(shared='Condition on the shared random tape and state; one primitive has one outcome. Same command cannot distinguish two letters.',private='Two letters choosing the same primitive have identical distributions. Positive support overlap prevents zero-error decoding.',caveat='Silent calls that advance RNG invalidate the word-stutter lemma. Their native availability is not established here.'),following_state='A next state depending on the unknown letter cannot be supplied to the decoder for free. One-character colliding inputs already refute ciphertext-only recovery. Transmitting final state is a side channel.',same_input_relabelling=dict(conditional='For states of the same deck/hand/discard shape related by a single identity relabelling, every contract is equivariant under a common action word and common random tape.',not_universal=dict(prefix_actions=['ALPHA','DRAW'],common_suffix=['ALPHA','DRAW'],left=left,right=right,reason='A repeated label on the left becomes two distinct labels on the right; no output permutation can do that. Any number of ALPHA copies can be prepended, so no uniform finite settling for mixed copy/draw.')),settling=dict(nonmutating_copy='s=0 for the physical card state; this does not make the colliding letter code invertible',mixed_copy_draw='No uniform finite s',K0=0,R_6_3=3),zero_doubles=dict(copy='Any nonempty unary nonmutating copy repeated twice gives adjacent doubles.',divide='An inert target replayed n>=2 times gives an adjacent double in the first call.',draw='Unique 83-card ordered round-robin draw has none, but its output is independent of plaintext.',random='No universal guarantee: a legal with-replacement tape can select the same target twice.'),identity_count='Only the keyed population of 83 distinct identity cards supplies 83 labels; copying itself creates none. Copy depth, trace length and detector component size are different quantities.',S2='Undefined for an invalid encoder; no cipher draws or class-count claims.',tests=dict(exhaustive_contract_cases=checks,zero_output_stutters=zero,width_histogram=dict(widths),round_robin_characters=len(trace))))
    checkpoint('stage1',passed=True,contract_cases=checks,primitive_upper_bound=len(menu),source='SOURCE_ABSENT')

def stage2():
    clock('stage2_before')
    from contracts783 import State, action, word, declaration
    import random
    decl=[declaration(n,A)for n in ['GREEK3','DIVIDE4','COPYWORD']for A in [27,30]]
    save('MACHINE_FREEZE.json',dict(before_any_candidate_evaluation=True,contracts_sha256=sha(D/'contracts783.py'),declarations=decl,selection='All three fail structural prerequisites; there is no pilot/main allocation.',source='SOURCE_ABSENT'))
    census=[];failures={}; rng=random.Random(783000000)
    for i in range(128):
        A=27 if i%2==0 else 30;deck=list(range(83));rng.shuffle(deck);s=State(tuple(deck),order=tuple(deck))
        for name in ['GREEK3','DIVIDE4','COPYWORD']:
            d=next(x for x in decl if x['id']==name and x['A']==A)
            outcomes=[word(s,w)for w in d['words']]
            widths=[len(x)for z,x in outcomes]; unit=all(x==1 for x in widths)
            inverse=collections.defaultdict(list)
            for a,(z,out)in enumerate(outcomes):inverse[out].append(a)
            collisions=[v for v in inverse.values()if len(v)>1]
            doubles=any(any(x==y for x,y in zip(out,out[1:]))for z,out in outcomes)
            passed=unit and not collisions and not doubles
            assert not passed
            record=dict(index=i,language='en'if A==27 else'fi',id=name,key_hash=digest(deck),unit_emission=unit,width_min=min(widths),width_max=max(widths),distinct_traces=len(inverse),collision_buckets=collisions,within_word_adjacent_double=doubles,zero_doubles_for_every_plaintext=False,key_rejected=False,status='NOT_BUILT')
            census.append(record)
            tag=name+'_'+str(A)
            if tag not in failures:
                a,b=(0,3)if name=='GREEK3'else(0,4)if name=='DIVIDE4'else(1,2)
                failures[tag]=dict(record=record,deck=deck,witness_letters=[a,b],words=[d['words'][a],d['words'][b]],traces=[list(outcomes[a][1]),list(outcomes[b][1])],post_states=[outcomes[a][0].__dict__,outcomes[b][0].__dict__])
    save('candidate_census.json',census,G)
    save('STRUCTURAL_CENSUS.json',dict(full_size_keys=128,languages={'en':64,'fi':64},machines=3,case_count=len(census),no_keys_rejected=True,seed=783000000,bulk_sha256=sha(G/'candidate_census.json'),built=0,failures=failures,orbit_census='NOT_APPLICABLE: no unit-width invertible action family exists among these declarations. Card-labelling permutation cycles are not a cipher-state orbit and are not substituted.',full_1027_character_roundtrip='NOT_RUN: each key already fails the one-letter prerequisite. No fake failure rate or synthetic prose/map result.',depth5_control=dict(DIVIDE_2=5,DIVIDE_3=5,DIVIDE_4=5,DIVIDE_10=5,meaning='One-based site5 for every variant; trace length1, same output. No class-size inference.')))
    save('NOT_RUN_CELLS.json',dict(machines=['GREEK3','DIVIDE4','COPYWORD'],texts=['prose','map'],status='NOT_RUN_NO_ENCODER',S2=None,raw_bins=None,E8=None,Omega=None,J=None,M=None,largest=None,MF=None,C5=None,CMm=None,CMm5=None,CM5F=None,LATE5=None,intervals=None,paired_counts=None,paired_p=None,reason='Frozen Stage2 exit: no built encoder; no study cohort, no denominators. Stage3/4 power/null/instrument and cell labels are not reached.'))
    checkpoint('stage2',built=0,structural_cases=len(census),status='NO_ENCODER',source='SOURCE_ABSENT')

def seal_ledger(x,folder=D):
    save('CONTROL_LEDGER.json',x,folder)
    (folder/'CONTROL_LEDGER.sha256').write_text(sha(folder/'CONTROL_LEDGER.json')+'\n')

def ledger(folder=D):
    assert sha(folder/'CONTROL_LEDGER.json')==(folder/'CONTROL_LEDGER.sha256').read_text().strip()
    return read(folder/'CONTROL_LEDGER.json')

def adapter(rr):
    # This production adapter accepts structural decisions, not fabricated rates.
    assert len(rr)==6
    assert [(r['id'],r['A'])for r in rr]==[(n,A)for n in ['GREEK3','DIVIDE4','COPYWORD']for A in [27,30]]
    for r in rr:
        assert r['status'] in ['NOT_BUILT','BUILT']
        assert r['status']!='NOT_BUILT' or r['failure']
        assert r['family']=='Letter-dependent' and r['added_key_bits']==0
    return dict(built=sum(r['status']=='BUILT'for r in rr),machines=3,rows=6,order_hash=digest([(r['id'],r['A'])for r in rr]))

def finalizer(rr,folder=D):
    s=ledger(folder)
    if not s['controls_done'] or s['failed_control'] or s['logic_repairs']>2 or s['no_value_repairs']>4 or s['formatting_repairs']>3:return 'FAILED_CONTROL'
    if not s['stage2_complete']:return 'INCOMPLETE'
    v=adapter(rr)
    return 'NO_ENCODER' if v['built']==0 else 'CONTINUE_STAGE3'

def render(rr,label):
    return '\n'.join(['Whole step: '+label+'; SOURCE_ABSENT']+[r['id']+' A='+str(r['A'])+': '+r['status']+'; '+r['failure']for r in rr]+['All prose/map cell metrics, confidence intervals, paired counts and p values: NOT_RUN_NO_ENCODER.'])+'\n'

def preflight():
    clock('control_preflight_before')
    from contracts783 import declaration,State,word
    rr=[declaration(n,A)for n in ['GREEK3','DIVIDE4','COPYWORD']for A in [27,30]]
    primitive_checks=[]
    s=State(tuple(range(83)),order=tuple(range(83)))
    for r in rr:
        out=[word(s,w)[1]for w in r['words']]
        if r['id']=='GREEK3':assert out[0]==out[3]and all(len(x)==1 for x in out)
        elif r['id']=='DIVIDE4':assert list(map(len,out[:4]))==[2,3,4,10]and all(x[0]==x[1]for x in out)
        else:assert list(map(len,out))==list(range(1,r['A']+1))
        primitive_checks.append(dict(id=r['id'],A=r['A'],passed=True,trace_hash=digest(out)))
    save('STRUCTURAL_CONTROLS.json',dict(passed=True,tests=primitive_checks,before_candidate_census=True))
    folder=G/'preflight';folder.mkdir(exist_ok=True)
    base=dict(controls_done=True,failed_control=False,stage2_complete=True,logic_repairs=0,no_value_repairs=0,formatting_repairs=0,source='SOURCE_ABSENT',repairs=[],dropped_trials=[],study_arm_cipher_started=False)
    fixtures=[]
    for expected,patch in [('NO_ENCODER',{}),('FAILED_CONTROL',{'failed_control':True}),('INCOMPLETE',{'stage2_complete':False})]:
        x=dict(base,**patch);seal_ledger(x,folder);save('rows.json',rr,folder);restored=read(folder/'rows.json')
        actual=finalizer(restored,folder);assert actual==expected
        fixtures.append(dict(expected=expected,actual=actual,row_count=len(restored),row_hash=digest(restored),render_hash=digest(render(restored,actual)),ledger_hash=sha(folder/'CONTROL_LEDGER.json')))
    # Reachability of CONTINUE is tested on the same adapter; it authorizes no draw.
    import copy
    built=copy.deepcopy(rr);built[0]['status']='BUILT';seal_ledger(base,folder)
    assert finalizer(built,folder)=='CONTINUE_STAGE3'
    fixtures.append(dict(expected='CONTINUE_STAGE3',actual='CONTINUE_STAGE3',fixture_only=True,row_hash=digest(built)))
    faults=[]
    for name,mutate in [('row dropped',lambda r:r.pop()),('row order swapped',lambda r:r.reverse()),('family assigned after study',lambda r:r[0].update(family='Context')),('missing failure proof',lambda r:r[0].update(failure=''))]:
        bad=copy.deepcopy(rr);mutate(bad)
        try:adapter(bad)
        except AssertionError:faults.append(dict(name=name,rejected=True))
        else:raise AssertionError(name)
    save('FINALIZER_REHEARSAL.json',dict(passed=True,scope='Actual structural row adapter -> sealed-ledger first-match finalizer -> renderer, before any candidate evaluation. Statistical label ladder is not reached on NO_ENCODER; no fixture is represented as a cohort.',fixtures=fixtures,faulty_consumers=faults,frozen_row_order='GREEK3 EN/FI; DIVIDE4 EN/FI; COPYWORD EN/FI'))
    save('REPAIRS.json',dict(precohort_no_value=[],no_value=[],logic=[],formatting=[],bookkeeping=[],dropped_trials=[]))
    save('STARTUP_STALLS.json',dict(count=0,events=[],source='watch783 STARTUP_STALLS.jsonl; absent file means no stall event, not a cipher result'))
    items=[]
    for n in ['source/menu proof','identity conservation','letter decoder/collision proof','unit-emission word width','zero-double proof','settling / family assignment','key-bit accounting','structural join / row order','sealed ledger / repair budget','structural finalizer / renderer','reference seed-key / physical / inverse-location replay']:
        items.append(dict(name=n,role='VERDICT'if not n.startswith('reference')else'DESCRIPTIVE',status='DONE',receipt='REFERENCE_REPLAY.json'if n.startswith('reference')else'PROOFS.json'if n in ['source/menu proof','identity conservation','letter decoder/collision proof','zero-double proof','key-bit accounting','settling / family assignment']else'STRUCTURAL_CONTROLS.json'if n=='unit-emission word width'else'FINALIZER_REHEARSAL.json'))
    for n in ['S2/E8/raw-bin counters','Omega gaps2-12 and2-64/two-sided placement','b/B15 placement','passage detector / algebra / old floors','merged_windows M / restart reducer','R/J/component histogram/largest/n5/RUN5','MF/C5/CM/CMm/CM5/CM5F/CMm5 reducers','LATE4/LATE5 raw-bin reducer','null replay and original/null common-band join','global no24 and no-value separate finalizer','instrument paired sign gate','pilot kill gates / power / all statistical label branches','CMm5/C5 paired exact joins / trial-language-book quotas','mask zero-weight descriptive fork','main tables / renderer / independent detector validation']:
        items.append(dict(name=n,role='DESCRIPTIVE'if n.startswith('mask')else'VERDICT',status='NOT_RUN_CONDITIONAL_ON_BUILT_ENCODER',receipt='Frozen Stage2 NO_ENCODER exit; not marked DONE. No first study-arm cipher can run unless all applicable controls become DONE.'))
    save('CONTROL_CHECKLIST.json',dict(items=items,study_cipher_guard='No cipher cohort launched. Stage2 is a structural prerequisite census; saved reference replay is not a study arm.',all_applicable_structural_controls_done=True,statistical_controls_inactive=True))
    seal_ledger(dict(base,stage2_complete=False))
    checkpoint('controls',passed=True,statistical_pipeline='NOT_RUN_IF_NO_ENCODER')

def validate():
    clock('validation_before',delivery=True)
    from contracts783 import State,action,relabel,MENU
    # Recheck every declared row count BEFORE rebuilding any verdict table.
    data=read(G/'candidate_census.json')
    assert len(data)==384
    quota=collections.Counter((r['id'],r['language'])for r in data)
    assert len(quota)==6 and set(quota.values())=={64}
    assert len(read(D/'MACHINE_FREEZE.json')['declarations'])==6
    for r in data:
        A=27 if r['language']=='en'else 30
        if r['id']=='GREEK3':assert(r['width_min'],r['width_max'],r['distinct_traces'],r['unit_emission'])==(1,1,2,True)
        elif r['id']=='DIVIDE4':assert(r['width_min'],r['width_max'],r['distinct_traces'],r['unit_emission'])==(2,10,4,False)
        else:assert(r['width_min'],r['width_max'],r['distinct_traces'],r['unit_emission'])==(1,A,A,False)
        assert r['status']=='NOT_BUILT' and not r['key_rejected']
    # Supplementary finite oracle now includes nonempty hands, all three piles,
    # recursion gates and all permitted depth values. No cipher/statistical draw.
    cases=0;zero=0
    for N in range(1,5):
        for p in itertools.permutations(range(N)):
            pi={x:N-1-x for x in range(N)}
            for h in range(N+1):
                for r in range(h,N+1):
                    for depth in range(1,6):
                        for recursive in [False,True]:
                            s=State(p[r:],p[:h],p[h:r],iter=depth,recursive=recursive,order=p)
                            for name in MENU+['DRAW']:
                                z,out=action(s,name);zz,oo=action(relabel(s,pi),name)
                                assert sorted(z.deck+z.hand+z.discard)==list(range(N))
                                assert zz==relabel(z,pi)and oo==tuple(pi[x]for x in out)
                                if not out:assert z==s;zero+=1
                                cases+=1
    full=State(tuple(range(83)),iter=5,order=tuple(range(83)))
    assert all(action(full,n)[1]==(4,)for n in ['DIVIDE_2','DIVIDE_3','DIVIDE_4','DIVIDE_10'])
    for n in ['TAU','MU','PHI','SIGMA','ZETA','RESET','IF_ENEMY','BURST_2']:
        try:action(full,n)
        except ValueError:pass
        else:raise AssertionError('absent action accepted '+n)
    p=read(D/'PROOFS.json')
    assert abs(sum(math.log2(i)for i in range(1,84))-p['deck_key_bits'])<1e-10
    for A in [27,30]:assert abs(sum(math.log2(i)for i in range(84-A,84))-p['arithmetic'][str(A)]['injected_reader_bank_key_bits'])<1e-10
    freeze=read(D/'MACHINE_FREEZE.json');assert freeze['contracts_sha256']==sha(D/'contracts783.py')
    # Rebuild deterministic VERDICT objects in new empty task-owned storage.
    empty=G/'empty_rebuild';assert not empty.exists();empty.mkdir();newg=empty/'generated';newg.mkdir()
    original_save,original_clock,original_checkpoint,original_g=save,clock,checkpoint,G
    def sink(n,x,folder=None):
        target=newg if folder==newg else empty
        original_save(n,x,target)
    globals().update(save=sink,clock=lambda *a,**k:None,checkpoint=lambda *a,**k:None,G=newg)
    try:stage1();stage2()
    finally:globals().update(save=original_save,clock=original_clock,checkpoint=original_checkpoint,G=original_g)
    rebuilt=[]
    for n in ['ACTION_CONTRACTS.json','PROOFS.json','MACHINE_FREEZE.json','STRUCTURAL_CENSUS.json','NOT_RUN_CELLS.json']:
        assert canon(read(D/n))==canon(read(empty/n)),n
        rebuilt.append(dict(name=n,sha256=sha(D/n),canonical_equal=True))
    assert sha(G/'candidate_census.json')==sha(newg/'candidate_census.json')
    assert all(sha(ROOT/n)==v for n,v in read(D/'INPUT_PINS.json').items())
    stalls=list(rows(D/'STARTUP_STALLS.jsonl'))if(D/'STARTUP_STALLS.jsonl').exists()else[]
    save('STARTUP_STALLS.json',dict(count=len(stalls),events=stalls))
    s=ledger();s.update(stage2_complete=True,controls_done=True,validation_passed=True,repairs=read(D/'REPAIRS.json'),startup_stalls=len(stalls),row_count=384)
    seal_ledger(s)
    rr=freeze['declarations'];label=finalizer(rr)
    assert label=='NO_ENCODER'
    save('FINAL_RESULT.json',dict(label=label,source='SOURCE_ABSENT',machine_labels={n:'NOT_BUILT'for n in ['GREEK3','DIVIDE4','COPYWORD']},score_change=0,unknown_key_fit=False,raw_eye_read=False,eye_run_authorized=False,readable_unknown_text=False,study_arm_cipher_draws=0,pilot_main_null_blocks=0,startup_stalls=len(stalls),ledger_sha256=sha(D/'CONTROL_LEDGER.json'),scope='Conditional identity-card copy/draw model. No claim that all native action programs are excluded.'))
    (D/'FINAL_TABLE.md').write_text(render(rr,label))
    save('VALIDATION.json',dict(passed=True,input_row_count_asserted_first=True,rows=384,quota={str(k):v for k,v in quota.items()},independent_candidate_arithmetic=True,supplementary_contract_cases=cases,supplementary_zero_stutters=zero,depth5_aliases_checked=True,absent_actions_rejected=True,all_original_reference_packets_reencrypted_and_decoded=16,reference_trials=8,reference_characters=16432,source_rng_regenerated=False,all_fresh_corners='NOT_RUN_NO_ENCODER',null_replay='NOT_RUN_NO_ENCODER',all_five_verdict_objects_rebuilt=rebuilt,bulk_rebuild_equal=True,all_input_pins_unchanged=True,repairs=read(D/'REPAIRS.json'),startup_stalls=len(stalls),dropped_trials=[],posthoc_choices='Action idea and inherited target cards follow owner Eye exposure. No key law, source selection or statistical rule was tuned against a new cipher sample.'))
    checkpoint('validation',passed=True,label=label,source='SOURCE_ABSENT',supplementary_cases=cases)

def delivery():
    clock('delivery_before',delivery=True)
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file()and not p.is_symlink()and not p.name.endswith(('.log','.cpu','.watch.json')):manifest.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
    save('GENERATED_MANIFEST.json',dict(files=manifest,other_lanes_bulk_copied=False,excluded='Volatile supervisor .log/.cpu/.watch.json files; the delivery child cannot hash its own still-open log. Scientific bulk and stable receipts are included.'))
    save('FINAL_CODE_PINS.json',{p.name:sha(p)for ext in ['*.py','*.cpp','*.cjs']for p in D.glob(ext)})
    clocks=list(rows(D/'CLOCK.jsonl'))
    stages={n:dict(before=min(x['charged_awake_seconds']for x in clocks if x['stage']==n+'_before'),after=max(x['charged_awake_seconds']for x in clocks if x['stage']==n+'_after'))for n in ['stage0','stage1','stage2','validation']}
    for n,v in stages.items():v['duration_seconds']=v['after']-v['before']
    replay_end=max(x['charged_awake_seconds']for x in clocks if x['stage']=='validation_source_replay_after')
    save('STAGE_BUDGET_AUDIT.json',dict(stages=stages,stage0_reference_supplement=dict(completed_awake_seconds=replay_end,under_15_minutes_from_start=replay_end<900,qualification='Full source RNG objects completed in supplementary validation, after structural Stage2; initial Stage0 regenerated keys and full ciphertext objects first. No study arm exists.'),stage3='NOT_RUN: frozen NO_ENCODER exit',stage4='NOT_RUN: frozen NO_ENCODER exit',cell_cut_short=False,delivery_reserve_seconds=1500,deadline=(START+datetime.timedelta(hours=4)).isoformat(),awake_seconds_at_delivery=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),measurement='UTC elapsed conservatively charged; no power/event log'))
    checkpoint('delivery',all_complete=True,label=read(D/'FINAL_RESULT.json')['label'])

def repair_validation_expectation():
    clock('validation_no_value_repair',delivery=True)
    names=['ACTION_CONTRACTS.json','PROOFS.json','MACHINE_FREEZE.json','STRUCTURAL_CENSUS.json','NOT_RUN_CELLS.json']
    pins={n:sha(D/n)for n in names};pins['generated/candidate_census.json']=sha(G/'candidate_census.json')
    r=read(D/'REPAIRS.json')
    r['no_value'].append(dict(number=1,issue='Independent validator expected three distinct initial GREEK3 traces, but ALPHA and DRAW both read the same initial deck head. The actual census already correctly stored two. Changed the validator expectation from three to two.',measured_values_changed=False,repair_kind='validation assertion, no cipher/study cohort exists',unchanged_pins=pins))
    save('REPAIRS.json',r);s=ledger();s['no_value_repairs']=1;seal_ledger(s)

def source_replay():
    clock('validation_source_replay_before',delivery=True)
    # Execute ONLY the pinned, side-effect-free source definitions. Reconstruct
    # the published fork topology from a saved SYNTHETIC packet, so INPUT.json
    # is never opened as an additional Eye receipt. No inherited main/import.
    import ast, numpy as np, ctypes as C
    selection=read(D/'REFERENCE_REPLAY_SELECTION.json'); packet=next(q for q in rows(selection['path'])if not q['control'])
    L=list(map(len,packet['pt']));OFF=list(itertools.accumulate([0]+L[:-1]));tree=[]
    for i,j in itertools.combinations(range(9),2):
        f=next((t for t,(a,b)in enumerate(zip(packet['pt'][i],packet['pt'][j]))if a!=b),min(L[i],L[j]));tree.append([i,j,f])
    ns=dict(ROOT=ROOT,G=ROOT/'results/map_corner_redteam_20261031/generated',LANE1=ROOT.parent/'NoitaEyePuzzle',read=read,canon=canon,digest=digest,np=np,C=C,collections=collections,hashlib=hashlib,L=L,OFF=OFF)
    runpath=ROOT/'results/map_corner_redteam_20261031/run759.py';srcpath=ROOT/'results/map_corner_redteam_20261031/source759.py'
    uf=next(n for n in ast.parse(runpath.read_text()).body if isinstance(n,ast.ClassDef)and n.name=='UF')
    exec(compile(ast.Module(body=[uf],type_ignores=[]),str(runpath),'exec'),ns)
    defs=[n for n in ast.parse(srcpath.read_text()).body if isinstance(n,ast.FunctionDef)and n.name!='topology']
    ns.update(BOOKS=None,MODELS={},PLANS={},NATIVE=None)
    eq=[]
    for group in read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')['passage_only']['classes']:
        points=[OFF[x['body']]+x['position']for x in group];eq.extend((points[0],x)for x in points[1:])
    ns.update(MAP=eq,TREE=tree,FORK={(i,j):f for i,j,f in tree},BASE=[tuple(x)for x in read(ROOT/'results/eye_return_ties_20261030/SITES.json')['all_sites']])
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(srcpath),'exec'),ns)
    wanted={x['trial']:x for x in read(G/'replay_jobs.json')};done=[]
    sourcepath=pathlib.Path(selection['path']).parent/'sources.jsonl'
    for s in rows(sourcepath):
        t=s['trial']
        if t not in wanted or s['w']!=2:continue
        z=ns['generate'](t,s['index'],2)
        assert canon(z)==canon(s),(t,digest(z),digest(s))
        done.append(dict(trial=t,index=s['index'],language=s['language'],source_object_hash=digest(z),source_hash=z['source_hash']))
        if len(done)==8:break
    assert len(done)==8 and collections.Counter(x['language']for x in done)=={'en':4,'fi':4}
    save('SOURCE_REPLAY.json',dict(passed=True,source_objects=done,trials=8,source_rng_regenerated=True,source_code_sha256=sha(srcpath),run_code_sha256=sha(runpath),native_source_sha256=sha(ns['G']/'core759.dylib'),public_books_sha256=sha(ns['LANE1']/'results/eye_map_source_20261030/generated/books.json'),fork_topology_origin='All 36 LCPs of one saved synthetic packet; no additional Eye input',other_lanes_bulk_copied=False,stage_qualification='Supplementary validation completes source RNG replay after Stage2 structural exit; original Stage0 replay regenerated keys and ciphertext first. No cohort or label depends on late replay.'))
    old=read(D/'REFERENCE_REPLAY.json');old.update(source_rng_regenerated=True,source_replay_receipt='SOURCE_REPLAY.json',scope='Eight balanced saved trials: all source RNG objects, both constructor-seeded keys, emitted packet hashes and independent physical decode reproduced. Source RNG completion is a supplementary validation.');save('REFERENCE_REPLAY.json',old)
    v=read(D/'VALIDATION.json');v.update(source_rng_regenerated=True,source_replay_sha256=sha(D/'SOURCE_REPLAY.json'));save('VALIDATION.json',v)
    checkpoint('validation_source_replay',passed=True,trials=8)

def delivery_verify():
    clock('delivery_verify_before',delivery=True)
    files=read(D/'GENERATED_MANIFEST.json')['files']
    for r in files:assert (D/r['path']).stat().st_size==r['bytes']and sha(D/r['path'])==r['sha256'],r['path']
    for n,h in read(D/'FINAL_CODE_PINS.json').items():assert sha(D/n)==h,n
    s=ledger();assert s['no_value_repairs']==1 and s['logic_repairs']==0
    r=read(D/'FINAL_RESULT.json');assert r['label']=='NO_ENCODER'and r['ledger_sha256']==sha(D/'CONTROL_LEDGER.json')
    assert read(D/'REFERENCE_REPLAY.json')['source_rng_regenerated']
    for n,h in read(D/'REPAIRS.json')['no_value'][0]['unchanged_pins'].items():assert sha(D/n)==h,n
    log=G/'budget_launch0.log';assert 'PASS: artifact budget' in log.read_text()
    save('DELIVERY_CHECKS.json',dict(passed=True,manifest_files=len(files),all_manifest_hashes_match=True,all_code_pins_match=True,all_measurement_hashes_unchanged_across_no_value_repair=True,control_ledger_authenticated=True,source_rng_replay_complete=True,artifact_budget_pass=True,artifact_budget_log_sha256=sha(log),stage_limit_cut_cell=False,elapsed_awake_seconds=clock('delivery_verify_after',delivery=True)['charged_awake_seconds']))
