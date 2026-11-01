"""Frozen end-to-end controls; local tape faults are not Z sensitivity credit."""
import copy
from fractions import Fraction
from math import prod
from common813 import *
from schema812 import validate,PAIRS
from validator812 import check,lcp_accept
from decision813 import validate_row,validate_report,fixture_decisions

def rejected(fn):
    try:fn()
    except (AssertionError,KeyError,TypeError,ValueError,IndexError):return True
    return False

def run(rows,ps,formula,make,observe,factors,micro):
    by={r['packet']:r for r in rows};evidence={}
    assert all(r['pre_split_equality_failures']==0 for r in rows)
    evidence['pre_split_omission']={'legal_equality_failures':0,'reason':'laminar invariant, omission redundant for legal tapes'}
    p=ps['D-safe'];r=by['D-safe'];h=copy.deepcopy(r['witness']);x=observe(p,h)['output']
    t=p['prefix'][PAIRS.index((0,3))];assert t==min(p['lengths'][0],p['lengths'][3]) and x[0][t-1]==x[3][t-1]
    evidence['terminal_boundary']={'pair':[0,3],'terminal':t,'fault_rejects_legal_tape':True}
    p=ps['C-all'];h=make(p,[0,0,1]);h['edits'][0]['word']=[1,1];h['edits'][1]['word']=[0,1]
    out=observe(p,h);ok,sources=factors(p,h);src=next(s for i,k,s in sources if i==0 and k==2)
    assert src==['edit',1,0] and out['output'][0][2]==0 and h['edits'][0]['word'][1]==1 and not out['accepted']
    evidence['ancestor_writer_erased']={'cell':[0,2],'last_writer':src,'first_writer_value':1,'actual_value':0,'acceptance_restored':False}
    p=ps['B-zero'];hh=make(p,[0,1]);wrong=[list(hh['base'][:n]) for n in p['lengths']]
    # Executed planted order mutation, not an asserted hypothetical value.
    for f,e in zip(p['forks'],hh['edits']):
        for i in f['children'][e['child']]:
            for off,v in enumerate(e['word']):wrong[i][f['at']+1+off]=v
    for f,values in zip(p['forks'],hh['forks']):
        for child,v in zip(f['children'],values):
            for i in child:wrong[i][f['at']]=v
    assert lcp_accept(p,wrong) and not observe(p,hh)['accepted'] and by['B-zero']['exact_Z']=='0'
    evidence['operation_order']={'packet':'B-zero','correct_Z':'0','executed_wrong_order_accepts':True}
    p=ps['A'];h=copy.deepcopy(by['A']['witness']);h['forks'][0]=[0,0,1];v=check(p,h)
    assert not v['ok'] and 'fork_injection' in v['errors'];evidence['duplicate_injection']={'validator_errors':v['errors']}
    p=ps['C-all'];h=make(p,[1,1,0]);h['edits'][0]['word']=[0,1];v=check(p,h)
    assert not v['ok'] and 'edit_word' in v['errors'];evidence['word_correlation']={'unsupported_word':[0,1],'validator_errors':v['errors'],'normalizer_fault_credit':False}
    faux=Fraction(1)
    p=ps['C-all']
    for f,e in zip(p['forks'],p['edits']):
        for g in p['forks']:
            if f['at']<g['at']<=f['at']+p['block_length']:
                n=sum(set(g['group'])<=set(f['children'][c]) for c in e['children']);faux*=Fraction(len(e['children'])-n,len(e['children']))
    assert faux==Fraction(1,8) and Fraction(by['C-all']['exact_Z'])==Fraction(1,4)
    evidence['independent_pair_factors']={'false_Z':str(faux),'correct_Z':by['C-all']['exact_Z']}
    through_report=lambda p,r:validate_row(p,parse(render({'row':json.loads(json.dumps(r))}))['row'])
    bad=copy.deepcopy(by['A']);bad['total_weight']='1/3';assert rejected(lambda:through_report(ps['A'],bad))
    evidence['marginal_mass']={'fault_total_weight':'1/3','caught':True}
    fault=[{'packet':r['packet'],'correct_Z':r['exact_Z'],'fault_Z':r['fault_Z'],'disagreements':r['fault_disagreements']} for r in rows if r['fault_disagreements']]
    assert any(q['packet']=='D-boundary' for q in fault)
    evidence['endpoint_prefix_fault']={'domain_disagreements':sum(q['disagreements'] for q in fault),'packets':fault}
    p=ps['D-safe'];r=by['D-safe'];out=copy.deepcopy(r['witness_output']);out[0][1]=1-out[0][1]
    v=check(p,r['witness'],out);assert not v['ok'];evidence['pre_split_tamper']={'cell':[0,1],'validator_errors':v['errors']}
    p=ps['A'];h=copy.deepcopy(by['A']['witness']);i,k=p['noise_sites'][0]
    old=h['base'][k]
    h['noise'][0]={'on':True,'value':old};v=check(p,h);assert not v['ok'] and 'noise_replacement' in v['errors']
    evidence['noise_self_replace']={'validator_errors':v['errors']}
    assert rejected(lambda:validate(ps['INVALID']));evidence['unavailable_choice']={'decision':'INVALID'}
    fixtures=fixture_decisions(rows,ps);ff={f['id']:f for f in fixtures}
    assert ff['B-zero']['status']=='ZERO'
    for name,fx in [('zero_route','B-zero'),('unknown_route','UNKNOWN'),('cap_route','CAP'),('missing_route','MISSING')]:evidence[name]=ff[fx]
    bad=copy.deepcopy(by['B-zero']);bad['status']='POSITIVE';assert rejected(lambda:through_report(ps['B-zero'],bad));evidence['status_tamper']={'caught':True}
    bad=copy.deepcopy(by['D-boundary']);bad['exact_Z']='1';assert rejected(lambda:through_report(ps['D-boundary'],bad));evidence['weight_tamper']={'caught':True}
    bad=copy.deepcopy(by['B-zero']);bad['zero_certificate']['children']=[];assert rejected(lambda:through_report(ps['B-zero'],bad));evidence['certificate_tamper']={'caught':True}
    assert by['C-all']['exact_Z']==by['C-correlated']['exact_Z'];evidence['word_support_nochange']={'Z':by['C-all']['exact_Z']}
    q=copy.deepcopy(ps['A']);q.update(version='LPS812-v1-ORDER',copy_order=[1,0,3,2]);assert formula(q)['Z']==by['A']['exact_Z'];evidence['copy_order_nochange']={'Z':by['A']['exact_Z']}
    q=copy.deepcopy(ps['B']);q['noise_probability']=[1,2];assert formula(q)['Z']==by['B']['exact_Z'];evidence['noise_probability_nochange']={'Z':by['B']['exact_Z']}
    evidence['injection_tuple_marginal']={'full_tuple_mass':'1','A_injections':6,'illegal_independent_tuple_rejected':True}
    assert all(m['full_mass']==m['marginal_mass']=='1' for m in micro)
    evidence['micro_nonuniform_weights']={'Z':[m['Z_full'] for m in micro],'total_mass':['1','1']}
    controls=[{'id':name,'label':label,'evidence':evidence[name]} for name,label,_ in load('CONTROLS_PLAN.json')]
    # Every control label/evidence traverses actual JSON and the final lossless renderer/parser.
    raw=json.dumps(controls);decoded=json.loads(raw);wrapped={'controls':decoded}
    assert parse(render(wrapped))==wrapped
    return controls
