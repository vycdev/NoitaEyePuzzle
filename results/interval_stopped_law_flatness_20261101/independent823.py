"""B: integer ranks/cross-products, explicit allowed-label lists, independent sums.
No primary encoder, summary, decision or renderer import. One executor.
"""
from fractions import Fraction as F
import common823 as C
def code(a,w):
    den=1;h=0
    for s in list(w)+[a]:h=h*(a+1)+s;den*=a+1
    B=1;length=0
    while True:
        k=(h*B+den-1)//den
        if den*(k+1)<=(h+1)*B:break
        length+=1;B=82**length
        if B.bit_length()>4096:raise RuntimeError('ARITHMETIC_GUARD_UNKNOWN')
    out=[]
    for i in range(length):out.append((k//(82**(length-1-i)))%82)
    return out
def mapped(ds):
    p=82; ls=[]
    for d in ds:
        allowed=list(range(p))+list(range(p+1,83));p=allowed[d];ls.append(p)
    return ls,p
def row(a,w,name='identity'):
    C.tick();ds=code(a,w);ls,p=mapped(ds);twice,p2=mapped(ds+ds)
    tr=lambda x: (x+7)%83 if name=='rotate7' else x
    named=list(map(tr,ls))
    return {'a':a,'word':list(w),'mass':str(F(1,(a+1)**(len(w)+1))),
            'digits':ds,'labels':named,'counts':[sum(c==j for c in named) for j in range(83)],
            'previous':tr(82),'final':tr(p),'carry2':list(map(tr,twice)),
            'carry_final':tr(p2),'name':name,'complete':True}
def catalogue(name='identity'):
    import itertools
    out=[]
    for a,limit in [(2,8),(3,5)]:
        for n in range(limit+1):
            for w in itertools.product(range(a),repeat=n):out.append(row(a,w,name))
    return out
def summarize(rows,wide=False):
    ans=[]
    for a,D in [(2,8),(3,5)]:
        rr=[v for v in rows if v['a']==a];rem=F(a,a+1)**(D+1);bound=(D+2+a)*rem
        weights=[F(v['mass']) for v in rr];m=[len(v['digits']) for v in rr]
        total=sum(weights,F(0));length=sum((p*n for p,n in zip(weights,m)),F(0))
        counts=[sum((p*v['labels'].count(j) for p,v in zip(weights,rr)),F(0)) for j in range(83)]
        shares=[sum((p*F(v['labels'].count(j),n) for p,v,n in zip(weights,rr,m)),F(0)) for j in range(83)]
        first=[sum((p for p,v in zip(weights,rr) if v['labels'][0]==j),F(0)) for j in range(83)]
        digits=[sum((p*v['digits'].count(d) for p,v in zip(weights,rr)),F(0)) for d in range(82)]
        firstd=[sum((p for p,v in zip(weights,rr) if v['digits'][0]==d),F(0)) for d in range(82)]
        ans.append({'a':a,'depth':D,'rows':len(rr),'mass':str(total),'omitted_mass':str(rem),'omitted_length_bound':str(bound),
                    'length_partial':str(length),'length_interval':[str(length+rem),str(length+bound)],
                    'counts':list(map(str,counts)),'body_share_partial':list(map(str,shares)),
                    'first_partial':list(map(str,first)),'first_digit_partial':list(map(str,firstd)),
                    'digit_counts':list(map(str,digits)),
                    'rho_intervals':[['0','1'] if wide else [str(v/(length+bound)),str((v+bound)/(length+bound))] for v in counts],
                    'first_intervals':[[str(v),str(v+rem)] for v in first],
                    'body_share_intervals':[[str(v),str(v+rem)] for v in shares]})
    return ans
def decide(summary):
    micro=[]
    for v in summary:
        labels=[]
        for j,I in enumerate(v['rho_intervals']):
            if F(I[0])>F(1,83) or F(I[1])<F(1,83):labels.append(j)
        micro.append({'a':v['a'],'reset_aggregate':('NONUNIFORM' if labels else 'UNKNOWN'),'separating_labels':labels})
    return {'status':'SCOPED_NONUNIFORMITY/AGGREGATE_UNKNOWN','finite':'COMPLETE_UNNORMALIZED','micro':micro,'native_aggregate':'NOT_RUN','carried_histogram':'UNKNOWN'}
def render(summary,decision):
    import json
    text='STOPPED-LAW-823\n'+json.dumps(decision,sort_keys=True,separators=(',',':'))+'\n'
    for v in summary:
        text+='DOMAIN %d %d %s %s %s\n'%(v['a'],v['rows'],v['mass'],v['omitted_mass'],v['omitted_length_bound'])
        for j,I in enumerate(v['rho_intervals']):text+='LABEL %d %d %s %s %s\n'%(v['a'],j,v['counts'][j],I[0],I[1])
    return text
def finish(rows,wide=False):
    s=summarize(rows,wide);d=decide(s)
    return {'rows':rows,'ancillary':row(81,()),'summary':s,'decision':d},render(s,d)
def consume(payload,report):
    """Actual production consumer: independent reconstruction + parser + estimate."""
    errors=[]
    try:
        rows=payload['rows'];name=rows[0]['name'];expected=catalogue(name)
        if payload['ancillary']!=row(81,()):errors.append('upper_boundary_ancillary')
        if name not in ('identity','rotate7'):errors.append('reset/name')
        if rows!=expected:errors.append('weighted_source_code_register_rows')
        tight=summarize(expected); supplied=payload['summary']
        for s in tight:
            if F(s['mass'])+F(s['omitted_mass'])!=1:errors.append('normalization_certificate')
            if sum(map(F,s['counts']))!=F(s['length_partial']):errors.append('count_conservation')
            if sum(map(F,s['first_partial']))!=F(s['mass']):errors.append('first_conservation')
        if any(not 1<=len(v['digits'])<=len(v['word'])+1 for v in expected):errors.append('length_bound')
        if len(supplied)!=2:errors.append('missing_mass_row')
        adjusted=[]
        for base,got in zip(tight,supplied):
            cp=dict(base);cp['rho_intervals']=got['rho_intervals'];adjusted.append(cp)
            if cp!=got:errors.append('mass_count_tail_estimate')
            if len(got['rho_intervals'])!=83:errors.append('missing_count_row');continue
            for I,J in zip(got['rho_intervals'],base['rho_intervals']):
                if not (F(0)<=F(I[0])<=F(J[0])<=F(J[1])<=F(I[1])<=F(1)):errors.append('invalid_certificate')
        decision=decide(adjusted)
        if payload['decision']!=decision:errors.append('suppressed_discrepancy_or_false_flatness')
        # Parse the saved production text, with full expected row and field count.
        lines=report.splitlines()
        if not lines or lines[0]!='STOPPED-LAW-823':errors.append('report_header')
        import json
        if len(lines)<2 or json.loads(lines[1])!=payload['decision']:errors.append('report_decision')
        domains=[];labels=[]
        for line in lines[2:]:
            fields=line.split()
            if fields[0]=='DOMAIN' and len(fields)==6:domains.append((int(fields[1]),int(fields[2]),*[F(x) for x in fields[3:]]))
            elif fields[0]=='LABEL' and len(fields)==6:labels.append((int(fields[1]),int(fields[2]),*[F(x) for x in fields[3:]]))
            else:errors.append('report_parse')
        if len(domains)!=2 or len(labels)!=166:errors.append('report_rows')
        if report!=render(adjusted,decision):errors.append('altered_report')
    except Exception as e:errors.append(type(e).__name__+':'+str(e)[:80])
    return {'status':'PASS' if not errors else 'FAILED_CONTROL','errors':sorted(set(errors))}
def native(a,K=5):
    q=a+1;front=[(0,1)];acc=[F(0)]*82;visited=1;C.tick()
    # At each layer integer h denotes [h/q^t,(h+1)/q^t).
    for t in range(1,K+1):
        den=q**t;nextfront=[]
        for h,old_den in front:
            for s in range(q):
                C.tick();visited+=1;v=h*q+s
                if s==a:
                    B=82
                    while True:
                        k=(v*B+den-1)//den
                        if den*(k+1)<=(v+1)*B:break
                        B*=82
                    acc[(82*k)//B]+=F(1,den)
                elif (82*v)//den==(82*(v+1)-1)//den:
                    acc[(82*v)//den]+=F(1,den)
                else:nextfront.append((v,den))
        front=nextfront
    rest=F(len(front),q**K)
    if sum(acc,F(0))+rest!=1 or rest>F(81,q**K):raise AssertionError('first certificate')
    return {'a':a,'depth':K,'assigned':list(map(str,acc)),'unassigned':str(rest),'universal_bound':str(F(81,q**K)),
            'surviving_prefixes':len(front),'expanded':visited,'tolerance':'1/100000','certificate':('CERTIFIED' if rest<=F(1,100000) else 'UNKNOWN'),
            'intervals':[[str(x),str(x+rest)] for x in acc]}
