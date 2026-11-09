"""Frozen unknown-key puzzle pilots and owner-gated actual Rmechanism runs."""
from m111_1233_late_native import *
from m111_1233_late_roots import rootOwn
from m111_1233_bridge_admission import shuffle
from m111_1233_readability import features
def controls():
    setup();clock('late_native_controls');rows=[]
    for d in late_designs():
        for j in range(2):
            tag=d['name']+'_'+str(j);a=read(G/'answers'/(tag+'.json'));ct=read(G/'inputs'/(tag+'.json'))['ct'];bad=[r.copy()for r in ct];bad[0][0]=(bad[0][0]+1)%83
            good,fault=batch([dict(model=d,ct=ct,label='late_known_'+tag,sigma=a['sigma']),dict(model=d,ct=bad,label='late_fault_'+tag,sigma=a['sigma'])],30);assert good['status']=='SAT'and good['plaintext']==a['plaintext']and fault['status']=='UNSAT';rows.append(dict(name=d['name'],case=j,correct=1027,reencryption=True,fault='UNSAT'))
    dump('LATE_NATIVE_CONTROLS1233',dict(utc=utc(),rows=rows,characters=1027*len(rows),unknown_key_gate_credit=0,binary=pin(G/'bridge_solver'),source=pin(ROOT/'scripts/m111_1233_bridge_solver.cpp')));checkpoint('main intrinsic inner-copy decoder full-key controls pass')
def freeze():
    setup();clock('late_main_freeze');pushed('LATE_ROOTS1233');pushed('LATE_NATIVE_CONTROLS1233');models=read(R/'LATE_ROOTS1233.json')['retained']
    dump('LATE_MAIN_FREEZE1233',dict(utc=utc(),models=models,source=pin(R/'LATE_FREEZE1233.json'),decoder=[pin(ROOT/'scripts'/p)for p in('m111_1233_late_native.py','m111_1233_late_run.py','m111_1233_bridge_solver.cpp')],binary=pin(G/'bridge_solver'),framing='R109opening+17masksurfaceequalities;model-intrinsicS3INNERsymboltiesandprefix-productequality. No literal surface-copy assumption, no canonical neutral-word padding, no plaintext, key or named crib supplied.',source_legal='All innerS3classes plus tiedentry5,54/7,58 and exact equality of both83component prefixproducts. Native checks these as source-law constraints, not resets.',pilot='Twofreshplants/model,900s/case,two single-threadworkersconcurrently(1800native seconds total,<=30minawakebudget). Both>=1007correct,exactreencryptionandcertifiedequivalence. Sealbothbeforeanswers. Unpowered/capped=>nextmodel.',gate='OnlyPOWERED:separatelypush4freshplants+4nulls at1800s/case;two untiedS3realizable encryptions andtwo fullS3/entry/header/histogram/nodouble-preserving shuffles. Sealall8beforeanswers. >=3/4plants98%+equivalence, allnullsnoreadableA27v3text. Structural prefilter is part of the same frozen model.',Eye='OnlyPASS:push one1800sEyeRmechanism call+4exact1230parents+4freshdesignlegalpositives. Physicalsolverinputhashmemoization preventsduplicateEyefitsacrossending/order renderings withidenticalouterCSP;onlygate-passedrenderingsareevaluated. CapsUNKNOWN,unsubmittedREQUEST_DRAFT.',readability=pin(R/'A27V3_1233.json'),seeds=dict(pilot=1233005250000,gate_plants=1233005300000,gate_nulls=1233005330000,contrasts=1233005360000),time='Do not launch900/1800s cases unless fullcap+300scloseout fits23:05:10Z.',input_isolation='Nativecasecwdcontainsserializedciphertext/modelinputonlyanditsoutputs/progress;answersinevaluatoroutsidecwd. C++ opens only explicitinput/output andderivedprogress paths, not answer paths. No OS-isolation claim.'));checkpoint('main freeze corrected unknown-key pilots gates and actual route')
def make_case(d,label,seed,kind='plant'):
    packet=late_source(d,seed,tied=kind!='realizable');ct=bridge_encode(d,packet['sigma'],packet['latent']);meta={}
    if kind=='shuffle':ct,meta=shuffle(ct,seed)
    ip=G/'inputs'/(label+'.json');ap=G/'evaluator'/(label+'.json');write(ip,dict(ct=ct,model=d,seed=seed));write(ap,packet);return dict(label=label,kind=kind,input=pin(ip),answer=pin(ap),null_certificate=meta)
def fit_cases(d,cases,cap):
    outputs=[None]*len(cases);todo=[]
    for i,c in enumerate(cases):
        ct=read(ROOT/c['input']['path'])['ct'];r=rootOwn(d,ct)
        if r['status']=='REJECTS':outputs[i]=dict(status='UNSAT_ROOT',certificate=r['certificate'],nodes=0,leaves=0,native_seconds=0)
        else:todo.append((i,dict(model=d,ct=ct,label=c['label'])))
    for start in range(0,len(todo),2):
        group=todo[start:start+2]
        if(END-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+300:
            for i,e in group:outputs[i]=dict(status='UNRUN_TIME_LIMIT',reason='Full frozen case cap plus closeout cannot fit the four-hour limit.')
            continue
        results=batch([e for _,e in group],cap)
        for(i,e),rr in zip(group,results):outputs[i]=rr
    for c,r in zip(cases,outputs):
        op=G/'outputs'/(c['label']+'.json');write(op,r);c['output']=pin(op);c['status']=r['status']
    return cases
def evaluate(d,cases):
    out=[]
    for c in cases:
        r=read(ROOT/c['output']['path']);g=dict(status=r['status'],success=False,readable=False,nodes=r.get('nodes',0),leaves=r.get('leaves',0),max_depth=r.get('max_depth'),native_seconds=r.get('native_seconds',0))
        if r['status']=='SAT':
            ct=read(ROOT/c['input']['path'])['ct'];assert source_legal(d,r['latent'])and late_replay(d,0,r['sigma'],r['plaintext'])==ct;f=features(r['plaintext']);g.update(valid=True,features=f,readable=f['accepted_v3'],differences_certified=True)
            if c['kind']=='plant':
                truth=read(ROOT/c['answer']['path']);correct=sum(x==y for a,b in zip(truth['plaintext'],r['plaintext'])for x,y in zip(a,b));g.update(correct=correct,accuracy=correct/1027,success=correct>=1007)
        out.append(g)
    return out
def gate(d):
    name=d['name'];tag='LATE_GATE_FREEZE1233_'+name;seeds=[1233005300000+d['index']*1000+j for j in range(4)]+[1233005330000+d['index']*1000+j for j in range(4)];kinds=['plant']*4+['realizable']*2+['shuffle']*2
    dump(tag,dict(utc=utc(),main=pin(R/'LATE_MAIN_FREEZE1233.json'),model=d,seeds=seeds,kinds=kinds,budget=1800,rule='>=3of4at98%withallremainingdifferencescertified,exactreencryption,andall4nullscompletedwithnoreadabletext.UnruncontrolsdenyPASS.'));checkpoint('owner gate freeze '+name);pushed(tag);cases=[make_case(d,'late_gate_'+name+'_'+str(j),s,k)for j,(s,k)in enumerate(zip(seeds,kinds))];fit_cases(d,cases,1800);dump('LATE_GATE_SEAL1233_'+name,dict(utc=utc(),cases=cases));checkpoint('owner gate all outputs sealed '+name);grades=evaluate(d,cases);passed=sum(g['success']for g in grades[:4])>=3 and all(g['status']!='UNRUN_TIME_LIMIT'and not g['readable']for g in grades[4:]);dump('LATE_GATE1233_'+name,dict(utc=utc(),status='PASS'if passed else'FAIL',cases=cases,grades=grades));checkpoint('owner gate grades '+name)
    if passed:actual(d)
    return'PASS'if passed else'FAIL'
def actual(d):
    name=d['name'];tag='LATE_EYE_FREEZE1233_'+name;inputs=[('Eye',G/'inputs/corrected_Eye.json')]+[('parent'+str(j),G/'inputs'/('corrected_parent'+str(j)+'.json'))for j in range(4)]
    dump(tag,dict(utc=utc(),gate=pin(R/('LATE_GATE1233_'+name+'.json')),main=pin(R/'LATE_MAIN_FREEZE1233.json'),model=d,budget=1800,inputs=[dict(label=n,**pin(p))for n,p in inputs],contrast_seeds=[1233005360000+j for j in range(4)],source='Fourfreshlegalsame-modelpositives;createdafterthispushedfreeze. No sourceanswerssuppliedtonative.',memo='Reuseexactphysicalsolverinputhashatfixed1800scapacrossapprovedrenderings;neverrepeatacappedEyeinput.'));checkpoint('frozen actual Eye R route '+name);pushed(tag)
    for j in range(4):
        p=late_source(d,1233005360000+j);ct=bridge_encode(d,p['sigma'],p['latent']);q=G/'inputs'/('latecontrast_'+str(d['law'])+'_'+str(j)+'.json');write(q,dict(ct=ct));inputs.append(('contrast'+str(j),q))
    dump('LATE_EYE_INPUTS1233_'+name,dict(utc=utc(),inputs=[dict(label=n,**pin(p))for n,p in inputs]));checkpoint('actual comparison inputs sealed '+name);rows=[]
    for label,ip in inputs:
        ct=read(ip)['ct'];work=G/'solver_runs'/('actual_signature_'+str(d['law']));work.mkdir(parents=True,exist_ok=True);q=work/'signature.txt';export(d,ct,q,1800);identity=hashlib.sha256(q.read_bytes()).hexdigest();memo=G/'outputs'/('actualmemo_'+identity+'.json')
        if memo.exists():r=read(memo);reused=True
        elif(END-dt.datetime.now(dt.timezone.utc)).total_seconds()<2100:r=dict(status='UNRUN_TIME_LIMIT');reused=False
        else:r=batch([dict(model=d,ct=ct,label='lateEye_'+name+'_'+label)],1800)[0];write(memo,r);reused=False
        f=None
        if r['status']=='SAT':p=render(d,r['latent']);assert late_replay(d,0,r['sigma'],p)==ct;f=features(p)
        rows.append(dict(label=label,status=r['status'],physical_reuse=reused,features=f,readable=bool(f and f['accepted_v3']),memo=pin(memo)if memo.exists()else None))
        if label=='Eye'and r['status']in('CAPPED','UNRUN_TIME_LIMIT'):(ROOT/'notes/REQUEST_DRAFT_1233.md').write_text('Unsubmitted request draft. '+name+' Eye R '+r['status']+' under the fixed1800secondmodel. No job has been submitted; cap isUNKNOWN, not an exclusion.\n')
        if label=='Eye'and f and f['accepted_v3']:print('READABLE_EYE_CANDIDATE',name,flush=True)
    dump('LATE_EYE1233_'+name,dict(utc=utc(),rows=rows));checkpoint('actual Eye and comparison outcomes '+name)
def main():
    setup();pushed('LATE_MAIN_FREEZE1233');clock('late_main_start');rows=[]
    for name in read(R/'LATE_MAIN_FREEZE1233.json')['models']:
        d=next(d for d in late_designs()if d['name']==name);tag='LATE_PILOT_FREEZE1233_'+name;seeds=[1233005250000+d['index']*1000+j for j in range(2)]
        dump(tag,dict(utc=utc(),main=pin(R/'LATE_MAIN_FREEZE1233.json'),model=d,seeds=seeds,case_cap=900,workers=2,rule='Both>=1007/1027withcertifiedequivalenceandexactreencryption.Sealbothbeforetruthreveal.Capsfailpower.'));checkpoint('corrected power pilot freeze '+name);pushed(tag);cases=[make_case(d,'late_pilot_'+name+'_'+str(j),s)for j,s in enumerate(seeds)];fit_cases(d,cases,900);dump('LATE_PILOT_SEAL1233_'+name,dict(utc=utc(),cases=cases));checkpoint('corrected pilot outputs sealed '+name);grades=evaluate(d,cases);powered=all(g['success']for g in grades);rec=dict(name=name,status='POWERED'if powered else'UNPOWERED',cases=cases,grades=grades);rows.append(rec);dump('LATE_PILOTS1233',dict(utc=utc(),rows=rows));checkpoint('corrected pilot grade '+name);print('LATE_PILOT',name,rec['status'],[(g['status'],g.get('correct'))for g in grades],flush=True)
        if powered:rec['gate']=gate(d)
    dump('LATE_MAIN1233',dict(utc=utc(),rows=rows,powered=sum(r['status']=='POWERED'for r in rows),gates=sum('gate'in r for r in rows),actual_results=[p.name for p in R.glob('LATE_EYE1233_*.json')],completed_awake=clock('late_main_complete')));checkpoint('corrected main pilots and conditional gate routes complete')
if __name__=='__main__':globals()[sys.argv[1]]()
