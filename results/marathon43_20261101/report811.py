"""Serialized detector -> decision -> renderer/parser, with separate consumer."""
import json
import checker811 as B

def dumps(x):return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'

def decide(cases,expected,flags=None):
    flags=flags or {}
    if flags.get('cap') or len(cases)!=len(expected):status='INCOMPLETE'
    elif flags.get('missing'):status='INCOMPLETE'
    elif flags.get('null_ready') is False:status='NULL_NOT_READY'
    elif flags.get('instrument_ready') is False:status='INSTRUMENT_WEAK'
    elif flags.get('failed_control'):status='FAILED_CONTROL'
    else:status='CONSTRUCTIVE_SCREEN_COMPLETE'
    rows=[]
    for c in cases:
        rows.append(dict(id=c['id'],states=len(c['states']),residuals=len(set(c['partition'])),mergers=len(c['mergers']),traces=len(c['traces']),pairs=len(c['states'])**2,packets=len(c['packets'])))
    s1=[c for c in cases if c['screen']=='S1'];s2=[c for c in cases if c['screen']=='S2']
    s1ok=bool(s1) and all(bool(c['mergers'])==(c['model']=='RL') for c in s1)
    s2ok=bool(s2) and all(c['restricted_separators'][0][2] is None and (c['separators'][0][2] is None)==(c['model']=='ER') for c in s2)
    if status=='CONSTRUCTIVE_SCREEN_COMPLETE' and not (s1ok and s2ok):status='FAILED_CONTROL'
    return dict(status=status,flags=flags,rows=rows,case_count=len(cases),trace_count=sum(r['traces'] for r in rows),pair_count=sum(r['pairs'] for r in rows),packet_count=sum(r['packets'] for r in rows),s1_separation=s1ok,s2_separation=s2ok)

def render(d):
    lines=[f"Status: {d['status']}",f"Cases: {d['case_count']}",f"Traces: {d['trace_count']}",f"Pairs: {d['pair_count']}",f"Packets: {d['packet_count']}",'','|id|states|residuals|mergers|traces|pairs|packets|','|---|---:|---:|---:|---:|---:|---:|']
    for r in d['rows']:lines.append('|'+ '|'.join(str(r[k]) for k in ('id','states','residuals','mergers','traces','pairs','packets'))+'|')
    return '\n'.join(lines)+'\n'

def parse(text):
    lines=text.splitlines();h={line.split(': ',1)[0]:line.split(': ',1)[1] for line in lines[:5]}
    rows=[]
    for line in lines[8:]:
        v=line.strip('|').split('|');rows.append(dict(zip(('id','states','residuals','mergers','traces','pairs','packets'),[v[0]]+list(map(int,v[1:])))))
    return dict(status=h['Status'],case_count=int(h['Cases']),trace_count=int(h['Traces']),pair_count=int(h['Pairs']),packet_count=int(h['Packets']),rows=rows)

def separate_validate(cases,expected,d,md):
    e=B.errors(cases,expected)
    # Recount from physical spec, not detector partitions or reported totals.
    references=[B.make(s) for s in expected]
    flags=d.get('flags',{})
    if flags.get('cap') or flags.get('missing') or len(cases)!=len(expected):status='INCOMPLETE'
    elif flags.get('null_ready') is False:status='NULL_NOT_READY'
    elif flags.get('instrument_ready') is False:status='INSTRUMENT_WEAK'
    elif flags.get('failed_control'):status='FAILED_CONTROL'
    else:status='CONSTRUCTIVE_SCREEN_COMPLETE'
    if d['status']!=status:e.append('decision_status')
    try:p=parse(md)
    except Exception:return sorted(set(e+['renderer_parser']))
    for k in p:
        if p[k]!=d[k]:e.append('rendered_'+k)
    rows=[]
    for c in cases:
        s=next((r for r in references if r['id']==c['id']),None)
        if s is None:continue
        rows.append(dict(id=s['id'],states=len(s['states']),residuals=len(set(s['partition'])),mergers=len(s['mergers']),traces=len(s['traces']),pairs=len(s['states'])**2,packets=len(s['packets'])))
    if d['rows']!=rows:e.append('decision_rows')
    for key,field in (('trace_count','traces'),('pair_count','pairs'),('packet_count','packets')):
        if d[key]!=sum(x[field] for x in rows):e.append('decision_'+key)
    if d['case_count']!=len(cases):e.append('decision_case_count')
    if not d['s1_separation'] or not d['s2_separation']:e.append('mechanism_separation')
    return sorted(set(e))
