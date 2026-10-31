print('784_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter784 import *
from decision784 import *
import copy
def fixture(kind):
    with (OLD/'main/rows.jsonl').open() as f:
        template=next(json.loads(l) for l in f if json.loads(l)['CMm5'])
    rows=[];cells=QS+REFS+[q+'_NULL' for q in QS]
    for a in cells:
        for i in range(64):
            r=copy.deepcopy(template);r.update(id=a,trial=784010000+i,index=i,stage='fixture',language='en' if i%2==0 else 'fi',book=1400 if i%2==0 else 11940,slip_q=int(a[1]) if a.startswith('Q') else None)
            positive=a in QS and i<16
            if kind in ['Q6_HOLDS','DIAL_TRADE'] and a=='R63_SB3L':positive=i<16
            if kind in ['Q6_FADES','DIAL_MIXED'] and a=='K0_F1L':positive=i<16
            bins=[4,11,17,34,17] if positive else [2,2,10,16,17]
            if a=='R63_SB3L' and positive:bins=[4,11,30,21,17]
            if kind=='DIAL_TRADE' and a=='R63_SB3L':bins=[4,11,17,34,17]
            lag=[]
            for n,k in zip([4,4,8,16,32],bins):lag += [k//n+int(j<k%n) for j in range(n)]
            sizes=[2]*41+[3]*17+[4]*35+[5]*18
            r.update(component_sizes=sizes,R=363,J=111,M=12,M_graph=252,merged_windows=12,largest=5,n5=18,class_histogram={'2':41,'3':17,'4':35,'5':18},histogram_distance=0,closures_m=7,passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,lag=lag,bins=bins,event_bins=bins,rank_bins=bins,S2=sum(bins[:4]),E8=sum(bins[:2])/sum(bins[:4]))
            if kind=='DIAL_TRADE' and a=='R63_SB3L' and not positive:r['R']=400;r['component_sizes']=[2]*200;r['J']=200;r['M_graph']=200;r['class_histogram']={'2':200}
            gc=[10]*11
            if kind=='DIAL_NO_OMEGA':gc=[20 if j%2==0 else 1 for j in range(11)]
            else:gc=[(10 if i%2==0 else 14) if j%2==0 else (14 if i%2==0 else 10) for j in range(11)]
            r.update(gap_counts=gc,gaps64=gc+[1]*52,gaps_total64=sum(gc)+52,Omega=sum(gc[1::2])/sum(gc))
            r=RED.regate(r);r['packet_hash']=digest([a,i,'fixture']);r['role_seal']=digest([r['trial'],a,'fixture',r['packet_hash']])
            if a.endswith('_NULL'):r['parent_hash']=digest([a[:-5],i,'fixture'])
            rows.append(r)
    return rows,{a:64 for a in cells}
base_state=dict(controls_done=True,failed_control=False,complete=True,rebuild_fault=False,instrument=True,power_A=True,power_B=True,built={q:True for q in QS},logic_repairs=0,no_value_repairs=0,formatting_repairs=0,cohort_started=False,source_failures=0,no_value_failures=0)
def rehearse():
    cases=[]
    for part,labels in [('A',ALABELS),('B',BLABELS)]:
        for lab in labels:
            rs,counts=fixture(lab);s=copy.deepcopy(base_state)
            if lab=='FAILED_CONTROL':s['failed_control']=True
            if lab=='INCOMPLETE':s['complete']=False
            if lab=='REBUILD_FAULT':s['rebuild_fault']=True
            if lab=='INSTRUMENT_WEAK':s['instrument']=False
            if lab=='UNPOWERED':s['power_'+part]=False
            if lab=='DIAL_KEEPS':
                # Candidate loses only its R63 corner comparison.
                rs,counts=fixture('Q6_HOLDS')
            if lab=='Q6_BEATS':rs,counts=fixture('DIAL_CANDIDATE')
            name=part+'_'+lab;p=G/'fixtures'/(name+'.json');write(p,rs)
            restored=read(p);seal(s);actual=finalizer(restored,counts,'fixture');render=renderer(primitive(restored),actual)
            assert actual[part]==lab,(part,lab,actual)
            assert json.loads(render)['labels']==actual
            cases.append(dict(part=part,label=lab,actual=actual,row_hash=digest(restored),counts=counts))
    # 1.5% source rejection is not incompleteness: no-value rule is separate.
    s=copy.deepcopy(base_state);s.update(source_failure_fraction=.015,no_value_failure_fraction=0)
    rs,counts=fixture('DIAL_CANDIDATE');seal(s);assert finalizer(rs,counts,'fixture')['A']=='Q6_BEATS'
    write(D/'FINALIZER_REHEARSAL.json',{'utc':utc(),'fixtures':cases,'serialized_rows':True,'real_finalizer_renderer_validation_adapter':True,'source_1p5_percent_not_incomplete':True,'row_order':'cell order Q6,Q5,Q4,Q3,Q2,K0,R63,Q6_NULL..Q2_NULL; ascending trial'})
    wrong=[]
    mutations={
      'q varying by alphabet':lambda r:r.update(slip_q=5),
      'q outside menu':lambda r:r.update(slip_q=7),
      'null matched to another q':lambda r:r.update(parent_hash='wrong'),
      'legacy graph rank as M':lambda r:r.update(M=r['M_graph']),
      'n5 by class size at most five':lambda r:r.update(n5=len(r['component_sizes'])),
      'S2 band exclusive at45':lambda r:r['gates'].update(S2_band=False),
      'Omega swapped odd/even':lambda r:r.update(Omega=1-r['Omega']),
      'Omega off-by-one':lambda r:r.update(Omega=sum(r['gap_counts'][::2])/sum(r['gap_counts'])),
      'event bins for LATE5':lambda r:r.update(bins=[0]*5),
      'pilot pooled into main':lambda r:r.update(stage='pilot'),
      '780 pooled into main':lambda r:r.update(trial=780200000)}
    for name,mut in mutations.items():
        rr=copy.deepcopy(rs);target=next(r for r in rr if r['id']=='Q6_NULL') if 'null matched' in name else rr[0];mut(target)
        try:validate(rr,counts,'fixture');rejected=False
        except (AssertionError,KeyError):rejected=True
        if name=='780 pooled into main':
            try:validate(rr,counts,'main');rejected=False
            except AssertionError:rejected=True
        assert rejected,name;wrong.append({'consumer':name,'rejected':True})
    for name,change in [('pairing across trials',lambda rr:rr[0].update(book=-1)),('dropped trial kept one cell',lambda rr:rr.pop(0))]:
        rr=copy.deepcopy(rs);change(rr)
        try:
            if name.startswith('pairing'):paired(rr,'Q6','K0_F1L','CMm5')
            else:validate(rr,counts,'fixture')
            raise RuntimeError('consumer accepted')
        except AssertionError:wrong.append({'consumer':name,'rejected':True})
    # Actual wrong decision consumers, distinguished by fixed boundary witnesses.
    z=primitive(rs);s=copy.deepcopy(base_state)
    for q in z['dials'].values():q.update(K0=.005,R63=.005,null=.005,LATE5_R63=.005)
    assert decisions(z,s)['B']!='DIAL_CANDIDATE';wrong.append({'consumer':'some q at .01 rather than .002','wrong_reads':'DIAL_CANDIDATE','correct':decisions(z,s)['B'],'rejected':True})
    z=primitive(rs)
    for q in z['dials'].values():q.update(null=1.,R63=1.)
    assert decisions(z,s)['B'] not in ['DIAL_KEEPS','DIAL_CANDIDATE'];wrong.append({'consumer':'dial below own null keeps','rejected':True})
    # One-sided placement is visibly different on this real empirical counter.
    xs=[.1,.2,.3,.4];m=mid(xs,.4);assert place(xs,.4)!=m
    wrong.append({'consumer':'one-sided placement','wrong':m,'correct':place(xs,.4),'rejected':True})
    write(D/'FAULTY_CONSUMERS.json',{'utc':utc(),'consumers':wrong,'remaining_plan_faults':'completed by PRECOHORT_VALIDATOR_ADAPTER before seal'})
    seal(base_state)
    checkpoint('finalizer_rehearsal',labels=len(cases),faults=len(wrong))
if __name__=='__main__':rehearse()
