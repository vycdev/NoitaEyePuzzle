print('800_CONTROLS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common800 import *
import copy
from literal800 import native_word,initial,proposal,valid
from symbolic800 import geometry,classify
from consumer800 import parse,inclusion,compose,render,parse_rendered,finalize,STATS
from validator800 import validate
entry('consumer_controls')
F=dict(S=list(range(6)),read=[0,1],WF=[0,1,2],WN=[3,4,5])
def hand(sets,L=4):
    w=(8*L).bit_length()-1;B,d,g,L,k=geometry(w,5)
    def tr(lo,hi):
        z=dict(lo=lo,hi=hi,labels=['A' if lo in a else 'R' for a in sets])
        if hi-lo>1:
            mid=(lo+hi)//2;z['children']=[tr(lo,mid),tr(mid,hi)]
        return z
    q=dict(schema='phase800-v1',w=w,c=5,B=B,stride=d,classes=g,L=L,phase_multiplier=k,frame=F,roots=[tr(0,L) for _ in range(g)],native=False,claim='seeded_internal_state',prior='uniform_internal_state')
    truth=[[[j in a for j in range(L)] for a in sets] for _ in range(g)]
    return q,truth
def route(name,sets,C,expected,L=4):
    q,truth=hand(sets,L);p=G/'controls'/name;p.mkdir(parents=True)
    write(p/'certificate.json',q);q=parse((p/'certificate.json').read_text());inclusion(q,truth)
    result=compose(q,C);assert result['counts']==expected,(name,result['counts'],expected)
    text=render(name,result,finalize(dict(native_nonvacuous=False)))
    (p/'report.md').write_text(text);parsed=parse_rendered((p/'report.md').read_text());write(p/'parsed.json',parsed)
    independently=validate(q,result,(p/'report.md').read_text(),truth)
    write(p/'result.json',result)
    return dict(name=name,cap=C,counts=result['counts'],validation=independently),q,truth,result,text
rows=[]
def add(name,sets,C,s,f,L=4):
    z=route(name,sets,C,dict(success=s*8,fail=f*8,unknown=0),L);rows.append(z[0]);return z
add('zero',[set(),set()],3,0,4)
add('full',[set(range(4)),set(range(4))],3,4,0)
add('singleton',[{0},{1}],1,1,3)
add('rare_escape',[{3},{0}],4,4,0)
add('repeated_stride_class',[{0},{0}],4,4,0)
add('cap_wraparound',[{0},{1}],7,4,0)
disjoint=add('correlated_disjoint',[{0,2},{1,3}],1,2,2)
repeated=add('correlated_repeated',[{0,2},{0,2}],1,0,4)
assert disjoint[3]['counts']['success']!=8 # iid product would be8 of32
assert repeated[3]['counts']['success']!=8
rows.append(dict(name='same_marginals_different_joint',marginal_numerators=[2,2],denominator=4,disjoint_success=16,repeated_success=0,iid_wrong=8))
# Unknown partial certificates still certify coverage and never fill gaps with0.
partial=copy.deepcopy(disjoint[1]);partial['roots'][0]['children'][0]['children'][0]['labels'][0]='?'
partial=parse(canonical(partial));inclusion(partial,disjoint[2]);res=compose(partial,1)
validate(partial,res,render('partial',res,'FINITE_ONLY'),disjoint[2]);assert res['counts']['unknown']==1
rows.append(dict(name='partial_unknown',counts=res['counts']))
mutants=[]
def rejects(name,fn):
    try:fn()
    except (AssertionError,ValueError,KeyError):mutants.append(name);return
    raise AssertionError(('MUTANT_SURVIVED',name))
q,truth=hand([{0},{1}]);false=copy.deepcopy(q);false['roots'][0]['children'][1]['children'][0]['labels'][0]='A'
rejects('false_lower_set',lambda:inclusion(parse(canonical(false)),truth))
false=copy.deepcopy(q);false['roots'][0]['children'][0]['children'][0]['labels'][0]='R'
rejects('false_upper_set',lambda:inclusion(parse(canonical(false)),truth))
false=copy.deepcopy(q);false['claim']='iid_reference';rejects('iid_to_seeded_label',lambda:parse(canonical(false)))
false=copy.deepcopy(q);false['prior']='independent_letter_streams';rejects('iid_prior_promotion',lambda:parse(canonical(false)))
false=copy.deepcopy(q);false['roots'][0]['children'][0]['hi']=3;rejects('coverage_gap_overlap',lambda:parse(canonical(false)))
false=copy.deepcopy(q);false['stride']+=1;rejects('wrong_stride',lambda:parse(canonical(false)))
for name,Fbad in [('empty_pool',dict(F,WN=[])),('singleton_pool',dict(F,WN=[3])),('overlapping_pools',dict(F,WN=[2,3])),('out_of_domain_pool',dict(F,WN=[3,6]))]:
    rejects(name,lambda Fbad=Fbad:valid(Fbad));rejects(name+'_symbolic',lambda Fbad=Fbad:classify(0,0,1,5,Fbad))
# A reset after each rejection never reaches the singleton at phase1.
q,truth=hand([{1},{2}]);result=compose(parse(canonical(q)),2)
assert any(z['lo']==0 and z['out']=='success' for z in result['transfers'])
def resetting_result(q,truth,C):
    trs=[];counts=dict(success=0,fail=0,unknown=0)
    for r in range(q['classes']):
        for j in range(q['L']):
            cur=j;bad=None
            for a in range(len(q['frame']['read'])):
                letter_start=cur
                for _ in range(C):
                    cur=letter_start;hit=truth[r][a][cur];cur=(cur+1)%q['L']
                    if hit:break
                else:bad=a;break
            out='success' if bad is None else 'fail';counts[out]+=1
            trs.append(dict(r=r,lo=j,hi=j+1,kind='const',value=cur,out=out,failed_letter=bad))
    return dict(cap=C,counts=counts,lower_num=counts['success'],upper_num=q['B']-counts['fail'],denominator=q['B'],transfers=trs)
reset=resetting_result(q,truth,2)
assert reset['counts']!=result['counts']
rejects('rejection_resets_state',lambda:validate(q,reset,render('reset',reset,'FINITE_ONLY'),truth))
# Fixed single physical proposal, not a state sweep or seed campaign.
end,_,_=proposal(0,5,F);assert end==24*5%32
for alignment in (23,25):
    wrong,_,_=proposal(0,5,F,alignment)
    assert wrong!=end;mutants.append('wrong_'+str(alignment)+'_word_alignment')
# Literal rare physical escape with8 actual legal swaps; no self-swap padding.
T=list(range(6));pairs=[(0,3),(0,2)]+[(4,5),(4,5)]*3
for x,y in pairs:assert x!=y;T[x],T[y]=T[y],T[x]
assert T.index(0)==3 and len(pairs)==8
rows.append(dict(name='physical_rare_escape',pairs=pairs,endpoint=3))
zero=dict(S=list(range(6)),read=[0,1],WF=[2,3],WN=[4,5])
full=dict(S=[2,3,0,1,4,5],read=[0,1],WF=[0,1],WN=[4,5])
assert proposal(0,5,zero)[1]==[False,False] and proposal(0,5,full)[1]==[True,True]
states=[0,1,2147483647,2147483648,4294967295,1831565813];trials=[0,1,-1,2147483647]
out,_=node(D/'NATIVE_SEMANTICS.cjs',stdin=canonical(dict(states=states,trials=trials)))
native=__import__('json').loads(out)
assert native['steps']==[list(native_word(s)) for s in states]
assert native['initial']==[initial(t) for t in trials] and native['cross_boundary']==[True,False]
rows.append(dict(name='native_arithmetic_only',fixed_word_controls=len(states),fixed_hash_controls=len(trials),proposal_queries=0))
for i,label in enumerate(['FAILED_CONTROL','CONTROL_ORDER_MISSED','INPUT_LIMITED/INCOMPLETE','INSTRUMENT_WEAK/PILOT_TOO_SLOW','CORRELATED_BOUND','FINITE_ONLY']):
    flags=[dict(failed_control=True,late_control=True),dict(late_control=True,inputs_complete=False),dict(inputs_complete=False,pilot_pass=False),dict(pilot_pass=False,native_nonvacuous=True),dict(native_nonvacuous=True),dict()][i]
    assert finalize(flags)==label
    text=render(label,disjoint[3],label);assert parse_rendered(text)['Label']==label
    validate(disjoint[1],disjoint[3],text,disjoint[2])
rejects('rendered_number_mutant',lambda:validate(disjoint[1],disjoint[3],disjoint[4].replace('Success: 16','Success: 17'),disjoint[2]))
bad=copy.deepcopy(disjoint[3]);bad['transfers'][0]['value']=(bad['transfers'][0]['value']+1)%4
rejects('carried_state_mutant',lambda:validate(disjoint[1],bad,render('bad',bad,'FINITE_ONLY'),disjoint[2]))
write(D/'CONTROLS.json',dict(passed=True,rows=rows,mutants_rejected=mutants,labels_rehearsed=6,required_late_controls=0,all_consumer_stages_before_enumeration=True,stats=STATS))
checkpoint('consumer_controls_complete',fixtures=len(rows),mutants=len(mutants),required_late_controls=0)
seal()
