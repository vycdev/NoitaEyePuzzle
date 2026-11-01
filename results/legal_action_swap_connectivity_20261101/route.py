"""Literal production call graph and entire-report parser, shared by A/B.

No data-dependent retries. No preparation inside catalogue(). All inputs are
supplied deterministic recipes; failures leave the charged route receipt.
"""
import json
from pathlib import Path
from makers import A,B
from consumer import consume
from schema import FULL,STREAMS,ROUTE


def encode(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def parse_entire(data):
    def distinct(pairs):
        result={}
        for key,value in pairs:
            if key in result:
                raise ValueError('DUPLICATE_KEY '+key)
            result[key]=value
        return result
    def constant(x):
        raise ValueError('NONFINITE '+x)
    value=json.loads(data,object_pairs_hook=distinct,parse_constant=constant)
    if not isinstance(value,dict):
        raise ValueError('REPORT_NOT_OBJECT')
    return value


def decide(graph, paths, physical, observer):
    summary={'vertices':len(graph['vertices']),
        'legal':sum(x['legal'] for x in graph['vertices']),
        'rejected':sum(not x['legal'] for x in graph['vertices']),
        'candidates':sum(len(x['candidates']) for x in graph['vertices']),
        'edges':sum(x['edges'] for x in graph['groups']),
        'components':sum(len(x['components']) for x in graph['groups']),
        'paths':len(paths),'max_path':max((len(p['swaps']) for p in paths),default=0),
        'physical':len(physical),'events':sum(len(p['events']) for p in physical),
        'epsilon':sum(not p['word'] for p in physical),
        'failures':[sum(not x[k] for x in observer['rows']) for k in range(7)],
        'naming_failures':sum(not x for x in observer['naming'])}
    status='PASS' if all(all(x) for x in observer['rows']) and all(observer['naming']) else 'FAIL'
    return {'status':status,'summary':summary}


def fault_graph(graph, kind):
    if kind=='illegal_edge':
        row=next(x for x in graph['vertices'] if not x['legal'])
        row['candidates'][0][2]=True
    elif kind=='delete_vertex':
        index=next(i for i,x in enumerate(graph['vertices']) if x['legal'])
        del graph['vertices'][index]
    elif kind=='component':
        graph['groups'][0]['components']=[]


def fault_paths(paths,kind):
    if kind=='endpoint':
        paths[0]['states'][-1]=list(reversed(paths[0]['target']))
    elif kind=='path_witness':
        target=next(p for p in paths if p['swaps'])
        target['swaps'][0]=[0,0]


def catalogue(side, recipe, mutant=None, fault=None, cap=None, tick=lambda phase:None):
    maker=A() if side=='A' else B()
    if cap==0:
        report={'complete':False,'reason':'cap0','recipe':recipe,
            'rule':'emit D(r_a); D <- D composed U_a',
            'graph':{'vertices':[],'groups':[]},'paths':[],'physical':[],
            'inverse':[],'replay':[],'observer':{'rows':[],'naming':[]},
            'decision':{'status':'INCOMPLETE','summary':{}}}
        tick('cap0_INCOMPLETE')
        return report
    tick('construct_graph')
    graph=maker.graphs(recipe)
    tick('construct_paths')
    paths=maker.paths(recipe,graph)
    fault_paths(paths,fault)
    tick('construct_physical')
    physical=maker.physical(recipe,graph,paths,mutant)
    if fault=='omit_row':
        physical.pop()
    elif fault=='duplicate_row':
        physical.append(physical[-1])
    tick('inverse')
    inverse=maker.inverse(physical)
    if fault=='inverse':
        index=next(i for i,p in enumerate(physical) if p['word'])
        inverse[index][0][0]=1-inverse[index][0][0]
    tick('replay')
    replay=maker.replay(physical,inverse)
    tick('observer')
    observer={'rows':maker.observer(physical,inverse,replay),
              'naming':maker.naming(physical)}
    tick('decision')
    decision=decide(graph,paths,physical,observer)
    # Graph faults corrupt the original graph only, retaining the complete
    # physical domain; a removed base-name vertex must not break the producer's
    # naming observer before the semantic consumer sees the fault.
    fault_graph(graph,fault)
    report={'complete':True,'reason':None,'recipe':recipe,
        'rule':'emit D(r_a); D <- D composed U_a','graph':graph,'paths':paths,
        'physical':physical,'inverse':inverse,'replay':replay,
        'observer':observer,'decision':decision}
    if fault=='empty_row':
        report['physical'][0]={}
    elif fault=='observer':
        report['observer']['rows'][0][0]=False
    elif fault=='verdict':
        report['decision']['status']='FAIL'
    elif fault=='summary':
        report['decision']['summary']['events']+=1
    elif fault=='reset_record':
        report['physical'][0]['reset']=[]
    elif fault=='copy':
        index=next(i for i,p in enumerate(physical) if p['word'])
        physical[index]['events'][0]['copy_y']=-1
    elif fault=='naming':
        index=next(i for i,p in enumerate(physical) if p['word'] and p['id'][-1]==1)
        physical[index]['events'][0]['y']=(physical[index]['events'][0]['y']+1)%3
    return report


def persist_route(directory, report, recipe, tick=lambda phase:None):
    directory.mkdir(parents=True,exist_ok=False)
    tick('serialize_report')
    serialized={}
    for stream in STREAMS[:7]:
        serialized[stream]=encode(report[stream])
        (directory/(stream+'.json')).write_bytes(serialized[stream])
    # Compose a complete JSON report from ALREADY serialized sections. It is
    # still parsed in its entirety; copying bytes does not revisit leaf scalars.
    raw=b'{'+b','.join(encode(k).rstrip()+b':'+(
        serialized[k].rstrip() if k in serialized else encode(report[k]).rstrip())
        for k in sorted(report))+b'}\n'
    (directory/'report.json').write_bytes(raw)
    tick('parse_entire_report')
    parsed=parse_entire((directory/'report.json').read_bytes())
    (directory/'parsed.json').write_bytes(encode(parsed))
    tick('consume_C')
    c=consume(parsed,recipe)
    (directory/'C.json').write_bytes(encode(c))
    tick('seal')
    return c
