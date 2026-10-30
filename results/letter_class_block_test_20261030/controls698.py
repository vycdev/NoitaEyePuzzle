from common698 import *
from stats698 import *
from check698 import enumerate_x,certify,passage_certificate,literal_mi
from final698 import finalize,interval
import random,copy,itertools
from collections import Counter

def fixture_rows(hit_fraction=1.):
    rows=[]
    for b in range(256):
        for arm in ('DP24','K0','R_6_3','DP24_NULL'):
            value=10. if arm=='DP24' and b//2<int(128*hit_fraction) else 0.
            rows.append(dict(block=b,fold=(b//2)%2,id=arm,language='en' if b%2==0 else 'fi',J5=True,x=dict(lower=int(value),upper=int(value),exact=True),q=dict(restricted=dict(value=value/10),unrestricted=dict(value=value/10)),ari_x=None,ari_q=None,only_true=None))
    return rows

def run():
    clock('stage2_before'); receipts={}
    # Hand-enumerated bridge: the two disjoint triples score 10+9=19;
    # adding the bridge forms a component of six, exceeding either block.
    H=[dict(arrows=[[0,1],[1,2]],length=10,strength=2),dict(arrows=[[3,4],[4,5]],length=9,strength=2),dict(arrows=[[2,3]],length=8,strength=1)]
    oracle,winners=enumerate_x(H,(3,3));assert oracle==19
    x=solve_x(H,6,(3,3),cap=3,det=1);assert x['exact'] and x['lower']==19 and set(x['selected'])=={0,1}
    a=[0,1]*5+[3,4]*4+[3]+[2]*8;b=[1,2]*5+[4,5]*4+[4]+[3]*8
    HH=copy.deepcopy(H)
    for h,start in zip(HH,(0,10,19)):h.update(i=0,j=1,start=start,end=start+h['length'],other_start=start,other_end=start+h['length'])
    certify([a,b],HH,x,(3,3))
    caught=[]
    for label,corrupt,sizes in [('wrong_block_size',x,(2,4)),('mis_scored_bridge',dict(x,selected=[0,1,2],lower=27,upper=27),(3,3))]:
        try:certify([a,b],HH,corrupt,sizes)
        except AssertionError:caught.append(label)
        else:raise AssertionError('missed '+label)
    # Exhaustive, independent oracle on 40 tiny random passage sets.
    rng=random.Random(698000701)
    for z in range(40):
        h=[dict(arrows=[rng.sample(range(6),2) for _ in range(1+rng.randrange(2))],length=rng.randrange(1,12),strength=1) for _ in range(5)]
        expected,_=enumerate_x(h,(3,3));actual=solve_x(h,6,(3,3),cap=3,det=1)
        assert actual['exact'] and actual['lower']==expected
    receipts['X']=dict(known_bridge_expected=19,actual=x,exhaustive_cases=40,caught_faults=caught)
    p=[0]*24+[1]*24+[2]*24+[3]*11
    # Independent iid draw and direct tally; population MI is zero, finite MI
    # is not asserted zero. An Euler word contains all 16 ordered class pairs
    # once, giving the separate hand-derived finite-sample zero fixture.
    classes=[rng.randrange(4) for _ in range(4097)];pool=[[i for i,c in enumerate(p) if c==j] for j in range(4)]
    iid=[[rng.choice(pool[c]) for c in classes]]
    expected=literal_mi(iid,p);assert abs(mutual_information(adjacency(iid),p)-expected)<1e-12
    edges={i:list(range(4)) for i in range(4)};stack=[0];word=[]
    while stack:
        v=stack[-1]
        if edges[v]:stack.append(edges[v].pop())
        else:word.append(stack.pop())
    seq=[pool[c][0] for c in reversed(word)];assert len(seq)==17 and abs(literal_mi([seq],p))<1e-12
    cross=[[0,24],[24,0]];correct=literal_mi(cross,p);wrong=literal_mi([sum(cross,[])],p)
    assert correct==1. and abs(wrong-.2516291673878229)<1e-12
    assert sum(map(sum,adjacency(cross)))==2 and sum(map(sum,adjacency([sum(cross,[])])))==3
    receipts['MI']=dict(iid_known_partition=expected,balanced_iid_transition_fixture=0.,within_body_expected=1.,cross_body_fault_value=wrong,cross_body_fault_caught=True)
    # Q components are forced to the known blocks; every permutation of equal
    # sized blocks gives the same MI. Independent literal check certifies it.
    force=[dict(arrows=[[pool[j][0],v] for v in pool[j]],length=1) for j in range(4)]
    xx=dict(partition=p,selected=list(range(4)),exact=True)
    qq=q_search(iid,force,xx);qq2=q_search(iid,force,xx);assert qq==qq2
    for name in ('restricted','unrestricted'):
        z=qq[name];assert sorted(Counter(z['partition']).values())==[11,24,24,24]
        assert abs(literal_mi(iid,z['partition'])-z['value'])<1e-10
    passage_certificate(force,range(4),qq['restricted']['partition'],SIZES)
    assert abs(qq['restricted']['value']-expected)<1e-10
    receipts['Q']=dict(deterministic=True,independent_MI=True,known_partition_expected=expected,restricted=qq['restricted']['value'],unrestricted=qq['unrestricted']['value'])
    fixtures=[]
    cases=[('FAILED_CONTROL',fixture_rows(),dict(failed=True,lemma=False)),('LEMMA_FAILS',fixture_rows(),dict(lemma=False)),('BLOCK_TEST_POWERED',fixture_rows(),{}),('BLOCK_TEST_PARTIAL',fixture_rows(.5),{}),('STATISTIC_WEAK',fixture_rows(0),{}),('STATISTIC_WEAK',fixture_rows(),dict(power=False))]
    for i,(expected,rows,flags) in enumerate(cases):
        dst=G/f'finalizer_fixture_{i}';r=finalize(rows,dst,**flags);assert r['verdict']==expected,(expected,r['verdict'])
        assert '<table>' in (dst/'REPORT.html').read_text()
        fixtures.append(dict(expected=expected,actual=r['verdict'],json=sha(dst/'REPORT.json'),markdown=sha(dst/'REPORT.md'),html=sha(dst/'REPORT.html')))
    receipts['finalizer']=dict(fixtures=fixtures,row_order=['DP24','K0','R_6_3','DP24_NULL'],all_branches=True,real_writer_and_renderer=True)
    save(P/'CONTROLS.json',dict(status='PASS',logic_repairs=1 if (P/'CONTROL_REPAIR.json').exists() else 0,formatting_repairs=0,receipts=receipts))
    clock('stage2_controls_checkpoint')

if __name__=='__main__':
    try:run()
    except Exception as e:
        import traceback
        save(P/'CONTROL_FAILURE_1.json',dict(error=repr(e),traceback=traceback.format_exc(),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
        raise
