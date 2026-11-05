from rt1052_common import *
from rt1052_sources import builder,target_lcp,lcp
from rt1052_physical import encrypt,accept,decode_legal
from rt1052_run import call,grade
from rt1052_stage0 import audit
from rt1052_nulls import make_null
from rt1052_delta import audit_delta
from concurrent.futures import ThreadPoolExecutor
def freeze():
    clock('stage3_freeze');res=read(R/'RESERVATIONS1052.json')
    assert res['status']=='SOURCES_SELECTED_BEFORE_PLANTS'and res.get('version')==2
    assert not({b['book']for b in res['books']}&set(res['retired_used_ids']))
    write(R/'FRESH_FREEZE1052.json',dict(status='FROZEN_BEFORE_PLANTS',version=2,construction_repair=pin(R/'CONSTRUCTION_REPAIR1052.json'),books=res['books'],source_builder=pin(ROOT/'scripts/gp1040_plants.py'),relocation=pin(ROOT/'scripts/rt1052_sources.py'),source_law='Corrected1040 natural sentence/clause starts; all36exact opening forks; at most1disclosed word-boundary join per body; no copied34passages imposed, no random letter edits. Four disjoint audited books per language, pooled across its4cases. English pool also serves4additional root-only cases.',shape=OPEN,alphabets=[27,30],positive_count=8,negative_count=8,root_additional_count=4,caps=dict(new_positive=300,P1_positive=300,new_negative=60,P1_negative=60,P1_shares=[1,4]),seeds=dict(source='1052310000+100*language_index+i',key='1052410000+100*language_index+i',null='1052510000+100*language_index+i',search='1052610000+100*language_index+i',root_extra_source='1052710000+i',root_extra_key='1052810000+i'),negatives='One1040structuralnull per positive;959/947/759 law preserves histograms,36forks, fixed opening borders, every discovered isomorph block, no doubles and exact E1/W1 mask; require>=30changed positions and10percent free changes. One seed percase, no redraw;151originalcribletters,60seconds.',success='exactplaintext and owner>=98percent+constructiveequivalence+all9reencryptions reported separately; all32main outputs sealed before any evaluation answer is read; first emitted key only.',verdicts=dict(ANNEAL_REPLICATES='new exact>=3of4EN and>=2of4FI, all8new negatives emit no key',ANNEAL_PARTIAL='otherwise at least1new exact fresh success independently missed by the1023LDS algorithm in a240second diagnostic',ANNEAL_FAILS='otherwise',LEAK='audit reveals answer information in search or a negative emits answer information; any other negative key separately fails calibration'),LDS_diagnostic='Only if REPLICATES not met and new has exact success: test those successes in A/plant order with unchanged1023independent LDS,240seconds each, stop at first miss; fixed once beforeplants, no search tuning. Missingoriginalbinary is rebuilt as a task-owned copy. MainP1freshgrade unaffected.',root_rule='true root top5percent in>=4of8English naturalfork plants ANDmean saving>=3bits; same729root domain, no roots dropped.',no_eye_run=True,no_1051_data=True,implementation={str(p):sha(p)for p in [G/'anneal',ROOT/'scripts/rt1052_anneal.cpp',ROOT/'scripts/rt1052_run.py',ROOT/'scripts/rt1052_physical.py',ROOT/'scripts/rt1052_nulls.py',ROOT/'scripts/rt1052_fresh.py']}))
def build():
    clock('stage3_before_plant_refresh');f=read(R/'FRESH_FREEZE1052.json');inv=audit_delta()
    chosen={b['book']for b in f['books']};collisions=chosen&set(inv['ids']);assert not collisions,('new reservation collision',collisions)
    # origin/main was fetched above. Pin only the pushed1051reservation, no results.
    rel='results/a4_short_naming_1051_20261105/RESERVATIONS1051.json';raw=subprocess.check_output(['git','show','origin/main:'+rel]);write(G/'reservation1051_preplant.json',json.loads(raw))
    write(R/'FRESHNESS_PREPLANT1052.json',dict(audit=pin(G/'freshness_DELTA_V2.json'),selected_ids=sorted(chosen),collisions=[],reservation1051_sha256=hashlib.sha256(raw).hexdigest(),reservation1051_head=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),no_1051_results_read=True))
    choose=builder()['choose_text'];cases=[];extra=[]
    for a in [27,30]:
        books=[b for b in f['books']if b['A']==a];li=int(a==30)
        for i in range(4):
            srcseed=1052310000+100*li+i;text,source=choose(books,a,srcseed);assert text is not None,('public pool lacks required naturalfork',a,source)
            rng=random.Random(1052410000+100*li+i);w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(83));rng.shuffle(q);ct=encrypt(w,q,text,a)
            assert all(lcp(ct[j],ct[k])==target_lcp(j,k)for j,k in itertools.combinations(range(9),2))
            cr=[row[:n]for row,n in zip(text,OPEN)]
            try:
                child,certificate=make_null(ct,1052510000+100*li+i);negative_crib=cr;negative_kind='structural_null'
            except AssertionError as error:
                # Only a declared bounded-construction cap can use the frozen
                # wrong-crib alternative. A wrong certificate is a hard stop.
                if not(error.args and isinstance(error.args[0],tuple)and error.args[0][0]=='bounded null construction'):raise
                child=ct;negative_crib=[row[:]for row in cr];negative_crib[0][0]=(negative_crib[0][0]+1)%a
                certificate=dict(status='RESET_CONFLICT_WRONG_CRIB',bounded_null_error=str(error),no_positive_redraw=True,one_declared_letter_change=True);negative_kind='reset_conflict_wrong_crib'
            p=base(ct,cr,a,1052610000+100*li+i);neg=base(child,negative_crib,a,1052610000+100*li+i,60)
            name=f'fresh_v2_A{a}_p{i}';ip=G/f'inputs/{name}.json';np=G/f'inputs/{name}_null.json';ap=G/f'answers/{name}.json'
            write(ip,p);write(np,neg);write(ap,dict(w=w,q=q,text=text,source=source));write(G/f'inputs/{name}_null_certificate.json',certificate)
            assert accept(w,q,text,p)
            cases.append(dict(A=a,plant=i,name=name,input=pin(ip),negative=pin(np),negative_kind=negative_kind,answer=pin(ap),source=source,null_certificate=pin(G/f'inputs/{name}_null_certificate.json')))
    books=[b for b in f['books']if b['A']==27]
    for i in range(4):
        text,source=choose(books,27,1052710000+i);assert text is not None
        rng=random.Random(1052810000+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q);ct=encrypt(w,q,text,27)
        ip=G/f'inputs/root_extra_{i}.json';ap=G/f'answers/root_extra_{i}.json';write(ip,dict(n=83,a=27,ct=ct,cr=[[]for _ in ct]));write(ap,dict(w=w,q=q,text=text,source=source))
        extra.append(dict(name=f'root_extra_{i}',input=pin(ip),answer=pin(ap),source=source))
    write(R/'FRESH_INPUT_SEAL1052.json',dict(status='ALL_PLANTS_SEALED_BEFORE_SEARCH',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),cases=cases,root_extra=extra,books=sorted(chosen),fresh_freeze=pin(R/'FRESH_FREEZE1052.json')))
    res=read(R/'RESERVATIONS1052.json');res.update(status='PLANTED_FROZEN_COHORT',used_ids=sorted(chosen|set(res['retired_used_ids'])),plant_count=12,V2_plants=12);write(R/'RESERVATIONS1052.json',res)
    clock('stage3_plants_built',positives=8,structural_nulls=8,root_extra=4)
def portfolio(name,p,cap):
    p=dict(p);p['cap']=cap/5;r1,w1=call(name+'_anneal',p,'P1',2);stages=[r1]
    if w1 or r1['summary']['status']=='EMPTY':return dict(r1,stages=stages),w1
    p['cap']=4*cap/5;r2,w2=call(name+'_lds',p,'P1',1);stages.append(r2)
    result=dict(r2,name=name,wall_seconds=sum(r['wall_seconds']for r in stages),stages=stages,emissions=len(w2))
    if w2:
        w2[0]['seconds_at_emit']=r1['summary']['seconds']+w2[0]['seconds_at_emit']
    return result,w2
def run():
    clock('stage3_fresh_start');f=read(R/'FRESH_FREEZE1052.json');assert all(sha(p)==h for p,h in f['implementation'].items())
    seal=read(R/'FRESH_INPUT_SEAL1052.json');jobs=[(c,kind,e)for c in seal['cases']for kind in ['positive','negative']for e in ['new','P1']]
    def work(j):
        c,kind,e=j;p=read(c['input'if kind=='positive'else'negative']['path']);cap=300 if kind=='positive'else 60
        assert p['q']==[-1]*83 and p['dom']==[list(range(p['a'])),list(range(p['a'])),[0],[0]]
        name=c['name']+'_'+kind+'_'+e
        result,ww=call(name,p,'new')if e=='new'else portfolio(name,p,cap)
        return result,ww,p
    with ThreadPoolExecutor(max_workers=2)as pool:outputs=list(pool.map(work,jobs))
    write(R/'FRESH_OUTPUT_SEAL1052.json',dict(outputs=[r[0]for r in outputs],before_any_evaluator_answer_open=True))
    grades=[]
    for (c,kind,e),(r,ww,p)in zip(jobs,outputs):
        if kind=='positive':r=grade(r,ww,p,read(c['answer']['path']))
        else:r=dict(r,negative_empty=not ww,exact=False,owner_pass=False)
        grades.append(dict(r,engine=e,A=c['A'],plant=c['plant'],kind=kind))
    summary={e:dict(EN_exact=sum(r['exact']for r in grades if r['engine']==e and r['A']==27 and r['kind']=='positive'),FI_exact=sum(r['exact']for r in grades if r['engine']==e and r['A']==30 and r['kind']=='positive'),EN_owner=sum(r['owner_pass']for r in grades if r['engine']==e and r['A']==27 and r['kind']=='positive'),FI_owner=sum(r['owner_pass']for r in grades if r['engine']==e and r['A']==30 and r['kind']=='positive'),negative_emissions=sum(r['emissions']for r in grades if r['engine']==e and r['kind']=='negative'),negative_no_key=sum(r['negative_empty']for r in grades if r['engine']==e and r['kind']=='negative'),negative_exhaustive_empty=sum(r['summary']['status']=='EMPTY'for r in grades if r['engine']==e and r['kind']=='negative'))for e in ['new','P1']}
    write(R/'FRESH1052.json',dict(status='COMPLETE_MAIN_CALLS',rows=grades,summary=summary,verdict='PENDING_LDS_DIAGNOSTIC',second_P1_gate={lang:summary['P1'][lang+'_owner']>=3 and summary['P1']['negative_emissions']==0 for lang in ['EN','FI']}))
    clock('stage3_fresh_main_complete',summary=summary)
if __name__=='__main__':{'freeze':freeze,'build':build,'run':run}[sys.argv[1]]()
