"""C: independent candidate-based physical inverse and entire-report semantics."""
from common import config_id, construct

def label(c,p):
    if c['name']==0: return p
    return (pow(p,3,c['N'])+7)%c['N']
def d(c,a): return (3+11*a)%(c['N']-1)+1
_coords={}
def coord_table(c,m):
    key=(c['N'],c['A'],c['name'])
    if key not in _coords:
        _coords[key]={label(c,j):j for j in range(c['N'])}
        m.add(labels=4*c['N']+4*c['A'])
    return _coords[key]

def advance(screen,c,p,s,a):
    if screen==1:
        j=3-a if c['law']=='SWAP' and p==d(c,0) and a in (1,2) else a
        return (p+d(c,j))%c['N'],0
    digit=(a-s)%c['A'] if c['law']=='DIFF' else a
    return (p+digit+1)%c['N'],a

def encode(screen,c,source,m,mutant='none'):
    assert mutant=='none'
    m.add(occ=1,labels=2); state=(0,0); path=[[0,0]]; result=[]
    for a in source:
        m.add(labels=6,transitions=1)
        if not 0<=a<c['A']: result.append(-1); path.append([-1,-1]); continue
        state=advance(screen,c,*state,a); path.append(list(state)); result.append(label(c,state[0]))
    return result,path

def decode(screen,c,wire,m):
    m.add(occ=1,labels=2); state=(0,0); source=[]
    coords=coord_table(c,m)
    for y in wire:
        choices=[]
        for a in range(c['A']):
            nxt=advance(screen,c,*state,a); m.add(labels=3,transitions=1)
            if label(c,nxt[0])==y: choices.append((a,nxt))
        if len(choices)==1:
            a,state=choices[0]; source.append(a)
        else:
            source.append(-1); state=(coords.get(y,state[0]),state[1])
    return source

def learn(c,cal,m):
    sequence=[label(c,0)]
    for item in cal:
        if item['kind']=='anchor': sequence.extend(item['wire'])
    step=[None]*c['A']; step[0]=1
    for a in range(1,c['A']):
        value=next(x['wire'][0] for x in cal if x['kind']=='probe' and x['source']==[a])
        step[a]=sequence.index(value) if value in sequence else -1
    # Native C atlas lookup scans at most N for each singleton; explicitly paid.
    m.add(labels=3*c['N']+3*c['A']+2*c['A']*c['N'])
    return sequence,step,{v:j for j,v in enumerate(sequence)}

def unlearn(c,wire,key,m):
    m.add(occ=1,labels=2); atlas,step,index=key; p=0; source=[]
    for y in wire:
        q=index.get(y,-1); matches=[]
        for a in range(c['A']):
            m.add(labels=2,transitions=1)
            if q>=0 and (p+step[a])%c['N']==q: matches.append(a)
        source.append(matches[0] if len(matches)==1 else -1); p=q
    return source

def relearn(c,source,key,m):
    m.add(occ=1,labels=2); atlas,step,_=key; p=0; result=[]
    for a in source:
        m.add(labels=4,transitions=1)
        if a<0 or a>=c['A']: result.append(-1); continue
        p=(p+step[a])%c['N']; result.append(atlas[p])
    return result

def observe(screen,rows,status,m):
    out=dict(rows=len(rows),events=sum(len(r['source']) for r in rows),empty=sum(not r['source'] for r in rows),inverse_bad=0,replay_bad=0,doubles=0,local_bad=0,decisions={})
    for r in rows:
        m.add(occ=1,rows=1,labels=16*len(r['source']),pairs=max(0,len(r['wire'])-1))
        if list(r['decoded'])!=list(r['source']): out['inverse_bad']+=1
        if list(r['replay'])!=list(r['wire']): out['replay_bad']+=1
        for i in range(1,len(r['wire'])): out['doubles']+=r['wire'][i]==r['wire'][i-1]
        if screen==1 and (r['learned']!=r['source'] or r['learned_replay']!=r['wire']): out['local_bad']+=1
    ids=sorted({config_id(r['cfg']) for r in rows})
    for gid in ids:
        rr=[r for r in rows if config_id(r['cfg'])==gid]; m.add(incidences=len(rows))
        if screen==1:
            mismatch=sum(r['learned']!=r['source'] or r['learned_replay']!=r['wire'] for r in rr)
            out['decisions'][gid]='STATEFUL_COUNTERFEIT' if mismatch else 'ADDITIVE'
        else:
            u=[r for r in rr if r['kind']=='WU']; v=[r for r in rr if r['kind']=='WV']
            value='UNTESTED'
            if u and v:
                wire_equal=all(a==b for a,b in zip(u[0]['wire'][-8:],v[0]['wire'][-8:]))
                source_distinct=u[0]['source'][-8:]!=v[0]['source'][-8:]
                value='COLLISION' if wire_equal and source_distinct else 'LOCAL'
            out['decisions'][gid]=value
    if status=='INCOMPLETE': out['verdict']='INCOMPLETE'
    elif out['inverse_bad']+out['replay_bad']+out['doubles']: out['verdict']='FAIL'
    else: out['verdict']='PASS'
    return out

def consume(screen,parsed,ss,status,scope,m):
    if parsed['errors']:
        return dict(valid=False,complete=False,parser_errors=parsed['errors'],semantic_rows=0,physical_bad=0,source_bad=0,errors=['parse'],empty_retained=0,unaffected=0)
    errors=[]; actual=parsed['rows']; expected=construct(screen,ss,__import__(__name__),m)
    m.add(rows=len(actual)+len(expected))
    if parsed['meta']!=dict(screen=screen,scope=scope,status=status): errors.append('meta-status')
    by={}; duplicate=0
    for r in actual:
        if r['id'] in by: duplicate+=1
        by[r['id']]=r
    if duplicate: errors.append('duplicate')
    if set(by)!={r['id'] for r in expected}: errors.append('domain')
    physical=source=empty=unchanged=0
    physical_fields=['wire','states','decoded','replay']+(['learned','learned_replay'] if screen==1 else [])
    for r in expected:
        m.add(occ=1)
        got=by.get(r['id'])
        if got is None: continue
        m.add(labels=32*len(r['source'])+24)
        if any(got.get(k)!=r[k] for k in physical_fields): physical+=1
        else: unchanged+=1
        if got.get('decoded')!=r['source']: source+=1
        if got!=r and all(got.get(k)==r[k] for k in physical_fields): errors.append('source-or-row-metadata')
        if not r['source'] and got==r: empty+=1
    if physical: errors.append('physical-law')
    if source: errors.append('source-inverse')
    self_summary=observe(screen,actual,status,m)
    if parsed['summary']!=self_summary: errors.append('observer-decision-report')
    true_summary=observe(screen,expected,status,m)
    if parsed['summary']!=true_summary: errors.append('expected-summary')
    return dict(valid=not errors,complete=status=='COMPLETE',parser_errors=[],semantic_rows=len(expected),physical_bad=physical,source_bad=source,errors=sorted(set(errors)),empty_retained=empty,unaffected=unchanged)
