#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 634: independent finite graph and return-event measurements."""
import collections, itertools, json, pathlib, hashlib, time, datetime, sys, os
P=pathlib.Path(__file__).resolve().parent
G=P/'generated'
START=int(os.environ.get('STEP634_START','1793353370'))
ARMS=('DICE24','DICE24_NULL','K0','K0_NULL')
ANCHOR={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}

def stamp(stage):
    now=time.time(); rec={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed':now-START}
    with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
    if now-START>=10800:raise TimeoutError(stage)

def dump(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')

def returns(bodies):
    hits=[0]*64; opp=[0]*64
    for a,b in itertools.combinations(bodies,2):
        n=min(len(a),len(b)); divergence=next((i for i in range(n) if a[i]!=b[i]),n)
        if not divergence or divergence==n:continue
        for lag in range(1,65):
            pos=divergence+lag
            if pos<n:
                opp[lag-1]+=1
                hits[lag-1]+=int(a[pos]==b[pos])
    return hits,opp

def events(bodies):
    events=[]
    for i in range(len(bodies)):
        for j in range(i+1,len(bodies)):
            a,b=bodies[i],bodies[j];n=min(len(a),len(b));p=0
            while p<n and a[p]==b[p]:p+=1
            if 0<p<n:
                events.extend((k-p,a[k]==b[k]) for k in range(p+1,min(p+65,n)))
    return ([sum(hit for lag,hit in events if lag==d) for d in range(1,65)], [sum(1 for lag,hit in events if lag==d) for d in range(1,65)])

def graph(bodies, passages, cap=20000000):
    arcs=[]; adjacency=collections.defaultdict(list); maps=[]; offsets=collections.defaultdict(set)
    for h in passages:
        i,j,x,y,n=(h[k] for k in ('i','j','start','other_start','length'))
        a,b=bodies[i][x:x+n],bodies[j][y:y+n]
        assert i<j and len(a)==len(b)==n and n>=24
        m=dict(zip(a,b)); inv=dict(zip(b,a))
        assert len(m)==len(inv) and all(m[v]==w and inv[w]==v for v,w in zip(a,b))
        assert sorted(map(list,m.items()))==h['arrows']
        assert h['end']==x+n and h['other_end']==y+n and h['offset']==y-x
        assert len(m)==h['distinct'] and n-len(m)==h['strength'] and h['strength']>=3
        assert sum(v==w for v,w in zip(a,b))==h['literal_equalities']<=n/4
        maps.append(m);offsets[i,j].add(y-x)
        for u,v,s,t,f in ((i,j,x,y,m),(j,i,y,x,inv)):
            arc=(u,v,s,s+n,t-s,f,len(arcs));arcs.append(arc);adjacency[u].append(arc)
    extras=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCHOR for h in passages]
    nc=0
    for i,j in itertools.combinations(range(len(maps)),2):
        if extras[i] or extras[j]:
            f,g=maps[i],maps[j]
            for x in f.keys() & g.keys():
                if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:nc+=1
    support=conflicts=0
    for a in arcs:
        for b in adjacency[a[1]]:
            if b[1]==a[0]:continue
            for c in adjacency[b[1]]:
                if c[1]!=a[0] or a[4]+b[4]+c[4]:continue
                lo=max(a[2],b[2]-a[4],c[2]-a[4]-b[4]);hi=min(a[3],b[3]-a[4],c[3]-a[4]-b[4])
                if lo>=hi:continue
                labels=set(bodies[a[0]][lo:hi]);bad=sum(c[5][b[5][a[5][x]]]!=x for x in labels)
                conflicts+=bad
                if not bad:support=max(support,len(labels))
    count=nodes=0;unknown=False
    def walk(root,at,visited,delta,lo,hi,first,prev,depth):
        nonlocal count,nodes,unknown
        nodes+=1
        if nodes>cap:unknown=True;return
        for a in adjacency[at]:
            if a[6]==(prev^1):continue
            low=max(lo,a[2]-delta);high=min(hi,a[3]-delta)
            if low>=high:continue
            if a[1]==root:
                if depth+1<=8 and delta+a[4]==0 and first<(a[6]^1):count+=1
            elif depth+1<8 and a[1]>root and a[1] not in visited:
                walk(root,a[1],visited|{a[1]},delta+a[4],low,high,first,a[6],depth+1)
            if unknown or count>=70:return
    for root in range(len(bodies)):
        for a in adjacency[root]:
            if a[1]>root:walk(root,a[1],{root,a[1]},a[4],a[2],a[3],a[6],a[6],1)
            if unknown or count>=70:break
        if unknown or count>=70:break
    return {'passages':len(passages),'extras':sum(extras),'closures':count,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if count>=70 else 'EXACT','noncommuting':nc,'triangle_agreements':support,'triangle_failures':conflicts,'max_offsets':max((len(x) for x in offsets.values()),default=0)}

def classify(g,hits,opp):
    f=[g['passages']>=18,g['extras']>=13,g['closures']>=69 and g['closure_status']!='UNKNOWN',g['noncommuting']>=119,g['triangle_agreements']>=25 and g['triangle_failures']==0]
    s=sum(hits[:32]); early=sum(hits[:4]); early_n=sum(opp[:4]); late=sum(hits[4:8]); late_n=sum(opp[4:8])
    region='low' if s<45 else 'high' if s>95 else 'inside'
    ep=None if not early_n else early*144<=6*early_n
    lp=None if not late_n else late*144>=8*late_n
    r=region=='inside' and ep is True and lp is True
    j=all(f); offset=g['max_offsets']>=4
    return {'floors':f,'S2':s,'region':region,'early':ep,'late':lp,'early_hits':early,'early_opportunities':early_n,'late_hits':late,'late_opportunities':late_n,'J5':j,'R':r,'C5':j and r,'J6':j and offset,'C6':j and r and offset,'offset':offset}

def score(q):
    if q.get('FAIL'):return {k:q[k] for k in ('trial','id','language','book','FAIL') if k in q}
    h,o=returns(q['S']); g=graph(q['S'],q['H']);return {k:q[k] for k in ('trial','id','language','book')}|g|classify(g,h,o)|{'hits':h,'opportunities':o}

def keybit(v):return 'U' if v is None else str(int(v))

def report(rows):
    d={(x['trial'],x['id']):x for x in rows}
    if len(d)!=len(rows):raise ValueError('duplicate')
    ts=sorted({t for t,a in d})
    if any((t,a) not in d for t in ts for a in ARMS):raise ValueError('missing carrier')
    groups={}; transitions={}
    for lang in ('pooled','en','fi'):
      for arm in ARMS:
        v=[r for r in rows if r['id']==arm and (lang=='pooled' or r['language']==lang)]; valid=[r for r in v if not r.get('FAIL')]
        patterns=collections.Counter();rpatterns=collections.Counter();inside=collections.Counter();outside=collections.Counter(); floors_r=[0]*5;failures=[0]*3
        for x in valid:
            ret=('1' if x['region']=='inside' else '0')+keybit(x['early'])+keybit(x['late'])
            pat=''.join(map(lambda b:str(int(b)),x['floors']))+'/'+x['region']+'/'+keybit(x['early'])+'/'+keybit(x['late'])
            patterns[pat]+=1;rpatterns[ret]+=1;(inside if x['J5'] else outside)[ret]+=1
            for i,b in enumerate(x['floors']):floors_r[i]+=int(b and x['R'])
            if x['J5']:
                for i,b in enumerate((x['region']=='inside',x['early'],x['late'])):failures[i]+=int(b is False)
        n=len(valid); j=sum(x['J5'] for x in valid);r=sum(x['R'] for x in valid);c=sum(x['C5'] for x in valid)
        groups[arm+'/'+lang]={'n':n,'FAIL':len(v)-n,'J5':j,'R':r,'C5':c,'J6':sum(x['J6'] for x in valid),'C6':sum(x['C6'] for x in valid),'C5_per_J5':{'numerator':c,'denominator':j,'rate':c/j if j else None},'C5_per_R':{'numerator':c,'denominator':r,'rate':c/r if r else None},'patterns':dict(patterns),'return_patterns':dict(rpatterns),'return_patterns_within_J5':dict(inside),'return_patterns_outside_J5':dict(outside),'floors_intersect_R':floors_r,'overlapping_return_failures_within_J5':failures,'joint_return':{'00':n-j-r+c,'01':r-c,'10':j-c,'11':c}}
      for orig,null in (('DICE24','DICE24_NULL'),('K0','K0_NULL')):
        pairs=[(d[t,orig],d[t,null]) for t in ts if lang=='pooled' or d[t,orig]['language']==lang]
        pairs=[(a,b) for a,b in pairs if not a.get('FAIL') and not b.get('FAIL')]
        z={field:dict(collections.Counter(str(int(a[field]))+str(int(b[field])) for a,b in pairs)) for field in ('J5','R','C5')}
        z['corner_patterns']=dict(collections.Counter(('original_only' if a['C5'] else 'null_only')+':'+''.join(str(int(v)) for v in a['floors'])+'/'+a['region']+'/'+keybit(a['early'])+keybit(a['late'])+'->'+''.join(str(int(v)) for v in b['floors'])+'/'+b['region']+'/'+keybit(b['early'])+keybit(b['late']) for a,b in pairs if a['C5']!=b['C5']))
        z['n']=len(pairs);transitions[orig+'/'+lang]=z
    return {'groups':groups,'transitions':transitions,'blocks':len(ts)}

def fixtures():
    base={'passages':18,'extras':13,'closures':69,'closure_status':'EXACT','noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'max_offsets':3}
    h=[0]*64;o=[0]*64
    for i in range(8):o[i]=36
    h[0]=6;h[4]=8;h[8]=31
    assert classify(base,h,o)['C5'] and classify(base,h,o)['S2']==45
    for s,expected in ((44,'low'),(45,'inside'),(95,'inside'),(96,'high')):
        hh=h[:];hh[8]=s-14;assert classify(base,hh,o)['region']==expected
    assert not classify(base|{'closures':68},h,o)['J5']
    assert not classify(base|{'closure_status':'UNKNOWN'},h,o)['J5']
    assert not classify(base|{'triangle_failures':1},h,o)['J5']
    assert classify(base,h,[0]*64)['early'] is None
    assert returns([[0,1,2,3],[0,4,5,3]])[0][:4]==[0,1,0,0]
    assert returns([[0,1,2,3],[0,4,5,3]])==events([[0,1,2,3],[0,4,5,3]])
    # disk writer and the actual reporter, including empty language and null FAIL
    rows=[]
    for t in range(4):
        for arm in ARMS:
            x=classify(base,h,o);x.update(trial=t,id=arm,language='en',book='fixture');rows.append(x)
    rows[0]['FAIL']=True
    p=G/'fixture_rows.json';dump(p,rows);a=report(json.loads(p.read_text()));dump(G/'fixture_tables.json',a)
    assert a['groups']['DICE24/en']['FAIL']==1 and a['groups']['DICE24/fi']['C5_per_J5']['rate'] is None
    assert report(list(reversed(rows)))==a
    for broken in (rows+[rows[0]],rows[:-1]):
        try:report(broken)
        except ValueError:continue
        raise AssertionError('bad identities accepted')
    return {'boundary_floor_lag_and_writer':'PASS'}

if __name__=='__main__':
    stamp('before_controls'); result=fixtures();dump(P/'CONTROL_PARTIAL.json',result);stamp('controls_checkpoint')

def replay(q,reverse=False):
    k=q['key'];output=[]
    for seq in (q['S'] if reverse else q['pt']):
        if q['id']=='DICE24':
            deck=[k['D'][v['offset']+i] for v,start in zip(k['voices'],k['initial']) for i in v['mul'][start]]
        else:deck=k['deck'][:];previous=None;spare=min(set(range(83))-set(k['read']))
        out=[]
        for v in seq:
            shown=deck[:]
            if q['id']=='K0' and previous is not None and shown.index(previous) in k['read']:
                p=shown.index(previous);shown[p],shown[spare]=shown[spare],shown[p]
            read=k['read_global'] if q['id']=='DICE24' else k['read']
            if reverse:letter=read.index(shown.index(v));cipher=v;out.append(letter)
            else:letter=v;cipher=shown[read[letter]];out.append(cipher)
            if q['id']=='K0':assert cipher!=previous;previous=cipher
            deck=[deck[x] for x in k['actions'][letter]]
        output.append(out)
    return output

def nullcheck(q,parent):
    r=q['null_receipt'];p=r['P'];assert sorted(p)==list(range(83)) and r['proposals']==2048 and len(r['attempts'])==9 and all(1<=x<=100000 for x in r['attempts'])
    for i,(a,b) in enumerate(zip(parent['S'],q['S'])):
        assert collections.Counter(a)==collections.Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
        opening=max(next((k for k,(x,y) in enumerate(zip(a,s)) if x!=y),min(len(a),len(s))) for j,s in enumerate(parent['S']) if i!=j)
        assert a[:opening+1]==b[:opening+1]
    for h in parent['H']:
        for i,x in ((h['i'],h['start']),(h['j'],h['other_start'])):
            assert q['S'][i][x:x+h['length']]==[p[v] for v in parent['S'][i][x:x+h['length']]]

def controls_real(q):
    lookup={(x['trial'],x['id']):x for x in q}
    out=[]
    for t in (616100015,616100009):
        a=lookup[t,'DICE24'];b=lookup[t,'DICE24_NULL'];assert replay(a)==a['S'] and replay(a,True)==a['pt'];nullcheck(b,a)
        x,y=score(a),score(b); assert x['C5'] and not y['C5'] and x['S2']==45 and x['early_hits']==0 and x['late_hits'] in (9,11)
        out.append({'trial':t,'original':{k:x[k] for k in ('C5','S2','early_hits','late_hits')},'null_C5':y['C5']})
    assert sorted(x['original']['late_hits'] for x in out)==[9,11]
    return out

def graph_fixture():
    b=[[0,1]*12,[2,3]*12,[4,5]*12]
    def h(i,j):
        m=dict(zip(b[i],b[j]));return {'i':i,'j':j,'start':0,'other_start':0,'length':24,'end':24,'other_end':24,'offset':0,'arrows':sorted(map(list,m.items())),'distinct':2,'strength':22,'literal_equalities':0}
    z=graph(b,[h(0,1),h(1,2),h(0,2)])
    assert (z['closures'],z['closure_status'],z['triangle_agreements'],z['triangle_failures'],z['max_offsets'])==(1,'EXACT',2,0,1)
    # Reversing the passage list does not change arc orientations or counts.
    assert graph(b,list(reversed([h(0,1),h(1,2),h(0,2)])))==z
    assert graph(b,[h(0,1),h(1,2),h(0,2)],cap=0)['closure_status']=='UNKNOWN'
    return z

def fixture_population(correlated):
    rows=[]
    for t in range(4):
        for arm in ARMS:
            j=t<2;r=(t<2) if correlated else (t>=2)
            rows.append({'trial':t,'id':arm,'language':'en','book':'fixture','floors':[j,True,True,True,True], 'region':'inside' if r else 'low','early':r,'late':r,'J5':j,'R':r,'C5':j and r,'J6':j,'C6':j and r,'offset':True})
    return rows

def markdown(t):
    lines=['| arm | language | n | J5 | R | C5 | J6 | C6 |','|---|---|---:|---:|---:|---:|---:|---:|']
    for arm in ARMS:
        for lang in ('pooled','en','fi'):
            x=t['groups'][arm+'/'+lang];lines.append('| '+arm+' | '+lang+' | '+' | '.join(str(x[k]) for k in ('n','J5','R','C5','J6','C6'))+' |')
    return '\n'.join(lines)+'\n'

def writer(rows,path):
    path.mkdir(parents=True,exist_ok=True);z=report(rows);dump(path/'tables.json',z);(path/'report.md').write_text(markdown(z));return z

def extended_controls(q):
    fixture=graph_fixture(); x=fixture_population(True);y=fixture_population(False)
    tx=writer(x,G/'control_a');ty=writer(y,G/'control_b')
    for arm in ARMS:
        a=tx['groups'][arm+'/pooled'];b=ty['groups'][arm+'/pooled']
        assert (a['J5'],a['R'],a['C5'])==(2,2,2) and (b['J5'],b['R'],b['C5'])==(2,2,0)
        assert a['C5_per_J5']=={'numerator':2,'denominator':2,'rate':1.0} and b['C5_per_R']=={'numerator':0,'denominator':2,'rate':0.0}
        assert a['return_patterns']=={'111':2,'000':2} and b['return_patterns']=={'000':2,'111':2}
    assert json.loads((G/'control_a/tables.json').read_text())==tx
    assert writer(list(reversed(x)),G/'control_reordered')==tx and (G/'control_a/report.md').read_text()==(G/'control_reordered/report.md').read_text()
    for val in (False,True):
        v=[dict(r,J5=val,R=val,C5=val,J6=val,C6=val) for r in x]
        g=report(v)['groups']['DICE24/en'];assert (g['J5'],g['R'],g['C5'])==((4 if val else 0),)*3
        if not val:assert g['C5_per_J5']['rate'] is None and g['C5_per_R']['rate'] is None
    bad=[dict(v) for v in x];bad[1]={'trial':0,'id':'DICE24_NULL','language':'en','FAIL':True}
    assert report(bad)['groups']['DICE24_NULL/en']['FAIL']==1
    corners=controls_real(q)
    # A true original-only corner must reverse to a null-only corner under role exchange.
    d={(v['trial'],v['id']):v for v in q};ss=[]
    for t in (616100015,616100009):
        for arm in ARMS:ss.append(score(d[t,arm]))
    forward=report(ss)['transitions']['DICE24/pooled']['C5'];swapped=[dict(v,id={'DICE24':'DICE24_NULL','DICE24_NULL':'DICE24'}.get(v['id'],v['id'])) for v in ss]
    backward=report(swapped)['transitions']['DICE24/pooled']['C5']
    assert all(forward.get(k,0)==backward.get(k[::-1],0) for k in ('00','01','10','11'))
    for field in ('J5','R','C5'):
        f=report(ss)['transitions']['DICE24/pooled'][field]; b=report(swapped)['transitions']['DICE24/pooled'][field]
        assert all(f.get(k,0)==b.get(k[::-1],0) for k in ('00','01','10','11'))
    return {'status':'INCOMPLETE','graph_fixture':fixture,'corners':corners,'two_populations':'PASS','empty_and_failure':'PASS','role_reversal':'PASS','uncompleted_required_controls':['overlap endpoint and graph conflict fixtures','actual defective reducer injections','budget and repeated-control-failure guard']}

def fault_controls():
    base={'passages':18,'extras':13,'closures':69,'closure_status':'EXACT','noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'max_offsets':3}
    h=[0]*64;o=[0]*64
    for i in range(8):o[i]=36
    h[0]=6;h[4]=8;h[8]=31
    rows=fixture_population(True)
    # These are deliberately defective implementations, exercised against fixed answers.
    def sequential():
        r=report(rows);g=r['groups']['DICE24/pooled'];g['overlapping_return_failures_within_J5']=[2,0,0];return g['overlapping_return_failures_within_J5']
    def bad_denominator():
        g=report(rows)['groups']['DICE24/pooled'];return g['C5_per_J5']['numerator']/128
    def bad_lag():
        a,b=[[0,1,2,3],[0,4,5,3]]; p=1;return [int(a[p+i]==b[p+i]) for i in range(2)]
    def bad_roles():
        v=[dict(r,id={'DICE24':'DICE24_NULL','DICE24_NULL':'DICE24'}.get(r['id'],r['id'])) for r in rows]
        # Asymmetric known pair, so reversal is observable.
        for r in v:
            if r['trial']==0 and r['id']=='DICE24':r['C5']=False
        return report(v)['transitions']['DICE24/pooled']['C5'].get('10',0)
    tests={
      'sequential_attribution':lambda:sequential()==[0,0,0],
      'fixed_128_denominator':lambda:bad_denominator()==1.0,
      'off_by_one_lag':lambda:bad_lag()==[0,1],
      'swapped_roles':lambda:bad_roles()==1,
      'ignored_conflicts':lambda:classify(base|{'triangle_failures':0},h,o)['J5']==classify(base|{'triangle_failures':1},h,o)['J5'],
      'ignored_unknown':lambda:classify(base|{'closure_status':'EXACT'},h,o)['J5']==classify(base|{'closure_status':'UNKNOWN'},h,o)['J5'],
      'offset_in_J5':lambda:(classify(base,h,o)['J5'] and base['max_offsets']>=4)==True,
    }
    for name,fn in tests.items():
        if fn():raise AssertionError('injected defective reducer survived: '+name)
    # Conditions that must stop a pilot/census gate.
    gate=admit
    assert gate(True,3000,9000) and not gate(False,3000,9000) and not gate(True,5401,9000) and not gate(True,3000,2999)
    return {'rejected':list(tests),'budget_control_failures':'PASS'}

def injection_controls():
    base={'passages':18,'extras':13,'closures':69,'closure_status':'EXACT','noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'max_offsets':3}
    h=[0]*64;o=[0]*64
    for i in range(8):o[i]=36
    h[0]=6;h[4]=8;h[8]=31
    pop=fixture_population(False)
    def correct_checker(reducer,classifier,lagger):
        g=reducer(pop)['groups']['DICE24/pooled']
        assert g['overlapping_return_failures_within_J5']==[2,2,2]
        assert g['C5_per_J5']['denominator']==2
        assert classify(base,h,o)['J5'] and classifier(base,h,o)['J5']
        assert not classifier(base|{'triangle_failures':1},h,o)['J5']
        assert not classifier(base|{'closure_status':'UNKNOWN'},h,o)['J5']
        assert lagger([[0,1,2,3],[0,4,5,3]])[0][:2]==[0,1]
        asym=fixture_population(True)
        next(x for x in asym if x['trial']==0 and x['id']=='DICE24_NULL')['C5']=False
        assert reducer(asym)['transitions']['DICE24/pooled']['C5'].get('10')==1
    correct_checker(report,classify,returns)
    def sequential(rows):
        z=report(rows)
        for arm in ARMS:
          for lang in ('pooled','en','fi'):
            counts=[0,0,0]
            for x in rows:
                if x['id']==arm and (lang=='pooled' or x['language']==lang) and not x.get('FAIL') and x['J5']:
                    for i,v in enumerate((x['region']=='inside',x['early'],x['late'])):
                        if v is False:counts[i]+=1;break
            z['groups'][arm+'/'+lang]['overlapping_return_failures_within_J5']=counts
        return z
    def denom(rows):
        z=report(rows)
        for g in z['groups'].values():g['C5_per_J5']['denominator']=128
        return z
    def swap(rows):
        return report([dict(x,id={'DICE24':'DICE24_NULL','DICE24_NULL':'DICE24'}.get(x['id'],x['id'])) for x in rows])
    def no_conflicts(g,h,o):return classify(g|{'triangle_failures':0},h,o)
    def no_unknown(g,h,o):return classify(g|{'closure_status':'EXACT'},h,o)
    def offset_joint(g,h,o):
        x=classify(g,h,o);x['J5'] &= x['offset'];return x
    def lag_off(bodies):
        h,o=returns(bodies);return [0]+h[:-1],[0]+o[:-1]
    injections={'sequential_attribution':(sequential,classify,returns),'fixed_denominator':(denom,classify,returns),'swapped_roles':(swap,classify,returns),'ignored_conflicts':(report,no_conflicts,returns),'ignored_unknown':(report,no_unknown,returns),'offset_in_joint':(report,offset_joint,returns),'off_by_one_lag':(report,classify,lag_off)}
    for name,args in injections.items():
        try:correct_checker(*args)
        except AssertionError:continue
        raise AssertionError('defect passed actual checker: '+name)
    return list(injections)

basic_report=report
def report(rows):
    import random
    z=basic_report(rows);d={(x['trial'],x['id']):x for x in rows};ts=sorted({t for t,a in d});rng=random.Random(63420261030)
    for group,g in z['groups'].items():
        n=g['n'];t=g['joint_return'];a,b,c,e=t['11'],t['10'],t['01'],t['00']
        g['covariance']=(a/n-(a+b)*(a+c)/n**2) if n else None
        g['odds_ratio']=(a*e/(b*c)) if b*c else None
        g['odds_ratio_status']='finite' if b*c else 'undefined_zero_cross_product'
    for lang in ('pooled','en','fi'):
        valid=[t for t in ts if all(not d[t,a].get('FAIL') for a in ARMS) and (lang=='pooled' or d[t,'DICE24']['language']==lang)]
        strata=[[t for t in valid if d[t,'DICE24']['language']==l] for l in ('en','fi')]
        for orig,null in (('DICE24','DICE24_NULL'),('K0','K0_NULL')):
            target=z['transitions'][orig+'/'+lang];target['paired_uncertainty']={}
            for field in ('J5','R','C5'):
                if not valid:target['paired_uncertainty'][field]=None;continue
                vals=[]
                for _ in range(2000):
                    sample=[rng.choice(s) for s in strata for i in range(len(s))]
                    vals.append(sum(int(d[t,orig][field])-int(d[t,null][field]) for t in sample)/len(sample))
                vals.sort();target['paired_uncertainty'][field]={'difference':sum(int(d[t,orig][field])-int(d[t,null][field]) for t in valid)/len(valid),'percentile95':[vals[49],vals[1949]],'resamples':2000,'method':'within-language whole-block bootstrap'}
    return z

def endpoints_control():
    b=[[0,1]*24,[2,3]*24,[4,5]*24]
    def span(i,j,start):
        m=dict(zip(b[i][start:start+24],b[j][start:start+24]))
        return {'i':i,'j':j,'start':start,'other_start':start,'length':24,'end':start+24,'other_end':start+24,'offset':0,'arrows':sorted(map(list,m.items())),'distinct':2,'strength':22,'literal_equalities':0}
    spans=[span(0,1,0),span(1,2,0),span(0,2,24)]
    z=graph(b,spans);assert z['closures']==0 and z['triangle_agreements']==0
    bad=span(0,2,0);bad['arrows']=[[0,5],[1,4]]
    try:graph(b,[span(0,1,0),span(1,2,0),bad])
    except AssertionError:return {'touching_endpoints_do_not_overlap':True,'contradictory_arrow_rejected':True}
    raise AssertionError('bad map accepted')

def admit(control_ok,forecast,remaining):
    return control_ok and forecast<=5400 and forecast<=remaining
