"""Summarize already sealed rankings. Keep labels and rank comparisons separate."""
from collections import Counter
from screen import R,G,S,ROOT,read,verify,write,pin,utc,digest
from grade import decode


def inspect_key(grade):
    w=grade['witness']
    gen,chosen=w['plant'],w['selected']
    space=gen['sites'][-1]
    row=[(gen['row'][(i+space)%83]-space)%83 for i in range(83)]
    assert row==chosen['row']
    physical=gen['physical'][space:]+gen['physical'][:space]
    changes=[[chr(i+97),(a-space)%83,b] for i,(a,b) in enumerate(zip(gen['sites'],chosen['sites'])) if (a-space)%83!=b]
    return dict(deck_delta=sum(x!=y for x,y in zip(physical,chosen['physical'])),reader_changes=changes)


def summarize(out):
    g=read(out/'grades.json')
    answers=read(ROOT/verify(g['reveal'])['path'])['answers']
    prefix=read(out/'prefix.json')
    verify(prefix['witnesses'])
    switch=out!=R
    total=Counter()
    rows={}
    readings=read(out/'readings.json')
    byrole={x:Counter() for x in ('plant','euler')}
    for ticket,a in answers.items():
        i,role=str(a['group']),a['role']
        row=g['rows'][i]
        case=str(a['index']) if switch else 'main'
        v=row['variants'][case] if switch else row
        target=int(case) if switch else row['real']
        result=v[role]
        count=byrole[role]
        p=prefix['tickets'][ticket]
        cases=p['cases']
        assert len(cases)==len(result['probe']['judged'])
        leaders=dict(probe=result['winner'],first=1,random=result['random_order'][0],descending=result['score_rank'][0])
        for method,rank in p['ranks'].items():
            leaders[method]=rank[0]
        direct=[c for c in cases if c['depth']==1027]
        cert=len(direct)==1 and not any(c['capped'] for c in cases)
        count.update(tickets=1,moves=len(cases),probe_cpu=result['probe_cpu'],caps=sum(c['capped'] for c in cases),
                     conditional_cpu=sum(c['cpu'] for c in cases),nodes=sum(c['nodes'] for c in cases),
                     full=len(direct),certified_hit=int(cert and direct[0]['index']==target),
                     strict_probe=int(result['top_ties']==1 and leaders['probe']==target),
                     ties=int(result['top_ties']>1),probe_full=int(result['probe']['max_depth']==1027))
        for method,leader in leaders.items():
            count[method]+=int(leader==target)
        info=dict(ticket=ticket,leaders=leaders,real=target,cert=cert,
                  probe_depth=result['probe']['max_depth'],conditional_depth=max(c['depth'] for c in cases),
                  probe_rank=result['probe']['ranked'].index(target)+1 if target else None)
        if 'grade' in result:
            grade=result['grade']
            count.update(continuations=1,hybrid_cpu=grade['cpu_s'],selected=int(grade['selected']),
                         qualifying_before_read=int(grade['structural_qualification']),
                         exact=int(grade['correct']==1027))
            info.update(correct=grade['correct'],candidate=grade['structural_qualification'])
            if grade['selected']:
                text=readings[grade['reading']]
                assert digest(text)==grade['reading']
                info['reading']=grade['reading'][:8]
                if role=='plant':
                    info['comparison']=inspect_key(grade)
        rows.setdefault(i,{}).setdefault(case,{})[role]=info
    for row in g['rows'].values():
        total.update(proposal_cpu=row['proposal']['total_cpu_s'],queries=row.get('queries',0))
    write(out/'summary.json',dict(utc=utc(),counts=byrole,total=total,details=rows))
    print(out.name,total)
    for k,c in byrole.items():
        print(k,dict(c))
    for group,variants in sorted(rows.items()):
        for case in sorted(variants,key=lambda x:int(x) if switch else 1):
            t=variants[case]
            x,y=t['plant'],t['euler']
            print(group,case,x['real'],x['leaders']['probe'],y['leaders']['probe'],
                  x['probe_depth'],x['conditional_depth'],x['cert'],x.get('correct'),x.get('reading',''))


if __name__=='__main__':
    summarize(R)
    if (R/'switch/prefix.json').exists():
        summarize(R/'switch')
