"""Frozen TC4 crib ladder and conditional fresh owner gate; serial children."""
from tc1154_source import *
from tc1154_runner import child,engine_source

ENGINE='tc1154_native'
CODE=['tc1154_native.cpp','tc1154_build.py','tc1154_pull_sat.py','tc1154_common.py','tc1154_models.py','tc1154_solver.py','tc1154_source.py','tc1154_runner.py','tc1154_campaign.py','n1x995_source.py','n1x995_nulls.py','kc1152_models.py','lfn981_null_kernel.cpp','lfn981_null_detect.cpp']
RUNGS=[dict(id='R0',length='full',cap=300),dict(id='R1_L49',length=49,cap=90),dict(id='R1_L24',length=24,cap=90),dict(id='R1_L12',length=12,cap=90),dict(id='R2',length=0,cap=90)]

def freeze():
    clock('stage1_decoder_freeze_before')
    assert read(R/'RECOUNT1154.json')['status']=='PASS'
    controls=read(R/'CONTROLS1154.json');assert controls['status']=='PASS'
    assert pin(engine_source(ENGINE))==controls['pins'][0]
    assert pin(ROOT/'scripts/tc1154_models.py')==controls['pins'][1]
    assert read(R/'DEVELOPMENT_KNOWNKEY1154.json')['status']=='SAT'
    freeze=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),model='TC4_FIXED83CYCLE_READER3a_T0ID_FREE83NAMING',mechanics='A27 lowercasea..z,space;83sites; each body resets; emit deck[3*a], then pull by S composed T_a;S(p)=p+1mod83. T0=id. Each other T ranges over all even permutations of transposition distance<=4 with Ta^-1(3a-1mod83) outside{0,3,..78}. q[glyph] is a completely free83site bijection.',endpoint_representation='Unique insertion factorization, ascending distinct larger endpoints, even active count0/2/4; its exact permutation census and independent count must agree before release.',key_prior='Independent uniform legal endpoints, sampled by the exact insertion-polynomial coefficients and rejection of the no-double violation; uniform free naming. This is not a finite-PRNG sampler image count.',source='Unmodified pure n1x995_source.packet/provenance; nine copied-window natural-prose bodies, disclosed joins, shared-opening trie, exact lengths98,102,117,101,136,123,118,119,113. Development uses TRAIN role only; no language-model guidance.',implementation=[pin(ROOT/'scripts'/p) for p in CODE],controls=pin(R/'CONTROLS1154.json'),recount=pin(R/'RECOUNT1154.json'),reservations=pin(R/'RESERVATIONS1154.json'),rungs=RUNGS,pilot_seeds=[1154100000,1154100001],pilot_null_seeds=[1154150000,1154150001],gate_seeds=list(range(1154400000,1154400004)),gate_null_seeds=list(range(1154450000,1154450004)),selection='First complete SAT witness; no ngram, source-window, planted-action or naming hint. Exact dual re-encryption required before emission.',owner_rule='>=98% of1027characters (>=1007); every residual certified by the planted and returned legal keys reproducing the same ciphertext. Unique plaintext requires exact. Fresh gate>=3/4; matched nulls must produce no readable legal text.',full_powered='Both pilot plants owner-pass; both strict nulls UNSAT. Any CAPPED first plant makes that rung WALL; every harder rung is skipped. A settled first witness below98% makes the rung NOT_POWERED, not a cap or an exclusion.',ladder_information='R0fullplaintext; R1 firstLcells of each body only; R2none. Full-prefix R1 cribs may include cells beyond the shared opening. Such a rung alone never grants an opening-only gate.',opening_only_companion='If R1L<=24 is fully powered and time permits, a predeclared companion clips firstL to OPEN[b]. Both pilot plants and nulls must independently pass under this weaker information before gate eligibility. No source/action/model tuning.',gate='R2FULL_POWERED, or a FULL_POWERED opening-only companion atL<=24. Freeze gate settings before new four plants, seal all8outputs before grading. Same solver/selection/information; gate cap equals selected pilot rung.',timing='Caps are solver child budgets including model construction. Parent allows5s solely for final output/reaping; no replacement before reap. Stage2ends by01:23:08Z (110minutes after start).',blinding='Single-executor procedural sealing, not independent-human or OS-isolated blinding. The source generator holds planted answers; solver process receives only ciphertext, allowed cribs and public domains. No private fixture or historical Eye answer is opened.')
    freeze.update(engine=ENGINE,solver='Native exact QF_BV SAT; backward chronological card-origin paths. No array theory or source-language scorer.',native_build=pin(R/'NATIVE_BUILD1154.json'),native_binary=pin(G/'native1154'),memory_limit_MiB=2048,memory_cap_verdict='CAPPED, never UNSAT; a memory-bound run supplies no48hour time-only projection.')
    write(R/'DECODER_FREEZE1154.json',freeze)
    clock('stage1_decoder_checkpoint')

def check_freeze():
    f=read(R/'DECODER_FREEZE1154.json')
    for p in f['implementation']:assert pin(ROOT/p['path'])==p,('FROZEN_CODE_CHANGED',p['path'])
    assert pin(R/'NATIVE_BUILD1154.json')==f['native_build'] and pin(G/'native1154')==f['native_binary']
    return f

def crib_for(pt,length,opening=False):
    if length=='full':return pt
    return [row[:min(length,OPEN[b]) if opening else length] for b,row in enumerate(pt)]

def null_case(parent_kind,seed,name):
    ct=read(G/f'inputs/{parent_kind}.json')['ciphertext'];meta=read(G/f'inputs/{parent_kind}_meta.json')
    np=G/f'inputs/{name}_request.json';no=G/f'outputs/{name}_build.json'
    write(np,dict(parent=ct,seed=seed,pairs=meta['pairs']))
    r,_=child('tc1154_source.py',['null',np,no],20,no,f'{name}_build')
    assert r['status']=='PASS',('STRICT_NULL_BUILD',r['status'])
    write(G/f'inputs/{name}.json',dict(ciphertext=r['ciphertext']))
    return no

def call(kind,rung,truth_kind=None,opening=False):
    check_freeze();base=read(G/f'inputs/{kind}.json');name=rung['id']+'_'+kind+('_opening' if opening else '')
    if rung['length']:
        truth=read(G/f'answers/{truth_kind or kind}.json');base['crib']=crib_for(truth['source']['plaintext'],rung['length'],opening)
    base['cap']=rung['cap'];ip=G/f'inputs/{name}.json';op=G/f'outputs/{name}.json';assert not ip.exists()
    write(ip,base);r,receipt=child(ENGINE,[ip,op],rung['cap']+5,op,name)
    seal=G/f'outputs/{name}_seal.json';write(seal,dict(output=pin(op),utc=dt.datetime.now(dt.timezone.utc).isoformat(),sealed_before_grading=True))
    return dict(name=name,status=r['status'],seconds=r['seconds'],nodes=r.get('nodes',r.get('progress',{}).get('nodes')),progress=r.get('progress',{}),witnesses=len(r['keys']),input=pin(ip),output=pin(op),seal=pin(seal),child=receipt)

def grade(rec,kind):
    result=read(ROOT/rec['output']['path']);truth=read(G/f'answers/{kind}.json');ct=read(G/f'inputs/{kind}.json')['ciphertext']
    if not result['keys']:return dict(correct=None,of=1027,exact=False,owner_pass=False,equivalent=False,selected=False)
    got=result['keys'][0];pt=got['plaintext'];key=truth['key']
    assert legal(got['T']) and sorted(got['q'])==list(range(83))
    assert physical(pt,got['T'],got['q'])==ct==encode(pt,pulls(got['T']),got['q'])
    assert legal(key['T']) and physical(truth['source']['plaintext'],key['T'],key['q'])==ct
    correct=sum(x==y for row,answer in zip(pt,truth['source']['plaintext']) for x,y in zip(row,answer))
    return dict(correct=correct,of=1027,exact=correct==1027,owner_pass=correct>=1007,equivalent=True,selected=True,reencryption_characters=2054,certificate='Both complete legal keys independently physically re-encrypt their respective complete texts to exactly the same1027glyphs; no projection or unfilled cells.',same_named_actions=got['T']==key['T'],same_naming=got['q']==key['q'])

def trial(rung,opening=False):
    plants=[];grades=[];nulls=[]
    for i in range(2):
        r=call('pilot'+str(i),rung,opening=opening);plants.append(r);grades.append(grade(r,'pilot'+str(i)))
        if r['status'] in ('UNSAT','ERROR'):
            write(R/'FAILED_CONTROL1154.json',dict(status='FAILED_CONTROL',reason='An exact positive plant was rejected or the decoder errored.',case=r))
            raise RuntimeError('FAILED_CONTROL_POSITIVE_PLANT')
        print('LADDER',rung['id'],opening,i,r['status'],grades[-1]['correct'],r['seconds'],flush=True)
        if i==0 and r['status']=='CAPPED':
            # A matched null is still measured for the walled first plant.
            nulls.append(call('pilot_null0',rung,truth_kind='pilot0',opening=opening))
            return dict(status='WALL',rung=rung,opening_only=opening,plants=plants,grades=grades,nulls=nulls,second_plant='NOT_RUN_FIRST_PLANT_WALL')
    for i in range(2):nulls.append(call('pilot_null'+str(i),rung,truth_kind='pilot'+str(i),opening=opening))
    powered=all(g['owner_pass'] for g in grades) and all(r['status']=='UNSAT' for r in nulls)
    return dict(status='FULL_POWERED' if powered else 'NOT_POWERED',rung=rung,opening_only=opening,plants=plants,grades=grades,nulls=nulls)

def ladder():
    clock('stage2_ladder_before');f=check_freeze();res=read(R/'RESERVATIONS1154.json')
    for i,seed in enumerate(f['pilot_seeds']):
        make_packet(seed,res['roles']['pilot'][i],'pilot'+str(i))
        null_case('pilot'+str(i),f['pilot_null_seeds'][i],'pilot_null'+str(i))
    # Plant2is generated/sealed for replay but is not solved after a first-plant wall.
    rows=[];wall=False
    for rung in f['rungs']:
        clock('stage2_rung_before',rung=rung['id'])
        if wall:
            rows.append(dict(status='SKIPPED_FIRST_PLANT_WALL',rung=rung));continue
        row=trial(rung);rows.append(row)
        if row['status']=='WALL':wall=True
        write(R/'LADDER1154.json',dict(status='IN_PROGRESS',rows=rows))
        clock('stage2_rung_checkpoint',rung=rung['id'],outcome=row['status'])
    companions=[]
    if not wall:
        for row in rows:
            rung=row['rung']
            if row['status']=='FULL_POWERED' and type(rung['length']) is int and 0<rung['length']<=24:
                if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+4*(rung['cap']+6)<110*60:
                    companions.append(trial(rung,opening=True))
    powered=[r for r in rows if r['status']=='FULL_POWERED']
    Lstar=min([r['rung']['length'] for r in powered if type(r['rung']['length']) is int],default=None)
    eligible=next((r for r in reversed(rows) if r['rung']['id']=='R2' and r['status']=='FULL_POWERED'),None)
    if eligible is None:eligible=next((r for r in reversed(companions) if r['status']=='FULL_POWERED'),None)
    report=dict(status='WALL' if wall else 'COMPLETE',rows=rows,opening_only_companions=companions,Lstar=Lstar,full_plaintext_powered=any(r['rung']['id']=='R0' and r['status']=='FULL_POWERED' for r in rows),gate_eligible=eligible is not None,selected_gate=eligible,r2_price='NOT_ESTIMABLE from a skipped rung; no48hour completion claim and no request submitted.')
    write(R/'LADDER1154.json',report);res['used_ids']=sorted(set(res['roles']['pilot']+[res['roles']['train'][0]]));write(R/'RESERVATIONS1154_USAGE.json',res)
    clock('stage2_checkpoint',status=report['status'],Lstar=Lstar,gate_eligible=eligible is not None)

def gate():
    clock('stage3_before');f=check_freeze();lad=read(R/'LADDER1154.json')
    if not lad['gate_eligible']:
        write(R/'OWNER_GATE1154.json',dict(status='NOT_RUN',plants=0,nulls=0,reason='No eligible ciphertext-only or shared-opening-only FULL_POWERED rung.',r2_price=lad['r2_price'],request_draft='NOT_READY; no supported48hour one-worker estimate from an unrun R2.'))
        clock('stage3_checkpoint',status='NO_GATE');return
    chosen=lad['selected_gate'];rung=chosen['rung'];opening=chosen['opening_only'];res=read(R/'RESERVATIONS1154.json')
    write(R/'GATE_FREEZE1154.json',dict(status='FROZEN_BEFORE_GENERATION',decoder=pin(R/'DECODER_FREEZE1154.json'),rung=rung,opening_only=opening,seeds=f['gate_seeds'],null_seeds=f['gate_null_seeds'],rule=f['owner_rule']))
    rows=[];nulls=[]
    for i,seed in enumerate(f['gate_seeds']):
        make_packet(seed,res['roles']['gate'][i],'gate'+str(i));null_case('gate'+str(i),f['gate_null_seeds'][i],'gate_null'+str(i))
        rows.append(call('gate'+str(i),rung,opening=opening));nulls.append(call('gate_null'+str(i),rung,truth_kind='gate'+str(i),opening=opening))
    write(R/'GATE_OUTPUT_SEAL1154.json',dict(all8sealed_before_grading=True,rows=rows,nulls=nulls))
    grades=[grade(r,'gate'+str(i)) for i,r in enumerate(rows)];passes=sum(g['owner_pass'] for g in grades)
    success=passes>=3 and all(r['status']=='UNSAT' for r in nulls)
    write(R/'OWNER_GATE1154.json',dict(status='PASS' if success else 'FAIL',rows=rows,nulls=nulls,grades=grades,passes=passes,all8sealed_before_grading=True,rung=rung,opening_only=opening))
    clock('stage3_checkpoint',status='PASS' if success else 'FAIL',passes=passes)

if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze()
    elif sys.argv[1]=='ladder':ladder()
    elif sys.argv[1]=='gate':gate()
