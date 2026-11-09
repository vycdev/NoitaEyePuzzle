"""R-only power pilots, conditional owner gates, and conditional frozen Eye R.

The native process receives ciphertext plus109opening/17mask equalities. It
does not receive copied plaintext, identity-word padding, cribs or answers.
"""
from m111_1233_native import *
from m111_1233_readability import features
def compact(rr):return {k:v for k,v in rr.items()if k not in ('plaintext','latent','sigma')}
def seal(label,x):
    path=G/'outputs'/(label+'.json');write(path,x);return pin(path)
def grade(d,answer,output,ct):
    r=read(ROOT/output['path']);a=read(ROOT/answer['path']);correct=0;valid=False;f=None
    if r['status']=='SAT':
        assert replay3(d,r['key'],r['sigma'],r['plaintext'])==ct;valid=True;correct=sum(x==y for p,q in zip(a['plaintext'],r['plaintext'])for x,y in zip(p,q));f=features(r['plaintext'])
    return dict(status=r['status'],correct=correct,total=1027,accuracy=correct/1027,valid=valid,differences_certified=valid,success=valid and correct>=1007,features=f,readable=bool(valid and f and f['accepted_v3']),nodes=r.get('nodes'),leaves=r.get('leaves'),seconds=r.get('native_seconds',0))
def freeze():
    setup();clock('stage4_main_freeze');disk('stage4_main_freeze');pushed('EYE_CONTRAST1233_R3');pushed('NATIVE_CONTROLS1233');old=read(R/'EYE_CONTRAST1233_R3.json')
    dump('MAIN_FREEZE1233',dict(utc=utc(),ranked=old['ranked'],models=designs3(),code=[pin(ROOT/'scripts'/p)for p in ('m111_1233_main.py','m111_1233_native.py','m111_1233_solver.cpp','m111_1233_common.py')],binary=pin(G/'solver'),readability=pin(R/'A27V3_1233.json'),R='Exactly109opening+17mask latent equalities; inner identity before49 makes these the surface equalities too. No copy tie, source bridge, supplied key, supplied plaintext, crib or LM objective. Deterministic chronological finite CSP; all16orientations, one83!naming. Public fixed frequency order only.',pilot='Each ranked Rsurvivor: two fresh plants,900native seconds each, one numerical worker, total30min cap. Both need>=1007/1027correct, exact all-message reencryption and certified ciphertext equivalence for every difference. Outputs for both sealed before evaluator answers are opened. A failed/capped pilot is UNPOWERED, then continue.',pilot_seeds=1233005000000,gate='OnlyPOWERED: separately push gate freeze before generating4freshplants+4matchedrealizableuntied-copy nulls,1800s/case. Seal all8outputs before revealing answers. PASS>=3/4plants satisfy98%+certifiedequivalence+exactreencryption, and all4nulls produce no valid A27v3-readable text. Capped plants fail; unrun controls prevent PASS.',gate_seeds=1233006000000,Eye='OnlyPASS: separately push one1800sEyeR+4parents+4designlegalcontrasts freeze at same model/solver/Rframing and1800sbudget. Record capsUNKNOWN and write unsubmittedREQUEST_DRAFT. No job submission.',input_isolation='Each native run has a fresh task-local solver directory containing its serialized input and output only. Answers remain outside that directory in generated/m111_1233/evaluator. The C++program opens only its two explicit input/output arguments. This is code-enforced input separation, not OS denial of access to ancestors.',engineering='Checkpoint lock and atomic receipts prevent two task-owned controllers from racing. Native cwd isolation changes paths only; search,model,source,thresholds are unchanged. Supplied-key replay already verifies24full messagesets and24faults; a directory smoke follows before pilot draws.',time='Every stage checks UTC and disk. Do not launch a fullcap call unless it fits with300scloseout;4hdeadline23:05:10Z. Maxone native solver plusone independent numerical audit worker.'))
    checkpoint('main freeze ranked R pilots conditional gates and input isolation')
def smoke():
    d=designs3()[0];a=read(G/'answers'/(d['name']+'_0.json'));ct=read(G/'inputs'/(d['name']+'_0.json'))['ciphertext'];r=solve(d,ct,'directory_smoke',10,(a['key'],a['sigma']));assert r['status']=='SAT'and r['plaintext']==a['plaintext'];dump('DIRECTORY_SMOKE1233',dict(utc=utc(),status='PASS',solver_input=r['input'],output=r['output'],characters=1027,answer_exported=False));checkpoint('main isolated-directory supplied-key smoke passes')
def fitcase(d,label,seed,tied,cap):
    if (END-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+300:return dict(label=label,status='UNRUN_TIME_LIMIT',blocker='Four-hour awake cap cannot fit the full frozen case budget plus300scloseout.')
    packet=source3(d,'EN',seed,tied);ct=encode3(d,packet['key'],packet['sigma'],packet['latent']);ap=G/'evaluator'/(label+'.json');write(ap,packet);ip=G/'inputs'/(label+'.json');write(ip,dict(design=d,ct=ct,level='R',seed=seed));rr=solve(d,ct,label,cap,level='R');op=seal(label,rr)
    return dict(label=label,status=rr['status'],answer=pin(ap),input=pin(ip),output=op,nodes=rr['nodes'],leaves=rr['leaves'],seconds=rr['native_seconds'])
def evaluate_cases(d,cases):
    # This complete seal is written BEFORE the first evaluator answer is read.
    for c in cases:
        if 'output'in c:assert pin(ROOT/c['output']['path'])==c['output']
    grades=[]
    for c in cases:
        if 'output'not in c:grades.append(dict(status=c['status'],success=False,readable=False));continue
        ct=read(ROOT/c['input']['path'])['ct'];grades.append(grade(d,c['answer'],c['output'],ct))
    return grades
def gate(d):
    name=d['name'];tag='GATE_FREEZE1233_'+name
    dump(tag,dict(utc=utc(),main=pin(R/'MAIN_FREEZE1233.json'),model=d,solver=pin(G/'solver'),budget_seconds=1800,plant_seeds=[1233006000000+d['index']*1000+j for j in range(4)],null_seeds=[1233006500000+d['index']*1000+j for j in range(4)],rule=read(R/'MAIN_FREEZE1233.json')['gate'],outputs_sealed_before_reveal=True));checkpoint('gate freeze '+name);pushed(tag)
    cases=[]
    for j in range(8):cases.append(fitcase(d,'gate_'+name+'_'+str(j),(1233006000000 if j<4 else 1233006500000)+d['index']*1000+j%4,j<4,1800))
    dump('GATE_SEAL1233_'+name,dict(utc=utc(),cases=cases));checkpoint('gate all outputs sealed '+name);gs=evaluate_cases(d,cases);passed=sum(x['success']for x in gs[:4])>=3 and all(x['status']!='UNRUN_TIME_LIMIT'and not x['readable']for x in gs[4:]);dump('GATE1233_'+name,dict(utc=utc(),status='PASS'if passed else'FAIL',cases=cases,grades=gs));checkpoint('gate grade '+name)
    if passed:eye(d)
    return dict(name=name,status='PASS'if passed else'FAIL')
def eye(d):
    name=d['name'];tag='EYE_FREEZE1233_'+name;inputs=[('Eye',G/'inputs/actual_Eye.json')]+[('parent'+str(j),G/'inputs'/('actual_parent'+str(j)+'.json'))for j in range(4)]
    dump(tag,dict(utc=utc(),gate=pin(R/('GATE1233_'+name+'.json')),model=d,solver=pin(G/'solver'),budget_seconds=1800,R_equalities=126,inputs=[dict(label=n,**pin(p))for n,p in inputs],contrast_seeds=[1233008900000+d['index']*1000+j for j in range(4)],contrasts='Four fresh positive legal encodings under this exact design; generated only after this freeze is pushed. Calibration, not independent Eye evidence.',once=True,cribs=0));checkpoint('Eye R freeze '+name);pushed(tag)
    for j in range(4):
        p=source3(d,'EN',1233008900000+d['index']*1000+j);ct=encode3(d,p['key'],p['sigma'],p['latent']);q=G/'inputs'/('contrast_'+name+'_'+str(j)+'.json');write(q,dict(ct=ct));inputs.append(('contrast'+str(j),q))
    dump('EYE_INPUT_SEAL1233_'+name,dict(utc=utc(),inputs=[dict(label=n,**pin(p))for n,p in inputs]));checkpoint('Eye comparison inputs sealed '+name);rows=[]
    for label,path in inputs:
        if (END-dt.datetime.now(dt.timezone.utc)).total_seconds()<2100:rows.append(dict(label=label,status='UNRUN_TIME_LIMIT'));continue
        ct=read(path)['ct'];rr=solve(d,ct,'EyeR_'+name+'_'+label,1800,level='R');op=seal('EyeR_'+name+'_'+label,rr);f=features(rr['plaintext'])if rr['status']=='SAT'else None;rows.append(dict(label=label,**compact(rr),bulk=op,features=f,readable=bool(f and f['accepted_v3'])));event('ACTUAL_ACCESS1233',dict(utc=utc(),call=tag,label=label,input=pin(path)))
        if label=='Eye'and rr['status']=='CAPPED':
            (ROOT/'notes/REQUEST_DRAFT_1233.md').write_text('Unsubmitted request draft. '+name+' Eye R capped at1800seconds under the frozen legal model and Rframing. It remainsUNKNOWN; no new job is submitted.\n')
        if label=='Eye'and f and f['accepted_v3']:print('READABLE_EYE_CANDIDATE',name,op,flush=True)
    dump('EYE1233_'+name,dict(utc=utc(),rows=rows));checkpoint('Eye R and comparison outcomes '+name)
def main():
    setup();pushed('MAIN_FREEZE1233');clock('stage4_main_start');smoke();rows=[]
    for name in read(R/'MAIN_FREEZE1233.json')['ranked']:
        d=next(d for d in designs3()if d['name']==name);tag='PILOT_FREEZE1233_'+name
        dump(tag,dict(utc=utc(),main=pin(R/'MAIN_FREEZE1233.json'),model=d,seeds=[1233005000000+d['index']*1000+j for j in range(2)],budget_each=900,case_count=2,framing='R109+17only; no copy or bridge ties',outputs=['pilot_'+name+'_'+str(j)for j in range(2)],rule='Both>=1007correct, exact reencryption, all differences certified equivalent; caps fail. All outputs sealed before evaluator reveal.'))
        checkpoint('power pilot freeze '+name);pushed(tag);cases=[fitcase(d,'pilot_'+name+'_'+str(j),1233005000000+d['index']*1000+j,True,900)for j in range(2)];dump('PILOT_SEAL1233_'+name,dict(utc=utc(),cases=cases));checkpoint('power pilot outputs sealed '+name);gs=evaluate_cases(d,cases);powered=all(x['success']for x in gs);rec=dict(name=name,status='POWERED'if powered else'UNPOWERED',cases=cases,grades=gs);rows.append(rec);dump('PILOTS1233',dict(utc=utc(),rows=rows));checkpoint('power pilot grade '+name);print('PILOT',name,rec['status'],[(x['status'],x.get('correct'))for x in gs],flush=True)
        if powered:rec['gate']=gate(d)
    dump('MAIN1233',dict(utc=utc(),rows=rows,pilots=len(rows),powered=sum(x['status']=='POWERED'for x in rows),gates=sum('gate'in x for x in rows),Eye_calls=sum((R/('EYE1233_'+x['name']+'.json')).exists()for x in rows),completed_awake=clock('stage4_main_complete')));checkpoint('main all eligible R pilot routes and conditional gates completed')
if __name__=='__main__':globals()[sys.argv[1]]()
