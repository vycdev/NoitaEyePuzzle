"""Full physical -> inverse/replay -> report -> ENTIRE parser -> C route."""
import json
from copy import deepcopy
from pathlib import Path
from domain854 import catalogue,small,row,spec,census
from common854 import Meter,pack,feasible,observe,relation,decide,render,parse_entire
from c854 import consume

def control_domain(kind):
    if kind=='epsilon': return [row('epsilon',[spec(4,2,2,0,[])])]
    if kind=='unaryN2': return [row('unary',[spec(2,1,1,0,[[0,0],[1,0],[0,0],[1,0]])])]
    if kind=='impossibleN1': return [row('impossible',[spec(1,1,1,0,[[0,0]])])]
    if kind=='naming':
        result=[]
        for r in small():
            for j,s in enumerate(r['bodies']):
                if s['names']!=list(range(s['N'])): continue
                names=list(reversed(range(s['N'])))
                t=deepcopy(s); t['names']=names; t['p']=names[s['p']]
                result.append(row(r['id']+'-name'+str(j),[s,t],'transport','fixture'))
        return result
    return small()

def execute(directory,implementation='A',kind='full',mutant='law'):
    # Import exactly ONE science module. B never imports A.
    if implementation=='A': import a854 as engine
    else: import b854 as engine
    outdir=Path(directory); outdir.mkdir(parents=True,exist_ok=False)
    m=Meter(); inputs=catalogue() if kind=='full' else control_domain(kind)
    m.source(inputs); physical=[]
    for r in inputs:
        record={k:deepcopy(r[k]) for k in ('id','kind','relation')}; bodies=[]
        for s in r['bodies']:
            if feasible(s):
                construction=deepcopy(s)
                if kind=='reset': construction['p']=(construction['p']+1)%construction['N']
                if kind=='bin': construction['word']=[[v,(x+1)%s['A'][v] if v==0 else x] for v,x in s['word']]
                if kind=='feedback': construction['feedback']='own'
                if kind=='naming_fault': construction['names']=list(reversed(construction['names']))
                b=engine.encode(construction,m,mutant)
                inv=engine.inverse(s,b['out'],m,fault=kind=='inverse')
                rep=engine.replay(s,inv,m)
                b.update(spec=s,inverse=inv,replay=rep,status='COMPLETE')
            else:
                for p in ('physical','inverse','replay'): m.body(s,p)
                b=dict(spec=s,out=[],path=[],final=[s['p']]*3,inverse=[[],[]],
                       replay=dict(out=[],path=[],final=[s['p']]*3),status='INFEASIBLE')
            bodies.append(b)
        record['bodies']=bodies; physical.append(record)
    # The physical stream is emitted before observer/report mutations.
    (outdir/'physical.jsonl').write_text(''.join(pack(r)+'\n' for r in physical))
    observed=[]
    for r,record in zip(inputs,physical):
        for s,b in zip(r['bodies'],record['bodies']): b['observation']=observe(s,b,m)
        pair=relation(r,record['bodies'],m)
        record['observation']=dict(ok=pair and all(b['observation']['ok'] for b in record['bodies']),relation=pair)
        observed.append(record)
    (outdir/'observer.jsonl').write_text(''.join(pack(r)+'\n' for r in observed))
    decision=decide(observed,kind=='incomplete')
    (outdir/'decision.json').write_text(pack(decision)+'\n')
    report_rows=deepcopy(observed)
    for r in report_rows:
        for b in r['bodies']: m.body(b['spec'],'report-framing')
    if kind=='omit_fixture': report_rows=[r for r in report_rows if r['id']!='f05-copy-fails']
    if kind=='omit_empty': report_rows=[r for r in report_rows if r['id']!='m-empty']
    if kind=='duplicate': report_rows.append(deepcopy(report_rows[0]))
    if kind=='verdict': decision['verdict']='FAIL'
    if kind=='observer': report_rows[1]['observation']['ok']=False
    raw=render(report_rows,decision)
    if kind=='report_missing':
        d=json.loads(raw); del d['rows'][0]['bodies'][0]['final']; raw=pack(d)+'\n'
    if kind=='report_trailing': raw+='{}\n'
    (outdir/'report.json').write_text(raw)
    parser_error=None; semantic=None
    try: parsed=parse_entire(raw,m)
    except (ValueError,KeyError,TypeError) as e:
        parser_error=str(e); parsed={'parser_error':parser_error}
    (outdir/'parsed.json').write_text(pack(parsed)+'\n')
    if parser_error is None: semantic=consume(parsed,inputs,m,kind=='incomplete')
    else: semantic={'accepted':False,'parser_error':parser_error,'rows_checked':0}
    (outdir/'consumer.json').write_text(pack(semantic)+'\n')
    # Independent coverage/effect summaries use actual physical labels.
    coverage={}
    for r in physical:
        if r['id'].startswith('n83-') and r['id'][-1:] in ('3','4'):
            coverage[r['id']]=sorted(set(r['bodies'][0]['out']))==list(range(83))
    palettes=[set(),set()]
    for r in physical:
        if r['id'].startswith('t4-2-2-'):
            for b in r['bodies']:
                s=b['spec']
                for (v,x),c in zip(s['word'],b['out']): palettes[v].add(c)
    # No selected scientific row is omitted from diagnostics or C.
    counts={k:sum(b['observation'][k] for r in observed for b in r['bodies'])
            for k in ('rule','source','doubles','state','replay')}
    summary=dict(kind=kind,implementation=implementation,mutant=mutant,census=census(inputs),
       meter=dict(m.count),decision=decision,consumer=semantic,coverage=coverage,
       shared_N4_palettes=[sorted(p) for p in palettes],diagnostics=counts,
       base_bad=sum(r['kind']=='base' and not r['observation']['ok'] for r in observed),
       base_good=sum(r['kind']=='base' and r['observation']['ok'] for r in observed),
       relation_checks={r['id']:r['observation']['relation'] for r in observed if r['relation']!='none'})
    (outdir/'summary.json').write_text(pack(summary)+'\n')
    return summary
