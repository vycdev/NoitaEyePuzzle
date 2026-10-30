"""Independent consumer for step 691 serialized compact rows.

All allocated roles must be present exactly once. NULL_CAP is missing data,
never an observed failure. No historical scientific reducers are imported.
"""
import collections, itertools, json, math, pathlib, sys
from scipy.stats import beta, binom
ROLES=('K0','K0_NULL','R_8_0','R_8_0_NULL')
EVENTS=('Q','C','E')

def interval(k,n):
    if n==0:return None
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]

def p_tail(w,l):
    return float(binom.sf(w-1,w+l,.5)) if w+l else 1.

def completion(pairs):
    w=l=t=missing_yes=missing_no=0
    for a,b in pairs:
        if b is None:
            if a: missing_yes+=1
            else: missing_no+=1
        elif a and not b:w+=1
        elif b and not a:l+=1
        else:t+=1
    low=p_tail(w+missing_yes,l)
    high=p_tail(w,l+missing_no)
    return {'original_only':w,'null_only':l,'ties':t,'missing_parent_true':missing_yes,'missing_parent_false':missing_no,'complete_pairs':w+l+t,'p_best':low,'p_worst':high}

def build(jobs,rows):
    ids=[(q['trial'],q['id']) for q in jobs]
    if len(set(ids))!=len(ids):raise ValueError('duplicate allocated job')
    got=[(q['trial'],q['id']) for q in rows]
    if len(set(got))!=len(got):raise ValueError('duplicate row')
    if set(ids)!=set(got):raise ValueError('missing or extra row')
    by={(q['trial'],q['id']):q for q in rows}
    trials=sorted(set(t for t,_ in ids))
    allocation=collections.defaultdict(set)
    for t,a in ids: allocation[t].add(a)
    for t in trials:
        if allocation[t]!=set(ROLES):raise ValueError('incomplete block allocation')
        block=[by[t,a] for a in ROLES]
        if len({x['language'] for x in block})!=1 or len({x['source_hash'] for x in block})!=1:raise ValueError('block source mismatch')
        for x in block:
            if x['status'] not in ('OK','NULL_CAP'):raise ValueError('invalid status')
            if x['status']=='NULL_CAP' and not x['id'].endswith('_NULL'):raise ValueError('original cap')
            if x['id'].endswith('_NULL') and x.get('parent_id')!=x['id'][:-5]:raise ValueError('incorrect parent')
            if x['status']=='OK':
                q=x['R']>=363 and x['J']>=111 and x['M']>=252
                if q!=x['Q'] or x['E']!=(q and x['C']):raise ValueError('event inconsistency')
    out={'scopes':{},'pairs':{}}
    for scope in ('all','en','fi'):
        ts=[t for t in trials if scope=='all' or by[t,'K0']['language']==scope]
        scope_data={}
        for role in ROLES:
            data=[by[t,role] for t in ts];ok=[r for r in data if r['status']=='OK'];n=len(data);m=n-len(ok)
            ent={'allocated':n,'completed':len(ok),'caps':m,'cap_rate':m/n if n else None,'cap_exact95':interval(m,n),'events':{},'coordinates':{}}
            for event in EVENTS:
                k=sum(r[event] for r in ok)
                ent['events'][event]={'observed':k,'upper_count':k+m,'lower_rate':k/n if n else None,'upper_rate':(k+m)/n if n else None,'exact95_envelope':[interval(k,n)[0],interval(k+m,n)[1]] if n else None}
            for f in ('R','J','M'):
                ent['coordinates'][f]={}
                for kind,vals in [('overall',[x[f] for x in ok]),('corners',[x[f] for x in ok if x['C']])]:
                    vals.sort()
                    ent['coordinates'][f][kind]={'n':len(vals),**{name:(vals[max(0,math.ceil(p*len(vals))-1)] if vals else None) for name,p in [('min',0),('q025',.025),('median',.5),('q975',.975),('max',1)]}}
            scope_data[role]=ent
        out['scopes'][scope]=scope_data
        ps={}
        for original,other in [('K0','K0_NULL'),('R_8_0','R_8_0_NULL'),('R_8_0','K0')]:
            for event in EVENTS:
                pairs=[(by[t,original][event],by[t,other][event] if by[t,other]['status']=='OK' else None) for t in ts]
                ps[original+'>'+other+':'+event]=completion(pairs)
        out['pairs'][scope]=ps
    p=[out['pairs']['all'][a+'>'+a+'_NULL:E']['p_worst'] for a in ('K0','R_8_0')]
    order=sorted(range(2),key=lambda i:p[i]);adj=[0.,0.];last=0.
    for rank,i in enumerate(order):last=max(last,min(1.,p[i]*(2-rank)));adj[i]=last
    out['holm_worst']={'K0':adj[0],'R_8_0':adj[1]}
    out['significance_eligible']=all(out['scopes']['all'][a]['caps']<=.01*len(trials) for a in ('K0_NULL','R_8_0_NULL'))
    return out

def markdown(out):
    lines=['|Scope|Role|Allocated|Completed|Caps|Q observed–upper|C observed–upper|E observed–upper|','|---|---|---:|---:|---:|---|---|---|']
    for scope in ('all','en','fi'):
        for role in ROLES:
            x=out['scopes'][scope][role];z=[f"{x['events'][e]['observed']}–{x['events'][e]['upper_count']}" for e in EVENTS]
            lines.append('|'+ '|'.join(map(str,[scope,role,x['allocated'],x['completed'],x['caps'],*z]))+'|')
    return '\n'.join(lines)+'\n'

def consume(jobs_path,rows_path,output_dir):
    jobs=json.loads(pathlib.Path(jobs_path).read_text())
    rows=[json.loads(s) for s in pathlib.Path(rows_path).read_text().splitlines() if s]
    result=build(jobs,rows);d=pathlib.Path(output_dir);d.mkdir(parents=True,exist_ok=True)
    (d/'SUMMARY.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
    (d/'TABLE.md').write_text(markdown(result))
    return result

if __name__=='__main__':consume(*sys.argv[1:])
