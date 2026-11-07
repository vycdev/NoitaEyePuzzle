"""Frozen exact additive-puzzle ladder and conditional owner recovery gate."""
from cm1164_common import *
def compact(o):return {k:v for k,v in o.items() if k not in ('key','plaintext','trace')}
def freeze():
    clock('stage2_freeze_before');assert read(R/'STAGE1_VERDICT1164.json')['branch']=='A'
    assert read(R/'CONTROLS1164.json')['status']=='PASS';assert read(R/'COUNTGATE1164.json')['rows'][0]['passes'];assert read(R/'READABILITY1164.json')['status']=='PASS'
    write(R/'DECODER_FREEZE1164.json',dict(status='FROZEN_BEFORE_PLANTS',designs=['ADDITIVE_Z83'],branch='A',equations='B[a]=3a,a0..26;commonreset sigma inS83;s0=0perbody;emit sigma[(B[a]+s)%83];advance s+=d[a]. Each d[a] drawn uniformly among56translations making B[a]outside translatedB. Initialstate0fixed; no extra reset/gauge.',rungs=['K','C24','C12','R'],K='Only common83glyphnaming supplied;27translations unknown',C24='Firstmin(24,OPEN[b])namedplaintextcharacters;151totalcells',C12='Firstmin(12,OPEN[b])namedplaintextcharacters;91totalcells',R='Ciphertextonly;allkeyfields unknown',solver='ExactCP-SAT,oneworker,seed1164000011;firstphysicalwitness;no language or copy constraints;carry equations eliminate accumulated state. PrefixSATladder49/128/256/512/1027then exact bisection onUNSATwithinsharedcap;allcapsUNKNOWN.',caps=dict(controls=120,control_rerun=600,ladder=600,R_plant0=900,matched_parent_null=300,eye=600,comparison=300,memory_bytes=6*1024**3),source='Unchanged1065joinedverbatimprose on18copyspans/36forks;no source/keyoutcome redraw. Separate freshseedkeys. No49maskorflatnessconditioning onplants; disclosed syntheticprior.',plant_seeds=[1164100000,1164100001],null_seeds=[1164150000,1164150001],gate_seeds=list(range(1164400000,1164400004)),gate_null_seeds=list(range(1164450000,1164450004)),source_book_index=dict(ladder=[0,1],gate=[2,3,4,5]),null_law='1084strictblockshuffle adaptedonlyto retainparentactual49mask;alloriginaldetectedslices/borderslocked,bodyhistograms,openingforks,no doubles,>=30changes,not commonrename;10000attemptcap;no solver or truth conditioning.',first_plant_WALL='Each rung independently: after sealed plant0 and null0 outputs, any cap or accuracyfailure stops plant1for that rung;other rungs continue.',FULL_POWERED='2/2plants at>=1007/1027 with legal exact reencryption certifying every residual as ciphertext-equivalent;0readable matched nulls. Kisanamingoracle and cannotauthorizeunknownkeygate.',owner_rule='Fresh4+4,all8outputssealedbeforeaccuracyreveal;atleast3/4>=1007/1027,eachresidualcertifiedbyexactreencryptionunderlegalkey,everymessageexact;no readable nulls. Cappedplantfailsthegate;uniqueplaintextneeds exact recovery. Crib rung gate explicitlyweaker and not ciphertext-onlyEyeauthorization.',gate_selection='RifFULL_POWEREDelseC12elseC24;noKgate;4plants4nulls. Same frozen solver budgets as rung (Rgate600).',readability=pin(R/'READABILITY1164.json'),count=pin(R/'COUNTGATE1164.json'),controls=pin(R/'CONTROLS1164.json'),code=[pin(p) for p in (ROOT/'scripts').glob('cm1164_*.py')]))
    checkpoint('stage2 freeze additive Z83 decoder controls counts ladder and conditional gate')
    write(G/'decoder_push.json',dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()))
def spec_for(row,rung,null=False):
    truth=read(ROOT/row['answer']['path']);ip=ROOT/row['null' if null else 'input']['path'];obj=read(ip)
    if null and obj['status']!='PASS':return None
    spec=dict(ciphertext=obj['ciphertext'])
    if rung=='K':spec['supplied_naming']=truth['key']['reset']
    if rung.startswith('C'):
        n=int(rung[1:]);spec['crib']=[body[:min(n,OPEN[b])] for b,body in enumerate(truth['plaintext'])]
    return spec
def call(spec,cap,tag):
    if spec is None:return dict(status='CAPPED',complete=False,reason='Frozenparentnullconstructioncap'),None
    spec=spec|dict(seconds=cap-5);ip=G/f'inputs/{tag}_solver.json';op=G/f'outputs/{tag}.json';write(ip,spec)
    out=child('scripts/cm1164_z83.py',[ip,op],cap,tag)
    o=read(op) if out['reason']=='EXIT' and op.exists() else dict(status='CAPPED',complete=False,reason=out['reason'],first_death=None)
    seal=dict(input=pin(ip),output=pin(op) if op.exists() else None,monitor=out)
    write(G/f'outputs/{tag}_seal.json',seal)
    return o,seal
def grade(row,o):
    if o['status']!='SAT':return dict(case=row['case'],status=o['status'],correct=None,total=1027,success=False,solver=compact(o))
    from cm1164_z83 import verify
    from cm1164_readability import score
    truth=read(ROOT/row['answer']['path']);ct=read(ROOT/row['input']['path'])['ciphertext'];verify(o['key'],o['plaintext'],ct);verify(truth['key'],truth['plaintext'],ct)
    correct=sum(a==b for a,b in zip(sum(truth['plaintext'],[]),sum(o['plaintext'],[])))
    return dict(case=row['case'],status='SAT',correct=correct,total=1027,success=correct>=1007,exact_reencryption=True,residual_equivalence_certified=True,equivalence_proof='Both plantedtext/plantedkey and recoveredtext/recoveredlegalkey reencrypt every observed character; each differing namedtext belongs to this exact ciphertext-equivalence class.',A27_v3=score(o['plaintext']),solver=compact(o))
def grade_null(o):
    from cm1164_readability import score
    z=dict(status=o['status'],readable=False,tested=o.get('reason')!='Frozenparentnullconstructioncap',solver=compact(o))
    if o['status']=='SAT':z['A27_v3']=score(o['plaintext']);z['readable']=z['A27_v3']['accepted_v3']
    return z
def ladder():
    clock('stage2_ladder_before');out=child('scripts/cm1164_inputs.py',['plants','ladder'],120,'ladder_generate');assert out['reason']=='EXIT'
    cases=read(R/'LADDER_INPUT_SEAL1164.json')['rows'];rows=[]
    for rung in ('K','C24','C12','R'):
        clock('ladder_rung_before',rung=rung);plants=[];nulls=[];seals=[]
        for case,row in enumerate(cases):
            cap=900 if rung=='R' and case==0 else 600
            o,s=call(spec_for(row,rung),cap,f'ladder_{rung}_plant{case}');no,ns=call(spec_for(row,rung,True),300,f'ladder_{rung}_null{case}');seals.extend([s,ns])
            write(R/f'LADDER_{rung}_OUTPUT_SEAL1164.json',dict(seals=seals.copy(),sealed_before_this_accuracy_grade=True))
            g=grade(row,o);ng=grade_null(no);plants.append(g);nulls.append(ng)
            write(G/f'outputs/ladder_{rung}_grade_progress.json',dict(plants=plants,nulls=nulls))
            if case==0 and (not g['success'] or ng['readable'] or not ng['tested']):break
        powered=len(plants)==2 and all(p['success'] for p in plants) and len(nulls)==2 and all(n['tested'] and not n['readable'] for n in nulls)
        rows.append(dict(rung=rung,status='FULL_POWERED' if powered else 'WALL',plants=plants,nulls=nulls,unrun_plants=2-len(plants),naming_supplied=rung=='K',known_letters=151 if rung=='C24' else 91 if rung=='C12' else 0))
        write(R/'LADDER1164.json',dict(design='ADDITIVE_Z83',rows=rows,Lstar=min((r['known_letters'] for r in rows if r['status']=='FULL_POWERED' and r['rung']!='K'),default=None),K_oracle_separate=True))
        clock('ladder_rung_complete',rung=rung,status=rows[-1]['status'],correct=[p['correct'] for p in plants])
    selected=next((r['rung'] for rung in ('R','C12','C24') for r in rows if r['rung']==rung and r['status']=='FULL_POWERED'),None)
    if selected:gate(selected)
    else:
        write(R/'OWNER_GATE1164.json',dict(status='NOT_POWERED',plants_generated=0,nulls_generated=0,correct_counts=[],reason='No unknown-key rung FULL_POWERED;Kisnamingoracleonly.'))
        write(R/'REQUEST_DRAFT_1164_READY.json',dict(status='NOT_READY',submitted=False,reason='No measured full-size unknown-key recovery at a controlled rung supports a completion forecast within10xcap; capped exact search remainsUNKNOWN.',ladder=pin(R/'LADDER1164.json')))
    with (ROOT/'notes/COMMUTE_20261107.md').open('a') as f:f.write('\nStage 2: six reduced complete key-set oracles, two independently proved faults, one mechanism-off mutant and two full supplied-key controls pass. Exact additive Z83 counts clear both iid and opening-conditioned COUNTGATE1141 bounds. Ladder and conditional gate outcomes: '+str([(r['rung'],r['status'],[p['correct'] for p in r['plants']]) for r in rows])+'.\n')
    clock('stage2_complete');checkpoint('stage2 additive Z83 ladder sealed outputs and owner-gate disposition')
def gate(rung):
    clock('gate_before',rung=rung);write(R/'GATE_FREEZE1164.json',dict(rung=rung,decoder_freeze=pin(R/'DECODER_FREEZE1164.json'),status='FROZEN_BEFORE_GENERATION',plant_cap=600,null_cap=300,gate_kind='CIPHERTEXT_ONLY' if rung=='R' else 'WEAKER_CRIB_GATE',owner_success='>=3/4at>=1007/1027withlegalresidualequivalence,allmessagesreencrypt,nullsunreadable'))
    checkpoint('freeze conditional '+rung+' owner gate before fresh cases')
    out=child('scripts/cm1164_inputs.py',['plants','gate'],120,'gate_generate');assert out['reason']=='EXIT';cases=read(R/'GATE_INPUT_SEAL1164.json')['rows'];outs=[];nullouts=[];seals=[]
    for case,row in enumerate(cases):
        o,s=call(spec_for(row,rung),600,f'gate_{rung}_plant{case}');no,ns=call(spec_for(row,rung,True),300,f'gate_{rung}_null{case}');outs.append(o);nullouts.append(no);seals.extend([s,ns])
    write(R/'GATE_OUTPUT_SEAL1164.json',dict(seals=seals,sealed_before_all_accuracy_grading=True))
    checkpoint('seal all eight conditional owner gate outputs before grading')
    plants=[grade(c,o) for c,o in zip(cases,outs)];nulls=[grade_null(o) for o in nullouts];success=sum(p['success'] for p in plants);passed=success>=3 and all(n['tested'] and not n['readable'] for n in nulls)
    write(R/'OWNER_GATE1164.json',dict(status='GATE_PASS' if passed else 'GATE_FAIL',rung=rung,kind='CIPHERTEXT_ONLY' if rung=='R' else 'WEAKER_CRIB_GATE',correct_counts=[p['correct'] for p in plants],successes=success,plants=plants,nulls=nulls,authorizes_ciphertext_only_eye=passed and rung=='R'))
if __name__=='__main__':dict(freeze=freeze,run=ladder)[sys.argv[1]]()
