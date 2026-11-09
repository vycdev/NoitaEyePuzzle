"""New synthetic power test: public language ordering, unchanged puzzle legality."""
from m111_1233_language_native import *
from m111_1233_late_roots import rootOwn
from m111_1233_bridge_admission import shuffle
from m111_1233_readability import features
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
    name=d['name'];tag='LANGUAGE_GATE_FREEZE1233_'+name;seeds=[1233005900000+d['index']*1000+j for j in range(4)]+[1233005930000+d['index']*1000+j for j in range(4)];kinds=['plant']*4+['realizable']*2+['shuffle']*2
    dump(tag,dict(utc=utc(),main=pin(R/'LANGUAGE_MAIN_FREEZE1233.json'),model=d,seeds=seeds,kinds=kinds,budget=1800,rule='>=3of4at98%withallremainingdifferencescertified,exactreencryption,andall4nullscompletedwithnoreadabletext.UnruncontrolsdenyPASS.'));checkpoint('owner gate freeze '+name);pushed(tag);cases=[make_case(d,'language_gate_'+name+'_'+str(j),s,k)for j,(s,k)in enumerate(zip(seeds,kinds))];fit_cases(d,cases,1800);dump('LANGUAGE_GATE_SEAL1233_'+name,dict(utc=utc(),cases=cases));checkpoint('owner gate all outputs sealed '+name);grades=evaluate(d,cases);passed=sum(g['success']for g in grades[:4])>=3 and all(g['status']!='UNRUN_TIME_LIMIT'and not g['readable']for g in grades[4:]);dump('LANGUAGE_GATE1233_'+name,dict(utc=utc(),status='PASS'if passed else'FAIL',cases=cases,grades=grades));checkpoint('owner gate grades '+name)
    if passed:actual(d)
    return'PASS'if passed else'FAIL'

def actual(d):
    name=d['name'];tag='LANGUAGE_EYE_FREEZE1233_'+name;inputs=[('Eye',G/'inputs/corrected_Eye.json')]+[('parent'+str(j),G/'inputs'/('corrected_parent'+str(j)+'.json'))for j in range(4)]
    dump(tag,dict(utc=utc(),gate=pin(R/('LANGUAGE_GATE1233_'+name+'.json')),main=pin(R/'LANGUAGE_MAIN_FREEZE1233.json'),model=d,budget=1800,inputs=[dict(label=n,**pin(p))for n,p in inputs],contrast_seeds=[1233005960000+j for j in range(4)],source='Fourfreshlegalsame-modelpositives;createdafterthispushedfreeze. No sourceanswerssuppliedtonative.',memo='Reuseexactphysicalsolverinputhashatfixed1800scapacrossapprovedrenderings;neverrepeatacappedEyeinput.'));checkpoint('frozen actual Eye R route '+name);pushed(tag)
    for j in range(4):
        p=late_source(d,1233005960000+j);ct=bridge_encode(d,p['sigma'],p['latent']);q=G/'inputs'/('latecontrast_'+str(d['law'])+'_'+str(j)+'.json');write(q,dict(ct=ct));inputs.append(('contrast'+str(j),q))
    dump('LANGUAGE_EYE_INPUTS1233_'+name,dict(utc=utc(),inputs=[dict(label=n,**pin(p))for n,p in inputs]));checkpoint('actual comparison inputs sealed '+name);rows=[]
    for label,ip in inputs:
        ct=read(ip)['ct'];work=G/'solver_runs'/('actual_signature_'+str(d['law']));work.mkdir(parents=True,exist_ok=True);q=work/'signature.txt';export(d,ct,q,1800);identity=hashlib.sha256(q.read_bytes()).hexdigest();memo=G/'outputs'/('language_actualmemo_'+identity+'.json')
        if memo.exists():r=read(memo);reused=True
        elif(END-dt.datetime.now(dt.timezone.utc)).total_seconds()<2100:r=dict(status='UNRUN_TIME_LIMIT');reused=False
        else:r=batch([dict(model=d,ct=ct,label='languageEye_'+name+'_'+label)],1800)[0];write(memo,r);reused=False
        f=None
        if r['status']=='SAT':p=render(d,r['latent']);assert late_replay(d,0,r['sigma'],p)==ct;f=features(p)
        rows.append(dict(label=label,status=r['status'],physical_reuse=reused,features=f,readable=bool(f and f['accepted_v3']),memo=pin(memo)if memo.exists()else None))
        if label=='Eye'and r['status']in('CAPPED','UNRUN_TIME_LIMIT'):(ROOT/'notes/REQUEST_DRAFT_1233.md').write_text('Unsubmitted request draft. '+name+' Eye R '+r['status']+' under the fixed1800secondmodel. No job has been submitted; cap isUNKNOWN, not an exclusion.\n')
        if label=='Eye'and f and f['accepted_v3']:print('READABLE_EYE_CANDIDATE',name,flush=True)
    dump('LANGUAGE_EYE1233_'+name,dict(utc=utc(),rows=rows));checkpoint('actual Eye and comparison outcomes '+name)

def inactive():
    active={}
    for line in (R/'CHILDREN1233.jsonl').read_text().splitlines():
        r=json.loads(line)
        if r['action']=='launch':active[r['pid']]=r
        else:active.pop(r['pid'],None)
    assert not active, 'Other owned numerical children still active'

def prepare():
    setup();inactive();clock('language_prepare');compile_engine();d=next(d for d in late_designs()if d['name']=='LATE_S3_KLEIN0_ENDING1')
    dump('LANGUAGE_MAIN_FREEZE1233',dict(utc=utc(),model=d,code=[pin(ROOT/'scripts'/p)for p in ('m111_1233_language.py','m111_1233_language_native.py','m111_1233_language_solver.cpp')],binary=pin(G/'language_solver'),table=pin(G/'lm27.npy'),change='Only candidate order changes: sum public A27 log probabilities of newly completed distinct inner tetragram class contexts. No score threshold prunes a legal candidate. All legality, source constraints and independent replay remain identical.',training='Pinned public PG11/84 table, not planting books or hidden answers. NPY little-endian float64 payload at verified128byteoffset,531441entries.',controls='Replay3existing frozen plants and3one-glyph faults under supplied keys, then one revealed admission case with unknown naming and all inner classes except the first supplied, to exercise language branching. Controls earn no gate credit.',pilot_seeds=[1233005650000+j for j in range(2)],pilot='2freshplants,900seconds each,2singlethreadworkers; outputs sealed before answers. Both>=1007/1027, exact reencryption and certified equivalent differences required forPOWERED.',gate='OnlyPOWERED:separate freeze4freshplants4matchednulls,1800seconds percase,owner3of4at98pluscertifiedequivalenceandexactreencryption,noreadablenulls; unrun time-limited cases denyPASS.',Eye='OnlyPASS:separate frozen1800second Eye R+4exactparents+4legalcontrasts; no repeat cap; no actual bytes read before thatfreeze.',deadline='No case unless full cap plus300seconds closeout fits23:05:10Z.'))
    checkpoint('stage5 freeze public language-ordered puzzle power pilot');pushed('LANGUAGE_MAIN_FREEZE1233');rows=[]
    for name in read(R/'LATE_ROOTS1233.json')['retained']:
        m=next(x for x in late_designs()if x['name']==name);tag=name+'_0';a=read(G/'answers'/(tag+'.json'));ct=read(G/'inputs'/(tag+'.json'))['ct'];bad=[r.copy()for r in ct];bad[0][0]=(bad[0][0]+1)%83
        good,fault=batch([dict(model=m,ct=ct,label='language_known_'+tag,sigma=a['sigma']),dict(model=m,ct=bad,label='language_fault_'+tag,sigma=a['sigma'])],30)
        assert good['status']=='SAT'and good['plaintext']==a['plaintext']and fault['status']=='UNSAT';rows.append(dict(name=name,correct=1027,fault='UNSAT'))
    # Exercise branching with an unknown naming and just one unknown inner class.
    # This is an engineering replay of a revealed admission case, never a gate.
    import m111_1233_language_native as eng
    original=eng.export;partial_trace=a['latent']
    def partial_export(model,cipher,path,cap,supplied=None):
        assert supplied is None
        schema=original(model,cipher,path,cap);owner,ids=schema;tokens=path.read_text().split();free=ids[owner[0,0]]
        for b,row in enumerate(partial_trace):
            for t,v in enumerate(row):
                j=ids[owner[b,t]]
                if j!=free:tokens[99+j]=str(v)
        path.write_text(' '.join(tokens)+'\n');return schema
    eng.export=partial_export
    try:partial=batch([dict(model=m,ct=ct,label='language_one_unknown_class')],10)[0]
    finally:eng.export=original
    assert partial['status']=='SAT'and partial['exact_reencryption']
    dump('LANGUAGE_CONTROLS1233',dict(utc=utc(),status='PASS',rows=rows,characters=3081,branch_control=dict(status=partial['status'],nodes=partial['nodes'],free_inner_classes=1,naming_supplied=False,exact_reencryption=True,owner_gate_credit=0)));checkpoint('stage5 language-ordered full-key and branch controls pass')

def main():
    setup();inactive();pushed('LANGUAGE_MAIN_FREEZE1233');pushed('LANGUAGE_CONTROLS1233');clock('language_power_start');spec=read(R/'LANGUAGE_MAIN_FREEZE1233.json');d=spec['model'];cases=[make_case(d,'language_pilot_'+str(j),seed)for j,seed in enumerate(spec['pilot_seeds'])];fit_cases(d,cases,900)
    dump('LANGUAGE_PILOT_SEAL1233',dict(utc=utc(),cases=cases));checkpoint('stage5 language pilot outputs sealed before answers');grades=evaluate(d,cases);powered=all(r['success']for r in grades);result=dict(utc=utc(),status='POWERED'if powered else'UNPOWERED',cases=cases,grades=grades)
    dump('LANGUAGE_PILOT1233',result);checkpoint('stage5 language pilot evaluation');print('LANGUAGE_PILOT',result['status'],[(g['status'],g.get('correct'))for g in grades],flush=True)
    if powered:result['gate']=gate(d)
    dump('LANGUAGE_MAIN1233',result);checkpoint('stage5 language power and conditional gate route complete')

if __name__=='__main__':globals()[sys.argv[1]]()
