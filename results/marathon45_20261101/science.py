print('M45_ENTRY', flush=True)
import faulthandler, signal, os, sys
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent
for k in ('TMPDIR','TEMP','TMP'): os.environ[k]=str(BASE/'generated/tmp')
os.environ['XDG_CACHE_HOME']=str(BASE/'generated/cache')
os.environ['NOITA_DATA_ROOT']=str(BASE/'generated/unused')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[k]='1'
import json, hashlib, itertools, collections, copy, time, resource
from functools import lru_cache
PHYSICAL=0

def wire(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def sha(x): return hashlib.sha256(x).hexdigest()
def put(p,x): p.write_bytes(wire(x)+b'\n')
def pattern(seq):
    seen={}; return [seen.setdefault(x,len(seen)) for x in seq]
def name(n,rev,x): return n-1-x if rev else x

def source_words(): return [()]+list(itertools.product(range(2),repeat=3))
def specs():
    out=[]
    for key in range(128):
        for model in ('P','F'):
            for w in source_words():
                out.append(dict(id='S1/t/%03d/%s/%s'%(key,model,''.join(map(str,w))),screen=1,n=3,a=2,key=key,rev=0,model=model,source=list(w),initial=0,kind='body'))
    for seed in (82901,82902):
        for rev in (0,1):
            for model in ('P','F'):
                for w in source_words():
                    out.append(dict(id='S1/n/%d/%d/%s/%s'%(seed,rev,model,''.join(map(str,w))),screen=1,n=83,a=27,key=seed,rev=rev,model=model,source=list(w),initial=0,kind='body'))
    packets=[(0,0)+b+(0,0,0) for b in itertools.product(range(2),repeat=2)]
    for n in (3,4,5,83):
        for rev in (0,1):
            for model in ('D','R'):
                for kind,ws in (('body',source_words()),('packet',packets)):
                    for i,w in enumerate(ws):
                        out.append(dict(id='S2/%d/%d/%s/%s/%d'%(n,rev,model,kind,i),screen=2,n=n,a=2,key=0,rev=rev,model=model,source=list(w),initial=0,kind=kind))
                for initial in range(n):
                    for a in range(2):
                        out.append(dict(id='S2/%d/%d/%s/edge/%d/%d'%(n,rev,model,initial,a),screen=2,n=n,a=2,key=0,rev=rev,model=model,source=[a],initial=initial,kind='edge'))
    assert len(out)==3344
    return out

@lru_cache(maxsize=None)
def images(n,a,key,model,address,prev):
    allowed=[x for x in range(n) if x!=prev]
    if n==3:
        if model=='P':
            idx=(1<<len(address))-1
            for i,b in enumerate(address): idx+=b << (len(address)-1-i)
        else:
            t,p=address; idx=0 if t==0 else 1+3*(t-1)+p
        if (key>>idx)&1: allowed.reverse()
    else:
        allowed.sort(key=lambda x:(sha(wire([key,model,list(address),x])),x))
    ans=tuple(allowed[:a]); assert len(ans)==a and len(set(ans))==a and prev not in ans
    return ans

def address_A(model,history,t,p): return tuple(history) if model=='P' else (t,p)
def emit_A(s,src):
    global PHYSICAL; PHYSICAL+=1
    p=s['initial']; h=[]; out=[]; trace=[]; n=s['n']; rev=s['rev']
    for t,a in enumerate(src):
        if s['screen']==1:
            adr=address_A(s['model'],h,t,p)
            q=images(n,s['a'],s['key'],s['model'],adr,p)[a]
        else:
            adr=[t,p]; step=(1,2 if s['model']=='D' else n-1)[a]; q=(p+step)%n
        out.append(name(n,rev,q)); trace.append([name(n,rev,p),list(adr),name(n,rev,q)])
        p=q; h.append(a)
    return out,trace

def decode_A(s,out):
    p=s['initial']; h=[]; n=s['n']; rev=s['rev']
    for t,y in enumerate(out):
        q=name(n,rev,y)
        if s['screen']==1:
            adr=address_A(s['model'],h,t,p); a=images(n,s['a'],s['key'],s['model'],adr,p).index(q)
        else:
            diff=(q-p)%n; a=(1,2 if s['model']=='D' else n-1).index(diff)
        h.append(a); p=q
    return h

def prefix_B(node):
    # Heap node0 is epsilon; binary(node+1) after leading1 is its input prefix.
    return tuple(int(c) for c in bin(node+1)[3:])

def transition_B(s,t,node,p):
    n=s['n']
    if s['screen']==2:
        cycle=list(range(p,n))+list(range(p))
        return (cycle[1],cycle[2] if s['model']=='D' else cycle[-1]),[t,p]
    adr=prefix_B(node) if s['model']=='P' else (t,p)
    if n==3:
        slot=node if s['model']=='P' else (0 if t==0 else 1+(t-1)*n+p)
        bit=(s['key']//(2**slot))%2
        # Physical scan/rank selection rather than A's reversed allowed list.
        table=[]
        for letter in range(2):
            rank=letter^bit
            for label in range(n):
                if label==p: continue
                if rank==0: table.append(label); break
                rank-=1
        return tuple(table),list(adr)
    return images(n,s['a'],s['key'],s['model'],tuple(adr),p),list(adr)

def emit_B(s,src):
    global PHYSICAL; PHYSICAL+=1
    n=s['n']; p=s['initial']; node=0; out=[]; trace=[]
    for t,a in enumerate(src):
        table,adr=transition_B(s,t,node,p)
        q=table[a]; before=name(n,s['rev'],p); after=name(n,s['rev'],q)
        trace.append([before,adr,after]); out.append(after)
        node=2*node+1+a; p=q
    return out,trace

def decode_B(s,out):
    p=s['initial']; node=0; source=[]
    for t,y in enumerate(out):
        table,_=transition_B(s,t,node,p)
        inverse={name(s['n'],s['rev'],q):a for a,q in enumerate(table)}
        a=inverse[y]; source.append(a); p=table[a]; node=2*node+1+a
    return source

def audit_row(s,row):
    global PHYSICAL; PHYSICAL+=1
    n=s['n']; rev=s['rev']; p=s['initial']; decoded=[]
    assert row['spec']==s and len(row['output'])==len(s['source'])
    assert len(row['trace'])==len(s['source'])
    for t,(a,y,tr) in enumerate(zip(s['source'],row['output'],row['trace'])):
        assert isinstance(y,int) and 0<=y<n
        coord=name(n,rev,y)
        if s['screen']==1:
            adr=tuple(s['source'][:t]) if s['model']=='P' else (t,p)
            injection=images(n,s['a'],s['key'],s['model'],adr,p)
        else:
            adr=(t,p)
            # Independent physical neighbour walks, not a modular difference.
            successor=0 if p+1==n else p+1
            second=0 if successor+1==n else successor+1
            predecessor=n-1 if p==0 else p-1
            injection=(successor,second if s['model']=='D' else predecessor)
        assert len(injection)==s['a'] and len(set(injection))==s['a'] and p not in injection
        assert coord==injection[a] and coord!=p
        decoded.append(injection.index(coord))
        assert tr==[name(n,rev,p),list(adr),y]
        p=coord
    assert decoded==s['source']==row['decoded']
    assert row['reencrypted']==row['output']
    expected=pattern(row['output'][-2:]) if s['screen']==1 and len(s['source'])==3 else (pattern(row['output'][4:7]) if s['kind']=='packet' else [])
    assert row['protected']==expected
    if expected: assert expected==list(range(len(expected)))
    if s['screen']==2 and s['kind']=='packet': assert row['output'][:2]==[name(n,rev,1),name(n,rev,2)]

def summarize_A(rows):
    s1={}; by={}
    for model in ('P','F'):
        hist={}
        for r in rows:
            s=r['spec']
            if s['screen']==1 and s['n']==3 and s['model']==model and len(s['source'])==3:
                w=''.join(map(str,s['source'])); h=hist.setdefault(w,collections.Counter()); h[','.join(map(str,r['output']))]+=1
                by[(model,s['key'],w)]=r['output']
        different=coal=joint=third=0
        for key in range(128):
            x=by[(model,key,'000')]; y=by[(model,key,'100')]
            different+=x[0]!=y[0]; coal+=x[1]==y[1]; third+=x[2]==y[2]; joint+=(x[1]==y[1] and x[2]==y[2])
        s1[model]=dict(hist={k:dict(sorted(v.items())) for k,v in sorted(hist.items())},first_different=different,second_equal=coal,third_equal=third,joint=joint)
    s2={}
    for n in (3,4,5,83):
        for rev in (0,1):
            for model in ('D','R'):
                mat=[[0]*n for _ in range(n)]
                for r in rows:
                    s=r['spec']
                    if s['screen']==2 and s['n']==n and s['rev']==rev and s['model']==model and s['kind']=='edge': mat[name(n,rev,s['initial'])][r['output'][0]]+=1
                s2['%d/%d/%s'%(n,rev,model)]=dict(matrix=mat,oneway=sum(mat[x][y]>0 and mat[y][x]==0 for x in range(n) for y in range(n)),symmetric=all(mat[x][y]==mat[y][x] for x in range(n) for y in range(n)),row_sums=list(map(sum,mat)),column_sums=[sum(mat[x][y] for x in range(n)) for y in range(n)])
    return dict(S1=s1,S2=s2,body_rows=len(rows),screen_rows=[sum(r['spec']['screen']==i for r in rows) for i in (1,2)])

def summarize_B(rows):
    indexed={r['spec']['id']:r for r in rows}
    s1={}
    for model in ('P','F'):
        counts={}
        for w in itertools.product('01',repeat=3):
            text=''.join(w); outputs=[indexed['S1/t/%03d/%s/%s'%(k,model,text)]['output'] for k in range(128)]
            keys=sorted(set(tuple(o) for o in outputs)); counts[text]={','.join(map(str,k)):sum(tuple(o)==k for o in outputs) for k in keys}
        pairs=[(indexed['S1/t/%03d/%s/000'%(k,model)]['output'],indexed['S1/t/%03d/%s/100'%(k,model)]['output']) for k in range(128)]
        s1[model]=dict(hist=counts,first_different=len([1 for x,y in pairs if x[0]!=y[0]]),second_equal=len([1 for x,y in pairs if x[1]==y[1]]),third_equal=len([1 for x,y in pairs if x[2]==y[2]]),joint=len([1 for x,y in pairs if x[1:]==y[1:]]))
    s2={}
    for n in (3,4,5,83):
        for rev in (0,1):
            for model in ('D','R'):
                edges=collections.Counter()
                for initial,a in itertools.product(range(n),range(2)):
                    r=indexed['S2/%d/%d/%s/edge/%d/%d'%(n,rev,model,initial,a)]
                    edges[(name(n,rev,initial),r['output'][0])]+=1
                matrix=[[edges[x,y] for y in range(n)] for x in range(n)]
                one=sum(v>0 and edges[y,x]==0 for (x,y),v in list(edges.items()))
                s2['%d/%d/%s'%(n,rev,model)]=dict(matrix=matrix,oneway=one,symmetric=matrix==[list(z) for z in zip(*matrix)],row_sums=[sum(r) for r in matrix],column_sums=[sum(z) for z in zip(*matrix)])
    return dict(S1=s1,S2=s2,body_rows=len(rows),screen_rows=[len([r for r in rows if r['spec']['screen']==i]) for i in (1,2)])

def success(summary):
    assert summary['body_rows']==3344 and summary['screen_rows']==[2376,968]
    for model,joint in (('P',16),('F',32)):
        s=summary['S1'][model]
        assert len(s['hist'])==8 and all(len(h)==8 and set(h.values())=={16} for h in s['hist'].values())
        assert (s['first_different'],s['second_equal'],s['joint'])==(128,32,joint)
    for n in (3,4,5,83):
        for rev in (0,1):
            for model in ('D','R'):
                r=summary['S2']['%d/%d/%s'%(n,rev,model)]
                expected=0 if model=='R' or n==3 else (4 if n==4 else 2*n)
                assert r['oneway']==expected and r['symmetric']==(expected==0)
                assert r['row_sums']==[2]*n and r['column_sums']==[2]*n
    return True

def finalizer(obj):
    if obj['state']!='EXACT': return dict(status='INCOMPLETE',S1='UNKNOWN',S2='UNKNOWN')
    try: success(obj['summary'])
    except (AssertionError,KeyError,TypeError): return dict(status='FAILED_CONTROL',S1='UNKNOWN',S2='UNKNOWN')
    return dict(status='CONSTRUCTIVE_SCREEN_COMPLETE',S1='SAME_MARGINAL_DIFFERENT_INTERVENTION',S2='UNIFORM_DOES_NOT_IMPLY_DETAILED_BALANCE')

def render(obj,decision):
    return b'# Marathon45 physical synthetic report\n\n```json\n'+wire(dict(decision=decision,summary=obj['summary'],state=obj['state'],rows=obj['rows']))+b'\n```\n'
def parse_report(raw):
    prefix=b'# Marathon45 physical synthetic report\n\n```json\n'; suffix=b'\n```\n'
    assert raw.startswith(prefix) and raw.endswith(suffix)
    return json.loads(raw[len(prefix):-len(suffix)])

def consumer(obj,decision,raw,engine,physical=False):
    recipe=specs(); rows=obj['rows']
    assert len(rows)==len(recipe)
    assert [r['spec'] for r in rows]==recipe
    assert len({r['spec']['id'] for r in rows})==len(recipe)
    for s,r in zip(recipe,rows):
        if physical: audit_row(s,r)
        else:
            # Fault routes compare full rows to an independently built baseline.
            assert r['decoded']==s['source'] and r['reencrypted']==r['output']
    computed=(summarize_B if engine=='A' else summarize_A)(rows)
    assert obj['summary']==computed
    parsed=parse_report(raw)
    assert parsed['rows']==rows and parsed['summary']==computed and parsed['state']==obj['state']
    assert parsed['decision']==decision
    if obj['state']!='EXACT':
        assert decision==dict(status='INCOMPLETE',S1='UNKNOWN',S2='UNKNOWN')
        return 'VALID_INCOMPLETE'
    # Independent decision checks, without calling the production finalizer.
    s= computed['S1']; assert s['P']['joint']==16 and s['F']['joint']==32
    assert s['P']['hist']==s['F']['hist']
    for h in list(s['P']['hist'].values())+list(s['F']['hist'].values()): assert len(h)==8 and sum(h.values())==128 and min(h.values())==max(h.values())==16
    assert all(v['oneway']==(0 if k.endswith('/R') or k.startswith('3/') else (4 if k.startswith('4/') else (10 if k.startswith('5/') else 166))) for k,v in computed['S2'].items())
    assert decision['status']=='CONSTRUCTIVE_SCREEN_COMPLETE'
    assert decision['S1']=='SAME_MARGINAL_DIFFERENT_INTERVENTION' and decision['S2']=='UNIFORM_DOES_NOT_IMPLY_DETAILED_BALANCE'
    return 'PASS'

def build(engine):
    emit,decode=(emit_A,decode_A) if engine=='A' else (emit_B,decode_B)
    rows=[]
    for s in specs():
        output,trace=emit(s,s['source']); decoded=decode(s,output); replay,_=emit(s,decoded)
        protected=pattern(output[-2:]) if s['screen']==1 and len(output)==3 else (pattern(output[4:7]) if s['kind']=='packet' else [])
        rows.append(dict(spec=s,output=output,trace=trace,decoded=decoded,reencrypted=replay,protected=protected))
    summary=(summarize_A if engine=='A' else summarize_B)(rows)
    return dict(state='EXACT',rows=rows,summary=summary)

def seal_run(out,engine):
    out.mkdir(parents=True,exist_ok=False); before=PHYSICAL
    obj=build(engine); put(out/'OBJECT.json',obj)
    obj=json.loads((out/'OBJECT.json').read_bytes())
    decision=finalizer(obj); put(out/'DECISION.json',decision)
    raw=render(obj,decision); (out/'REPORT.md').write_bytes(raw)
    outcome=consumer(obj,decision,raw,engine,physical=True)
    put(out/'CONSUMER.json',dict(result=outcome,physical_rows=PHYSICAL-before,descendants=0))
    pins={p.name:dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in sorted(out.iterdir())}
    put(out/'SEAL.json',pins)
    return obj,decision

def reject_route(obj,baseline,engine,mutation):
    changed=copy.deepcopy(obj); decision=None; raw=None
    mutation(changed)
    # Round-trip actual serialization. No stale hashes are used for detection.
    changed=json.loads(wire(changed)); decision=finalizer(changed); raw=render(changed,decision)
    return changed,decision,raw

def controls(out):
    out.mkdir(parents=True,exist_ok=False)
    a,da=seal_run(out/'A','A'); b,db=seal_run(out/'B','B')
    assert wire(a)==wire(b) and da==db
    fixtures=[]
    def physical_equal(x): assert x['rows']==b['rows']
    def route(label,mut,stage='object'):
        obj=copy.deepcopy(a); dec=None; raw=None
        if stage=='object':
            mut(obj); obj=json.loads(wire(obj)); dec=finalizer(obj); raw=render(obj,dec)
        else:
            dec=finalizer(obj); raw=render(obj,dec)
            if stage=='decision': mut(dec); raw=render(obj,dec)
            else: raw=mut(raw)
        detected=False; reason=''
        try:
            # Complete oracle comparison is separate from the shared formatter.
            physical_equal(obj)
            consumer(obj,dec,raw,'A',physical=False)
        except (AssertionError,ValueError,KeyError,IndexError,TypeError) as e:
            detected=True; reason=type(e).__name__
        fixtures.append(dict(fault=label,detected=detected,stage=stage,reason=reason))
        assert detected,label
    route('omitted physical row',lambda x:x['rows'].pop())
    route('duplicate source row',lambda x:x['rows'].__setitem__(1,copy.deepcopy(x['rows'][0])))
    nonempty=next(i for i,r in enumerate(a['rows']) if r['output'])
    route('false decoded source',lambda x:x['rows'][nonempty]['decoded'].__setitem__(0,1-x['rows'][nonempty]['decoded'][0]))
    route('false ensemble equivalence',lambda x:x['summary']['S1']['P'].__setitem__('joint',32))
    packet=next(i for i,r in enumerate(a['rows']) if r['spec']['n']==5 and r['spec']['kind']=='packet')
    def broken_block(x):
        r=x['rows'][packet]; r['output'][6]=r['output'][4]; r['reencrypted']=r['output'][:]; r['protected']=pattern(r['output'][4:7]); x['summary']=summarize_A(x['rows'])
    route('physical failed protected isomorph',broken_block)
    route('false protected annotation',lambda x:x['rows'][packet].__setitem__('protected',[0,1,0]))
    def suppressed(x):
        r=x['rows'][nonempty]; r['output'][0]=(r['output'][0]+1)%3; r['reencrypted']=r['output'][:]
    route('suppressed physical discrepancy with old conclusion',suppressed)
    route('false final conclusion',lambda x:x.__setitem__('S1','EQUIVALENT'),'decision')
    route('truncated actual report',lambda raw:raw[:-8],'report')
    def report_omit(raw):
        p=parse_report(raw); p['rows'].pop(); return b'# Marathon45 physical synthetic report\n\n```json\n'+wire(p)+b'\n```\n'
    route('omitted actual rendered row',report_omit,'report')
    route('wrong feedback address',lambda x:x['rows'][nonempty]['trace'][0].__setitem__(1,[99,99]))
    route('omitted zero matrix entry',lambda x:x['summary']['S2']['83/0/D']['matrix'][0].pop(0))
    route('false symmetric flow',lambda x:x['summary']['S2']['83/0/D'].__setitem__('symmetric',True))
    for state in ('CAP','NO_VALUE'):
        def forced(raw,state=state):
            p=parse_report(raw); p['state']=state; return b'# Marathon45 physical synthetic report\n\n```json\n'+wire(p)+b'\n```\n'
        route(state+' as exact report',forced,'report')
    legal=[]
    for state in ('CAP','NO_VALUE'):
        o=copy.deepcopy(a); o['state']=state; d=finalizer(o); result=consumer(o,d,render(o,d),'A',False)
        legal.append(dict(state=state,result=result))
    # Authenticate naming covariance on full native S1 and S2 traces, not metadata.
    ix={r['spec']['id']:r for r in a['rows']}; cov=0
    for r in a['rows']:
        s=r['spec']
        if s['rev']!=0: continue
        twin=dict(s); twin['rev']=1
        if s['screen']==1:
            if s['n']!=83: continue
            twinid=s['id'].replace('/%d/0/'%s['key'],'/%d/1/'%s['key'])
        else: twinid=s['id'].replace('/%d/0/'%s['n'],'/%d/1/'%s['n'])
        other=ix[twinid]
        assert other['output']==[s['n']-1-v for v in r['output']]
        assert pattern(other['output'])==pattern(r['output']); cov+=1
    assert a['summary']['S2']['3/0/D']['matrix']==a['summary']['S2']['3/0/R']['matrix']
    receipt=dict(status='PASS',faults=fixtures,legal_incomplete=legal,naming_physical_comparisons=cov,retained_N3_alias=True,physical_rows=PHYSICAL,descendants=0)
    put(out/'CONTROLS.json',receipt)
    return receipt

def pilot_claims(a_path,b_path,out):
    a=json.loads((a_path/'OBJECT.json').read_bytes()); b=json.loads((b_path/'OBJECT.json').read_bytes())
    assert wire(a)==wire(b)
    records=[]
    for claim in ('equal_joint','native_symmetric'):
        x=copy.deepcopy(a)
        if claim=='equal_joint': x['summary']['S1']['P']['joint']=32
        else: x['summary']['S2']['83/0/D']['symmetric']=True
        d=finalizer(x); raw=render(x,d); rejected=False
        try: consumer(x,d,raw,'A',False)
        except (AssertionError,KeyError,ValueError): rejected=True
        records.append(dict(claim=claim,rejected=rejected))
        assert rejected
    put(out,dict(status='PASS',exact_full_domain=True,claims=records,physical_rows=PHYSICAL))

def main():
    args=sys.argv[1:]; mode=args[0]
    if mode=='waitsignal':
        ready=Path(args[1]); signal.signal(signal.SIGTERM,lambda *_:sys.exit(23)); ready.write_text('ready')
        while True: signal.pause()
    elif mode=='run':
        out=Path(args[2]); obj,d=seal_run(out,args[1]); print(json.dumps(dict(status=d,physical=PHYSICAL)),flush=True)
    elif mode=='controls': print(json.dumps(controls(Path(args[1]))),flush=True)
    elif mode=='pilot-claims': pilot_claims(Path(args[1]),Path(args[2]),Path(args[3]))
    else: raise ValueError(mode)
    put(BASE/'generated/worker_last.json',dict(cpu=time.process_time(),physical_rows=PHYSICAL,descendants=0))
if __name__=='__main__': main()
