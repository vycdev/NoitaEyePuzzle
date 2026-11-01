"""Declared finite control roster. All semantic/boundary controls call pipeline/C."""
from core import contexts

LAWFUL=['baseline_A','baseline_B','whole_naming','epsilon','zero_unchanged','zero_size','A_equals_N','N1','singleton','cap0']
FAULTS=['illegal_edge','missing_vertex','forged_component','forged_path','forged_endpoint','wrong_inverse',
 'actual_reset','actual_action','actual_order','omitted_row','duplicate_row','all_empty_rows','omit_epsilon','omit_unchanged',
 'false_witness','false_verdict','false_summary','false_completion','false_metadata','missing_candidate','duplicate_candidate',
 'wrong_copy','false_cap0_completion']
SYNTAX=['malformed','trailing','duplicate_key']
ROSTER=LAWFUL+FAULTS+SYNTAX
def edits(name):
    def apply(r):
        if name=='illegal_edge':next(c for c in r['graph'][0]['candidates'] if not c['edge'])['edge']=True
        elif name=='missing_vertex':r['graph'][0]['vertices'].pop()
        elif name=='forged_component':r['graph'][0]['components']=[[]]
        elif name=='forged_path':r['path'][0]['states']=[r['path'][0]['states'][0]];r['path'][0]['swaps']=[[0,1]]
        elif name=='forged_endpoint':r['path'][0]['states'][-1][0]=-1
        elif name=='wrong_inverse':r['inverse'][1]['decoded']=[1]
        elif name=='omitted_row':r['physical'].pop()
        elif name=='duplicate_row':r['physical'].append(r['physical'][0])
        elif name=='all_empty_rows':
            for k in ['physical','inverse','observer','decision']:r[k]=[]
        elif name=='omit_epsilon':r['physical']=[p for p in r['physical'] if p['word']]
        elif name=='omit_unchanged':r['physical']=[] # all rows lawful and unchanged
        elif name=='false_witness':r['witness']['bad_rows']=['invented']
        elif name=='false_verdict':r['decision'][0]['verdict']='FAIL'
        elif name=='false_summary':r['summary']['rows']+=1
        elif name=='false_completion':r['metadata']['status']='INCOMPLETE'
        elif name=='false_metadata':r['metadata']['schema']='forged'
        elif name=='missing_candidate':r['graph'][0]['candidates'].pop()
        elif name=='duplicate_candidate':r['graph'][0]['candidates'].append(r['graph'][0]['candidates'][0])
        elif name=='wrong_copy':r['physical'][1]['raw']['copy_final'][0]=-1
        elif name=='false_cap0_completion':r['metadata']['status']='COMPLETE';r['summary']['status']='COMPLETE';r['summary']['verdict']='PASS'
        else:raise AssertionError(name)
    return apply
def syntax(name):
    if name=='malformed':return lambda b:b'{'
    if name=='trailing':return lambda b:b+b'{}'
    if name=='duplicate_key':return lambda b:b.replace(b'{',b'{"metadata":null,',1)
    return None
def control_spec(name):
    kind={'epsilon':'epsilon','zero_size':'zero','A_equals_N':'fullread','N1':'N1','singleton':'singleton','cap0':'mini','false_cap0_completion':'mini'}.get(name,'mini')
    actual={'actual_reset':'reset','actual_action':'identity','actual_order':'pre'}.get(name,'law')
    ctx=contexts(kind,actual,0 if name in ['cap0','false_cap0_completion'] else None)
    edit=edits(name) if name in FAULTS and not name.startswith('actual_') else None
    syn=syntax(name) if name in SYNTAX else None
    expected='syntax' if name in SYNTAX else 'FAIL' if name.startswith('actual_') else 'semantic' if name in FAULTS else 'INCOMPLETE' if name=='cap0' else 'PASS'
    return {'name':name,'impl':'B' if name=='baseline_B' else 'A','ctx':ctx,'edit':edit,'syntax':syn,
       'expected':expected,'promised_parser':1,'promised_C':0 if name in SYNTAX else 1}
