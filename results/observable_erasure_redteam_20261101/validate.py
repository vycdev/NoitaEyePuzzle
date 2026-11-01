"""Separate serialized consumer; expected science comes from pair-language route."""
import copy,json
from science import canon,summary,render,parse,execute
from oracle import reconstruct,oracle_panel

def validate(obj,decision,report,expected):
    assert parse(report)==decision, 'report mismatch'
    assert obj['status']=='EXACT', 'cap/missing cannot be exact'
    assert obj==expected, 'complete table/reachability/certificate/source mismatch'
    assert decision==summary(expected), 'decision mismatch'
    assert report==render(summary(expected))
    assert decision['cases']==266 and decision['pairs']==2710
    assert decision['states']==573 and decision['reachable_states']==505
    assert sum(c['permutation'] for c in obj['cases'][10:])==64
    for c in obj['cases']:
        m=c['table'];p=c['panels']['universal_reachable'];classes=p['classes']
        # Audit quotient congruence and bijectivity, with all classes explicitly included.
        group={s:i for i,g in enumerate(classes) for s in g}
        assert sorted(group)==c['reachable']
        for a in range(m['alphabet']):
            induced=[]
            for cl in classes:
                image={group[m['T'][s][a]] for s in cl};assert len(image)==1
                assert len({m['E'][s][a] for s in cl})==1
                induced.append(next(iter(image)))
            if c['permutation']:assert sorted(induced)==list(range(len(classes)))
    return True

def check_directory(path,expected):
    obj=json.loads((path/'OBJECT.json').read_text());d=json.loads((path/'DECISION.json').read_text());r=(path/'REPORT.md').read_text()
    validate(obj,d,r,expected)
    return summary(obj)

def rejected(obj,expected,report_override=None,decision_override=None):
    obj=json.loads(canon(obj))
    d=json.loads(canon(summary(obj))) if decision_override is None else decision_override
    report=render(d) if report_override is None else report_override
    try:validate(obj,d,report,expected)
    except (AssertionError,KeyError,ValueError,IndexError,TypeError,StopIteration):return True
    return False

def controls(expected):
    result=[]
    def fault(name,edit):
        o=copy.deepcopy(expected);edit(o)
        assert o!=expected
        assert rejected(o,expected),name
        result.append(dict(name=name,detected=True))
    def named(o,name):return next(c for c in o['cases'] if c['table']['id']==name)
    def row(o):return next(r for r in named(o,'RL22')['panels']['universal_full']['rows'] if r[2] is not None and r[3]=='1')
    fault('truncated_horizon_equivalence',lambda o:row(o).__setitem__(2,None))
    fault('unreachable_witness',lambda o:named(o,'ER')['reachable'].append(4))
    def omit_phase(o):
        # q-only observer equates(q=0,p=0) with(q=0,p=1), although probe0 differs.
        r=next(r for r in named(o,'P')['panels']['universal_full']['rows'] if r[:2]==[0,1])
        assert r[2]=='0';r[2]=None
    fault('omitted_hidden_phase',omit_phase)
    fault('nonbijective_labeled_permutation',lambda o:named(o,'ER').__setitem__('permutation',True))
    fault('omitted_quotient_class',lambda o:named(o,'PC22')['panels']['universal_reachable']['classes'].pop())
    def timing(o):
        m=named(o,'RL22')['table'];m['E']=[[m['E'][m['T'][s][a]][a] for a in range(2)] for s in range(5)]
    fault('wrong_emission_timing',timing)
    fault('grammar_accepts_forbidden_00',lambda o:named(o,'P')['panels']['alt_full']['grammar']['T'][1].__setitem__(0,0))
    fault('empty_language_vacuity',lambda o:named(o,'P')['panels']['alt_full']['grammar'].__setitem__('accept',[]))
    fault('wrong_merger_probe',lambda o:row(o).__setitem__(3,'0'))
    fault('missing_case',lambda o:o['cases'].pop())
    fault('cap_as_exact',lambda o:o['cases'][0]['audit'].__setitem__('status','CAPPED'))
    d=summary(expected);bad=render(d).replace('|RL22|5|','|RL22|6|')
    assert rejected(expected,expected,bad);result.append(dict(name='rendered_count_tampering',detected=True))
    bad=render(d).replace('Decision: REPLICATION_COMPLETE','Decision: COUNTEREXAMPLE')
    assert rejected(expected,expected,bad);result.append(dict(name='report_decision_tampering',detected=True))
    fault('protected_block_shift',lambda o:o['packets'][0].__setitem__('block',[3,7]))
    fault('source_trace_disagreement',lambda o:o['packets'][0].__setitem__('source','11'+o['packets'][0]['source'][2:]))
    fault('reset_trace_disagreement',lambda o:o['packets'][0].__setitem__('reset',1))
    # Actual positive fixture: all states same output, permutation transitions, same residual.
    legal=dict(id='equivalent_physical',law='fixture',states=[0,1],alphabet=2,reset=0,T=[[1,0],[0,1]],E=[[0,0],[0,0]])
    g=dict(start=0,accept=[0],T=[[0,0]])
    p=oracle_panel(legal,[0,1],g)
    assert p['classes']==[[0,1]] and all(r[2:] == [None,None] for r in p['rows'])
    # Reachable duplication of constant-output singleton. Its extra state is observable NO_CHANGE.
    singleton=dict(legal,states=[0],T=[[0,0]],E=[[0,0]])
    for w in ('','0','1','001011','111000'):
        assert execute(legal,0,w)[0]==execute(singleton,0,w)[0]
    assert oracle_panel(singleton,[0],g)['classes']==[[0]]
    result.extend([dict(name='same_output_physical_pair',status='NO_CHANGE'),dict(name='reachable_redundant_duplication',status='NO_CHANGE')])
    # Explicit generic language and delayed-output fixtures, not just edited summary numbers.
    empty=dict(start=0,accept=[],T=[[0,0]])
    delayed=dict(states=[0,1,2],alphabet=2,reset=0,T=[[1,1],[2,2],[2,2]],E=[[0,0],[0,0],[1,1]])
    assert oracle_panel(delayed,[0,1,2],empty)['classes']==[[0,1,2]]
    assert next(r for r in oracle_panel(delayed,[0,1,2],g)['rows'] if r[:2]==[0,1])[2]=='00'
    return dict(rejected=16,no_change=2,rows=result,delayed_probe='00',empty_language_equivalent_pairs=9)

def pilot_faults(expected):
    tested=[]
    for column,value,name in [(2,None,'false_equivalence'),(3,'0','false_merger')]:
        obj=copy.deepcopy(expected);c=obj['cases'][0]
        r=next(r for r in c['panels']['universal_full']['rows'] if r[2] is not None and r[3]=='1')
        before=r.copy();r[column]=value
        assert rejected(obj,expected)
        tested.append(dict(name=name,before=before,after=r,detected_through_final_report=True))
    return tested
