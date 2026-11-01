"""C: literal independent reconstruction; imports no recipe, A or B kernel."""
import itertools

def scan(value,m):
    m.add('scalar',1)
    if isinstance(value,dict):
        for k,v in value.items(): m.add('scalar',1); scan(v,m)
    elif isinstance(value,list):
        for v in value: scan(v,m)

def compare(x,y,m,path='',errors=None):
    if errors is None: errors=[]
    m.add('scalar',1)
    if type(x)!=type(y): errors.append(path+':type'); return errors
    if isinstance(x,dict):
        if x.keys()!=y.keys(): errors.append(path+':keys')
        for k in x.keys()&y.keys(): compare(x[k],y[k],m,path+'/'+k,errors)
    elif isinstance(x,list):
        if len(x)!=len(y): errors.append(path+':length')
        for i,(a,b) in enumerate(zip(x,y)): compare(a,b,m,path+'/'+str(i),errors)
    elif x!=y: errors.append(path+':value')
    return errors

def specifications(m):
    for n,a in [(5,3),(83,27),(83,30)]:
        words=[]
        if n==5:
            for length in [0,1,2]:
                for word in itertools.product([0,1,2],repeat=length):
                    words.append(('tiny'+str(length)+':'+''.join(str(x) for x in word),list(word),None,None))
        else:
            for i,word in enumerate([[],[0],[1],[2],[a-1],[0,1],[1,0],[0,1,2,2,1,0]]):
                words.append(('native'+str(i),word,None,None))
        h=0
        while h*(a-1)<n: h+=1; m.add('coord',1)
        # Independently use quotient/remainder rather than greedy subtraction.
        quotient,remainder=divmod(n,a-1)
        wrap=[a-1]*quotient+([remainder] if remainder else [])
        assert len(wrap)==h
        for role,diffs in [('zero',[0]*h),('wrap',wrap)]:
            source=[sum(diffs[:i+1])%a for i in range(h)]
            source+=([sum(diffs)%a]*8)
            m.add('coord',h*h+8)
            words.append(('witness:'+role,source,'wrapN',role))
        for name in ['identity','cubic']:
            for law in ['DIFF','DIRECT']:
                for recipe,source,pair,role in words:
                    m.add('occ',1); m.add('coord',len(source))
                    yield dict(id=f'N{n}/A{a}/{name}/{law}/{recipe}',N=n,A=a,name=name,
                               law=law,recipe=recipe,pair=pair,role=role,source=source)

def expected_row(spec,mode,m):
    n,a=spec['N'],spec['A']; word=spec['source']; diff=spec['law']=='DIFF'
    names=list(range(n)) if spec['name']=='identity' else [(x*x*x+7)%n for x in range(n)]
    assert sorted(names)==list(range(n)); m.add('coord',n*n) # upper bound includes inverse lookup
    ps=0; ss=0; bs=[]; qs=[]; ys=[]; st=[]
    for x in word:
        digit=(x-ss)%a if diff else x
        if diff and mode=='M1': digit=(x+ss)%a
        if not diff and mode=='M2': digit=(x+1)%a
        dest=(ps+digit+1)%n
        st.append([ss,ps,x,dest]); bs.append(digit); qs.append(dest); ys.append(names[dest])
        ss=x; ps=dest; m.add('occ',1); m.add('coord',20)
    # Literal inverse: list.index, no A dictionary or B power inverse.
    ip=0; isrc=0; iw=[]; ib=[]; ist=[]; valid=True
    for label in ys:
        q=names.index(label); digit=(q-ip-1)%n; valid=valid and digit<a
        x=(isrc+digit)%a if diff else digit
        ist.append([isrc,ip,x,q]); iw.append(x); ib.append(digit); isrc=x; ip=q
        m.add('occ',1); m.add('coord',n+20)
    # Original-rule replay of the ACTUAL inverse, not the planted word.
    rp=0; rs=0; rb=[]; rq=[]; ry=[]; rst=[]
    for x in iw:
        digit=(x-rs)%a if diff else x; dest=(rp+digit+1)%n
        rst.append([rs,rp,x,dest]); rb.append(digit); rq.append(dest); ry.append(names[dest])
        rs=x; rp=dest; m.add('occ',1); m.add('coord',20)
    orig=[]; prev=0
    for x in word:
        orig.append((x-prev)%a if diff else x); prev=x; m.add('coord',4)
    obs={'inverse':valid and iw==word,'replay':ry==ys,'nodouble':all(ys[i]!=ys[i-1] for i in range(1,len(ys))),
         'original_action':orig==bs}
    m.add('occ',2); m.add('coord',10*len(word))
    return dict(spec=spec,physical=dict(b=bs,q=qs,y=ys,state=st),
                inverse=dict(source=iw,b=ib,state=ist,valid=valid),
                replay=dict(b=rb,q=rq,y=ry,state=rst),observer=obs)

def expected_report(mode,m,scope='full'):
    rows=[expected_row(s,mode,m) for s in specifications(m)] if scope=='full' else []
    pairs=[]
    for n,a in [(5,3),(83,27),(83,30)]:
        for name in ['cubic','identity']:
            for law in ['DIFF','DIRECT']:
                if scope!='full': continue
                byrole={r['spec']['role']:r for r in rows if r['spec']['N']==n and r['spec']['A']==a and r['spec']['name']==name and r['spec']['law']==law and r['spec']['pair']=='wrapN'}
                z,w=byrole['zero'],byrole['wrap']; h=len(z['spec']['source'])-8
                pairs.append(dict(N=n,A=a,name=name,law=law,h=h,clocks=list(range(h+1,h+9)),
                                  wire_equal=z['physical']['y'][h:]==w['physical']['y'][h:],
                                  source_different=z['spec']['source'][h:]!=w['spec']['source'][h:]))
                m.add('occ',1); m.add('coord',100*len(rows)+1000)
    pairs.sort(key=lambda r:(r['N'],r['A'],r['name'],r['law']))
    summary=dict(rows=len(rows),events=sum(len(x['spec']['source']) for x in rows),
                 epsilon=sum(len(x['spec']['source'])==0 for x in rows),
                 bad=sum(any(not f for f in x['observer'].values()) for x in rows),
                 inverse_bad=sum(not x['observer']['inverse'] for x in rows),
                 action_bad=sum(not x['observer']['original_action'] for x in rows),
                 replay_bad=sum(not x['observer']['replay'] for x in rows),
                 doubles=sum(not x['observer']['nodouble'] for x in rows))
    m.add('occ',8*len(rows)); m.add('coord',8*len(rows))
    verdict='INCOMPLETE' if scope!='full' else ('PHYSICAL_SOURCE_ERROR' if summary['bad'] else 'VALID')
    return dict(mode=mode,scope=scope,completion='COMPLETE' if scope=='full' else 'INCOMPLETE',
                verdict=verdict,rows=rows,pairs=pairs,summary=summary)

def check(report,mode,m,scope='full'):
    scan(report,m) # THIRD entire parser/consumer traversal: explicitly paid
    expected=expected_report(mode,m,scope)
    errors=compare(expected,report,m)
    # Additional physical/source checks for full mutants, with ORIGINAL expectations.
    diagnostics=dict(source_errors=0,coordinate_errors=0,label_errors=0,action_errors=0,
                     replay_errors=0,original_source_replay_errors=0,unchanged_rows=0,epsilon_rows=0,named={})
    if scope=='full':
        for row in expected['rows']:
            spec=row['spec']; source=spec['source']; n=spec['N']; a=spec['A']; law=spec['law']; name=spec['name']
            base=expected_row(spec,'original',m)
            per={}
            for key,left,right in [
                ('source_errors',source,row['inverse']['source']),
                ('coordinate_errors',base['physical']['q'],row['physical']['q']),
                ('label_errors',base['physical']['y'],row['physical']['y']),
                ('action_errors',base['physical']['b'],row['physical']['b'])]:
                count=sum(x!=y for x,y in zip(left,right)); diagnostics[key]+=count; per[key]=count
            diagnostics['replay_errors']+=int(not row['observer']['replay'])
            diagnostics['original_source_replay_errors']+=int(base['physical']['y']!=row['physical']['y'])
            diagnostics['unchanged_rows']+=int(row==base)
            diagnostics['epsilon_rows']+=int(not source)
            tag=f'N{n}/A{a}/{name}/{law}'
            total=diagnostics['named'].setdefault(tag,dict(source_errors=0,coordinate_errors=0,label_errors=0,action_errors=0))
            for k,v in per.items(): total[k]+=v
            # Independent mutant equations; explicitly both namings.
            for i,x in enumerate(source):
                if mode=='M1' and law=='DIFF': want=(x+2*sum(source[:i]))%a
                elif mode=='M2' and law=='DIRECT': want=(x+1)%a
                else: want=x
                if row['inverse']['source'][i]!=want: errors.append('mutant source equation')
                if mode=='M2' and law=='DIRECT':
                    delta=(i+1-a*sum(v==a-1 for v in source[:i+1]))%n
                    if (row['physical']['q'][i]-base['physical']['q'][i])%n!=delta: errors.append('M2 coordinate equation')
                if mode=='M1' and law=='DIFF':
                    delta=sum(x-y for x,y in zip(row['physical']['b'][:i+1],base['physical']['b'][:i+1]))%n
                    if (row['physical']['q'][i]-base['physical']['q'][i])%n!=delta: errors.append('M1 coordinate equation')
                m.add('coord',len(source)+20)
            m.add('occ',1); m.add('coord',10*len(source))
        if mode=='original':
            if any(not p['source_different'] or p['wire_equal']!=(p['law']=='DIFF') for p in expected['pairs']): errors.append('witness law')
            if expected['summary']!={'rows':140,'events':468,'epsilon':12,'bad':0,'inverse_bad':0,'action_bad':0,'replay_bad':0,'doubles':0}: errors.append('domain totals')
        else:
            if not all(diagnostics[k]>0 for k in ('source_errors','coordinate_errors','label_errors','action_errors','original_source_replay_errors')): errors.append('mutant lacks actual effect')
            if diagnostics['epsilon_rows']!=12 or diagnostics['unchanged_rows']<70: errors.append('unchanged/epsilon loss')
    return dict(ok=not errors,errors=errors,summary=expected['summary'],diagnostics=diagnostics,
                semantic='complete' if scope=='full' else 'incomplete')
