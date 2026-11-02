"""Pilot, same-plant unlock curves, then separately frozen k27 rung."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from controls874 import *
from information874 import language_score
CONFIGS=['BASE','P','PE','PEL','PO'];LADDER=[2,4,8,12,16,20,27]
def fresh(name,trial,index):
    p=make(name,trial,index);p['detected']=detector(p['cipher'])['eq'];write(G/'inputs'/(name+'.json'),p);return p
def pilot():
    clock('curve_pilot_before');assert read(D/'CONTROLS.json')['passed']
    write(D/'PILOT_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),caps=90,plants=2,k=[2,4],configs=['BASE','P'],resolution_rule='any matched success difference OR at least factor2 first-witness nodes or seconds in a completed matched case; not a main success claim',solver=filepin(D/'solver874.cpp')))
    pp=[fresh('curvepilot'+str(i),874200000+i,i) for i in (0,1)];items=[]
    for k in (2,4):
        for c in ('BASE','P'):
            for p in pp:
                clock('curve_pilot_case_before',id=p['id'],config=c,k=k);items.append(solve(p,c,k,90));checkpoint('curve_pilot_case_'+str(len(items)),status=items[-1]['z']['status'])
    rows=seal_grade(items,'curve_pilot');errors=[e for i in items for e in audit(i)];assert not errors
    resolve=[]
    for p in pp:
        for k in (2,4):
            a=next(r for r in rows if r['id']==p['id'] and r['k']==k and r['config']=='BASE');b=next(r for r in rows if r['id']==p['id'] and r['k']==k and r['config']=='P')
            different=a['pass']!=b['pass']
            ratio=(max(a['nodes'],b['nodes'])>=2*min(a['nodes'],b['nodes']) or max(a['seconds'],b['seconds'])>=2*min(a['seconds'],b['seconds']))
            if different or (a['complete'] and b['complete'] and ratio):resolve.append(dict(id=p['id'],k=k))
    write(D/'PILOT_DECISION.json',dict(resolves_difference=bool(resolve),resolved_cases=resolve,errors=errors))
    # Wrong-language ranking report-only, at the same k2/cap as the pilot.
    wrong=[]
    for p in pp:wrong.append(solve(p,'PEL',2,90,tag=p['id']+'_wronglang',extra=dict(model=model_for(p,wrong=True))))
    wr=seal_grade(wrong,'wrong_language');write(D/'WRONG_LANGUAGE.json',dict(rows=wr,source_scores=[dict(id=p['id'],right=language_score(p,read(G/'answers'/(p['id']+'.json'))['source']['pt']),wrong=language_score(p,read(G/'answers'/(p['id']+'.json'))['source']['pt'],wrong=True)) for p in pp],report_only=True))
    checkpoint('curve_pilot_complete',resolves=bool(resolve));return bool(resolve)
def curve():
    clock('unlock_before');assert read(D/'PILOT_DECISION.json')['resolves_difference']
    write(D/'CURVE_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),configs=CONFIGS,ladder=LADDER,cap_s=90,n=4,source_indices=[0,1,2,3],unknown_sets='nested random.Random(874777000+trial).shuffle, before solver',stop='first k below3/4',solver=filepin(D/'solver874.cpp'),protocol=filepin(D/'PROTOCOL.md')))
    pp=[fresh('unlock'+str(i),874300000+i,i) for i in range(4)];allrows=[];unlocks={c:0 for c in CONFIGS};drops=[];tic=time.monotonic()
    # Adaptive budget decision may omit k20 then k16, never fit a growth law.
    omit=set()
    for c in CONFIGS:
        for k in LADDER:
            elapsed=time.monotonic()-tic;left=14400-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
            if elapsed+360>5400 and 20 not in omit:omit.add(20)
            if elapsed+360>5400 and 20 in omit:omit.add(16)
            if k in omit:
                drops.append(dict(config=c,k=k,reason='90min stage forecast; omit20 then16',elapsed_s=elapsed,left_s=left));continue
            if elapsed>=5400 or left<90:
                write(D/'CURVE.json',dict(rows=allrows,unlocks=unlocks,drops=drops,incomplete=True,reason='stage/overall time limit'));checkpoint('unlock_complete',incomplete=True);return
            items=[]
            for p in pp:
                clock('unlock_case_before',config=c,k=k,id=p['id']);items.append(solve(p,c,k,90));checkpoint('unlock_case_'+str(len(allrows)+len(items)),status=items[-1]['z']['status'])
            rows=seal_grade(items,f'unlock_{c}_k{k}');assert not [e for i in items for e in audit(i)];allrows+=rows
            passed=sum(r['pass'] for r in rows)
            if passed>=3:unlocks[c]=k
            write(D/'CURVE.json',dict(rows=allrows,unlocks=unlocks,drops=drops,incomplete=False))
            print('UNLOCK',c,k,passed,unlocks[c],flush=True)
            if passed<3:break
    checkpoint('unlock_complete',unlocks=unlocks)
def rung():
    clock('rung_before');assert read(D/'CONTROLS.json')['passed']
    write(D/'RUNG_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),config='PEL',oracle='PO',k=27,cap_s=600,hard_equalities=False,source_book_exclusion=True,prefix_ranking_only=True,solver=filepin(D/'solver874.cpp'),information=filepin(D/'INFORMATION.json'),protocol=filepin(D/'PROTOCOL.md'),stop='no fresh validation if any realistic pilot fails',second='after first witness continue remaining time for distinct plaintext'))
    pp=[fresh('rungpilot'+str(i),874400000+i,i) for i in (0,1)];items=[]
    for p in pp:
        clock('rung_pilot_case_before',id=p['id']);items.append(solve(p,'PEL',27,600,extra=dict(second=True)));checkpoint('rung_PEL_case_'+str(len(items)),status=items[-1]['z']['status'])
    rows=seal_grade(items,'rung_PEL_pilots');assert not [e for i in items for e in audit(i)]
    out=dict(PEL_pilots=sum(r['pass'] for r in rows),PEL_fresh=0,PO_pilots=0,rows=rows,diagnostics=not all(r['pass'] for r in rows),fresh_started=False)
    oracle=[]
    for p in pp:
        clock('oracle_pilot_case_before',id=p['id']);oracle.append(solve(p,'PO',27,600,extra=dict(second=True)));checkpoint('rung_PO_case_'+str(len(oracle)),status=oracle[-1]['z']['status'])
    ors=seal_grade(oracle,'rung_PO_pilots');assert not [e for i in oracle for e in audit(i)];out['rows']+=ors;out['PO_pilots']=sum(r['pass'] for r in ors)
    write(D/'RUNG.json',out)
    if all(r['pass'] for r in rows):
        freshp=[fresh('rungfresh'+str(i),874410000+i,i) for i in range(4)];items=[]
        for p in freshp:items.append(solve(p,'PEL',27,600,extra=dict(second=True)));checkpoint('rung_fresh_case_'+str(len(items)),status=items[-1]['z']['status'])
        for kind in ('A','B'):items.append(solve(make_null(freshp[0],kind),'PEL',27,600,extra=dict(second=True)))
        fr=seal_grade(items,'rung_fresh');assert not [e for i in items for e in audit(i)];out.update(fresh_started=True,PEL_fresh=sum(r['pass'] for r in fr),rows=out['rows']+fr);write(D/'RUNG.json',out)
    checkpoint('rung_complete',PEL_pilots=out['PEL_pilots'],PO_pilots=out['PO_pilots'],fresh_started=out['fresh_started'])
if __name__=='__main__':globals()[sys.argv[1]]()
