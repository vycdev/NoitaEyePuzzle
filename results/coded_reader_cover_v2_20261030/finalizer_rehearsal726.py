from common726 import *
import analysis726 as A
import copy
BRANCHES=['FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','NO_MECHANISM','NULL_REACHES','UNPOWERED_COHORT','CODED_CANDIDATE','CODED_PARTIAL','MAP_TRADEOFF','NONE']
def fixture(arm,t,lang):
    r=dict(id=arm,trial=t,stage='logical_fixture',language=lang,book={'id':'fixture'},doubles=0,hits={f:True for f in A.C.FLOORS},passage_histogram={},R=363,J=111,M=252,S2=66,E8=.2,b=1,C6=0,code_mean=None,joint=True,group_corner=True,E=True,six_joint=True,run13=False,exact_mask=False,lag_counts=[0]*64,opportunities=[36]*64,first_counts=[0]*64,risk_counts=[36]*64,E_E8=True,run_events=[],coverage=None,early_split=None,construction=None,gap_counts={str(g):0 for g in range(2,13)})
    for s in A.BASE.T.BINS:r['occupancy_'+s]=.02 if s=='1_4' else .06
    return r
def main():
    clock('stage2_finalizer_before');cases=[];arm=A.ARMS[0]
    for want in BRANCHES:
        rs=[];status=want if want in BRANCHES[:4]+['UNPOWERED_COHORT'] else None
        for j in range(64):
            lang='en' if j%2==0 else 'fi';t=726900000+j
            a=fixture(arm,t,lang);k=fixture('K0',t,lang);n=fixture(arm+'_NULL',t,lang)
            k.update(group_corner=False,E=False,J=100);n.update(group_corner=False,E=False)
            if want in ('NULL_REACHES','NONE'):a.update(group_corner=False,E=False)
            if want=='NULL_REACHES' and j<2:n.update(group_corner=True,E=False)
            if want=='CODED_PARTIAL':k['J']=120
            if want=='MAP_TRADEOFF' and j>=16:a.update(S2=96,group_corner=False,E=False)
            rs.extend((k,a,n))
        cases.append(dict(expected=want,status=status,rows=rs))
    save('generated/finalizer_cases.json',cases);cases=load(G/'finalizer_cases.json');out=[]
    for case in cases:
        rs=case['rows'];v=A.finalize(rs,[arm],case['status'])
        assert all(v[s][arm]['verdict']==case['expected'] for s in ('all','en','fi')),(case['expected'],v)
        z=A.aggregate(rs);md=A.table(z);vm=A.verdict_md(v)
        assert case['expected'] in vm and '|all|' in md
        name='generated/finalizer_'+case['expected'];save(name+'.json',v);(D/(name+'.md')).write_text(md+vm)
        out.append(dict(branch=case['expected'],verdict=pin(D/(name+'.json')),render=pin(D/(name+'.md'))))
    save('FINALIZER_REHEARSAL.json',dict(status='PASS',frozen_order=BRANCHES,serialized_rows=pin(G/'finalizer_cases.json'),branches=out,scope='Real production aggregate, finalizer and both Markdown renderers on logical serialized fixtures; physical adapters are rehearsed separately.'))
    clock('stage2_finalizer_checkpoint')
if __name__=='__main__':main()
