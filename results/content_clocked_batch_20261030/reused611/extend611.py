"""Authorized instrument changes; completed before controls/pilot."""
from pathlib import Path
D=Path(__file__).resolve().parent
p=D/'study599.py';s=p.read_text();s=s[:s.index('def stage(')]
s=s.replace("REFS=['K0','LF4_TC6','QT_TC6_3']","REFS=['K0','LF4_TC6','QT_TC6_3']\nNG='QT_TC6_3_NG'\nROW_ORDER=json.loads((D/'PROTOCOL.json').read_text())['row_order']")
s=s.replace('def aggregate(rs,n):','def aggregate(rs,n,language=None):').replace("assert collections.Counter(v['language'] for v in vs)==dict(en=n//2,fi=n//2)","assert collections.Counter(v['language'] for v in vs)==(dict(en=n//2,fi=n//2) if language is None else {language:n})")
s=s.replace("languages={lang:dict(n=n//2,","languages={lang:dict(n=sum(v['language']==lang for v in vs),")
s=s.replace("if o['corner_count']>=7 and corner", "if o['corner_count']>=7*o['n']/64 and corner")
s=s.replace('for c,v in z.items():out.append(',"assert not(set(z)-set(ROW_ORDER))\n    for c in ROW_ORDER:\n      if c not in z:continue\n      v=z[c];out.append(")
s=s.replace('599700001','611700001')
s+='''
def guard_branch(gap,effect,ci):
    if gap<=0:return 'GUARD_QUESTION_VOID'
    if ci[0]>0 and effect>=gap/2:return 'GUARD_MAIN_CAUSE'
    if ci[0]>0 and effect<gap/2:return 'GUARD_CONTRIBUTES'
    if ci[1]<gap/2:return 'GUARD_NOT_MAIN_CAUSE'
    return 'UNRESOLVED'
def guard_report(rs):
    by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0')
    if not any(r['id']==NG for r in rs):return dict(verdict='GUARD_CONTRAST_NOT_MEASURABLE',weights={})
    out={}
    for j,field in enumerate(('triangle_hit','joint','triangle_agreements')):
        def val(c,t):return int(by[c,t]['hits']['triangle_agreements']) if field=='triangle_hit' else int(by[c,t][field])
        gap=statistics.mean(val('K0',t)-val('QT_TC6_3',t) for t in ts)
        effect=paired_estimate([val(NG,t)-val('QT_TC6_3',t) for t in ts],611810000+j)
        out[field]=dict(gap_K0_minus_QT=gap,effect_NG_minus_QT=effect,verdict=guard_branch(gap,effect['mean_difference'],effect['bootstrap95']))
    ng=[by[NG,t]['doubles'] for t in ts]
    return dict(verdict=out['triangle_hit']['verdict'],readings=out,doubles=dict(total=sum(ng),groups_with_doubles=sum(x>0 for x in ng),n=len(ng),mean=statistics.mean(ng),median=statistics.median(ng),range=[min(ng),max(ng)],per_group=ng),weights={},interpretation='Only NG isolates the guard. Structural arms change action, reader and delay together. Doubles do not enter the floor predicates directly; repeated labels may change isomorph quality, detected blocks, diversity and triangle support in either direction.')
def structural_contrasts(rs,cells):
    by={(r['id'],r['trial']):r for r in rs};ts=sorted(r['trial'] for r in rs if r['id']=='K0');out={}
    for i,c in enumerate(cells):
      out[c]={}
      for j,f in enumerate(('triangle_hit','triangle_agreements','joint','six_joint','S2','occupancy_1_4','occupancy_5_8')):
        def v(c,t):return int(by[c,t]['hits']['triangle_agreements']) if f=='triangle_hit' else float(by[c,t][f])
        out[c][f]=paired_estimate([v(c,t)-v('QT_TC6_3',t) for t in ts],611820000+100*i+j)
    return dict(contrasts=out,interpretation='Arms change action, reader and delay together; only QT_TC6_3_NG isolates the guard.')
'''
p.write_text(s)
