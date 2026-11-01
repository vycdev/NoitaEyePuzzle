"""Serialized certificate, exact first-hit consumer, original-state composition."""
import json
from math import gcd
LABELS=['FAILED_CONTROL','CONTROL_ORDER_MISSED','INPUT_LIMITED/INCOMPLETE',
        'INSTRUMENT_WEAK/PILOT_TOO_SLOW','CORRELATED_BOUND','FINITE_ONLY']
STATS={'comparisons':0,'intersections':0}
def finalize(flags):
    if flags.get('failed_control'):return LABELS[0]
    if flags.get('late_control'):return LABELS[1]
    if not flags.get('inputs_complete',True) or not flags.get('finite_complete',True):return LABELS[2]
    if not flags.get('instrument_strong',True) or not flags.get('pilot_pass',True):return LABELS[3]
    return LABELS[4] if flags.get('native_nonvacuous',False) else LABELS[5]
def parse(raw):
    q=json.loads(raw);assert q['schema']=='phase800-v1'
    assert q['claim']=='seeded_internal_state' and q['prior']=='uniform_internal_state','IID_PROMOTION'
    B=1<<q['w'];d=24*q['c']%B;g=gcd(d,B);L=B//g
    assert (q['B'],q['stride'],q['classes'],q['L'],q['phase_multiplier'])==(B,d,g,L,(d//g)%L)
    f=q['frame'];n=len(f['S']);W=f['WF']+f['WN'];R=f['read']
    assert sorted(f['S'])==list(range(n)) and len(set(R))==len(R) and set(R)<=set(range(n))
    assert len(f['WF'])>=2 and len(f['WN'])>=2 and len(set(W))==len(W) and set(W)<=set(range(n)),'INVALID_POOLS'
    assert len(q['roots'])==g
    def walk(node,lo,hi):
        assert (node['lo'],node['hi'])==(lo,hi) and lo<hi
        assert len(node['labels'])==len(R) and set(node['labels'])<={'A','R','?'}
        if 'children' in node:
            a,b=node['children'];mid=a['hi'];assert lo<mid<hi
            walk(a,lo,mid);walk(b,mid,hi)
    for node in q['roots']:walk(node,0,L)
    return q
def leaf_nodes(node):
    if 'children' in node:
        for v in node['children']:yield from leaf_nodes(v)
    else:yield node
def intervals(q,r,a):
    rows=[]
    for n in leaf_nodes(q['roots'][r]):
        item=[n['lo'],n['hi'],n['labels'][a]]
        if rows and rows[-1][1]==item[0] and rows[-1][2]==item[2]:rows[-1][1]=item[1]
        else:rows.append(item)
    return rows
def inclusion(q,truth):
    # Independent integer membership, never mass-only inclusion checking.
    for r in range(q['classes']):
        for a in range(len(q['frame']['read'])):
            for lo,hi,label in intervals(q,r,a):
                for j in range(lo,hi):
                    t=truth[r][a][j]
                    assert label=='?' or (label=='A')==bool(t),('FALSE_SET_BOUND',r,a,j,label,t)
    return True
def first_hit(rows,L,C):
    assert C>=1 and rows[0][0]==0 and rows[-1][1]==L
    pieces=[]
    for i,(lo,hi,label) in enumerate(rows):
        if label=='A':pieces.append(dict(lo=lo,hi=hi,out='hit',kind='shift',value=1));continue
        if label=='?':pieces.append(dict(lo=lo,hi=hi,out='unknown',kind='none',value=0));continue
        b=hi;next_label=None
        for k in range(1,len(rows)+1):
            STATS['comparisons']+=1;ix=(i+k)%len(rows)
            if rows[ix][2]!='R':
                b=rows[ix][0]+(L if ix<=i else 0);next_label=rows[ix][2];break
        if next_label is None:
            pieces.append(dict(lo=lo,hi=hi,out='fail',kind='shift',value=C%L));continue
        cut=min(hi,max(lo,b-C+1))
        if lo<cut:pieces.append(dict(lo=lo,hi=cut,out='fail',kind='shift',value=C%L))
        if cut<hi:pieces.append(dict(lo=cut,hi=hi,out='hit' if next_label=='A' else 'unknown',kind='const' if next_label=='A' else 'none',value=(b+1)%L if next_label=='A' else 0))
    return pieces
def mod_interval(lo,hi,off,L):
    start=(lo-off)%L;length=hi-lo
    return [(start,start+length)] if start+length<=L else [(start,L),(0,start+length-L)]
def compose(q,C):
    L=q['L'];all_rows=[]
    for r in range(q['classes']):
        live=[dict(lo=0,hi=L,kind='shift',value=0)];done=[]
        for a in range(len(q['frame']['read'])):
            trans=first_hit(intervals(q,r,a),L,C);nxt=[]
            for old in live:
                for tr in trans:
                    STATS['intersections']+=1
                    if old['kind']=='const':
                        if not tr['lo']<=old['value']<tr['hi']:continue
                        ranges=[(old['lo'],old['hi'])]
                    else:ranges=mod_interval(tr['lo'],tr['hi'],old['value'],L)
                    for x,y in ranges:
                        lo=max(x,old['lo']);hi=min(y,old['hi'])
                        if lo>=hi:continue
                        kind=tr['kind'];value=tr['value']
                        if kind=='shift':
                            if old['kind']=='shift':value=(value+old['value'])%L
                            else:kind='const';value=(value+old['value'])%L
                        z=dict(lo=lo,hi=hi,kind=kind,value=value)
                        if tr['out']=='hit':nxt.append(z)
                        else:done.append(dict(**z,out=tr['out'],failed_letter=a,r=r))
            live=nxt
        done.extend(dict(**z,out='success',failed_letter=None,r=r) for z in live)
        done.sort(key=lambda x:x['lo']);at=0
        for z in done:assert z['lo']==at;at=z['hi']
        assert at==L
        all_rows.extend(done)
    counts={k:sum(z['hi']-z['lo'] for z in all_rows if z['out']==k) for k in ['success','fail','unknown']}
    assert sum(counts.values())==q['B']
    return dict(cap=C,counts=counts,lower_num=counts['success'],upper_num=q['B']-counts['fail'],denominator=q['B'],transfers=all_rows)
def render(name,result,label):
    return '\n'.join(['# Phase certificate '+name,'',f'Label: {label}',f'Success: {result["counts"]["success"]}',f'Failure: {result["counts"]["fail"]}',f'Unknown: {result["counts"]["unknown"]}',f'Lower numerator: {result["lower_num"]}',f'Upper numerator: {result["upper_num"]}',f'Denominator: {result["denominator"]}','Seeded overall: PARTIAL','Recovery credit: 0',''])
def parse_rendered(s):
    want=['Label','Success','Failure','Unknown','Lower numerator','Upper numerator','Denominator','Seeded overall','Recovery credit'];rows={}
    for line in s.splitlines():
        if ': ' in line:
            k,v=line.split(': ',1);assert k not in rows;rows[k]=v
    assert set(rows)==set(want)
    for k in want[1:7]+['Recovery credit']:rows[k]=int(rows[k])
    return rows
