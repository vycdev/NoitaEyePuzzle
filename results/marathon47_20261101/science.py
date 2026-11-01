"""Frozen M47 engines, complete reporting, parser, final consumer and faults."""
print('M47_SCIENCE_ENTRY', flush=True)
import faulthandler, signal, os, sys
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k]='1'
for k in ('TMPDIR','TEMP','TMP'): os.environ[k]=str(BASE/'generated/tmp')
os.environ['XDG_CACHE_HOME']=str(BASE/'generated/cache')
import json, hashlib, itertools, time, resource, copy
resource.setrlimit(resource.RLIMIT_CPU,(10,11))
M=dict(observations=0,transitions=0,pairs=0,incidences=0,graphs=0,
       parser_consumer=0,primitive_labels=0,row_envelope=0,bytes_written=0)

def obs(): M['observations']+=1
def tick(n=1): M['transitions']+=n; M['primitive_labels']+=n
def coords(x):
    if isinstance(x,list): return sum(coords(v) for v in x)
    if isinstance(x,dict): return sum(coords(v) for k,v in x.items() if k in ('rows','source','wire','decoded','replay','image','second_wire','second_image'))
    return int(isinstance(x,int))
def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'))
def write(path,x):
    data=(x if isinstance(x,str) else canonical(x)+'\n').encode()
    path.write_bytes(data); M['bytes_written']+=len(data); M['primitive_labels']+=coords(x) if not isinstance(x,str) else 0
def pin(path): return dict(bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
def name(q,n,k): return q if not k else n-1-q

def words(k,l,alg):
    if alg=='A':
        out=[()]; level=[()]
        for _ in range(l):
            level=[v+(a,) for v in level for a in range(k)]; out.extend(level)
        return out
    if alg=='B': return [v for t in range(l+1) for v in itertools.product(range(k),repeat=t)]
    out=[]
    for t in range(l+1):
        for z in range(k**t):
            a=[0]*t
            for j in range(t-1,-1,-1): a[j]=z%k; z//=k
            out.append(tuple(a))
    return out

def sources(screen,a,alg,mode):
    if mode=='micro': return [(),(0,),(1,0,0),(0,1,2,2)]
    if mode in ('empty','zero'): return [()]
    if screen=='S1':
        out=words(3,2,alg)+[v+(2,2,2,2) for v in words(2,3,alg) if len(v)==3]
        if a>3: out.append((a-1,))
    elif a==3: out=words(3,3,alg)
    else: out=[(),(0,),(1,),(2,),(a-1,),(1,0,0),(1,0,1),(1,1,0),(1,1,1)]
    return sorted(out)

def recipes(screen,alg,mode='full'):
    cells=[(7,3)] if mode!='full' else [(7,3),(83,27),(83,30)]
    laws=['FULL','B1'] if screen=='S1' else ['GOOD','BAD']
    return [dict(screen=screen,n=n,a=a,name=k,law=law,source=list(w))
            for n,a in cells for k in (0,1) for law in laws
            for w in sources(screen,a,alg,mode)]

def key(r): return canonical({k:r[k] for k in ('screen','n','a','name','law','source')})

def stack_a(r,seq,inverse=False,fault='none'):
    obs(); n,a,k,law=r['n'],r['a'],r['name'],r['law']; st=[]; p=0; out=[]
    for x in seq:
        t=st[-1] if st else 0
        if inverse:
            q=name(x,n,k); v=(q-p)%n-1-a*t; p=q; out.append(v)
        else:
            v=x; p=(p+1+v+a*t)%n; out.append(name(p,n,k))
        tick()
        if v in (0,1):
            bit=1-v if fault=='M1' and law=='FULL' and not inverse else v
            st.append(bit)
            if law=='B1': st=st[-1:]
        elif v==2 and st:
            if fault=='M2' and law=='FULL' and not inverse: st.pop(0)
            else: st.pop()
    return out

def stack_b(r,seq,inverse=False):
    obs(); n,a,k,law=r['n'],r['a'],r['name'],r['law']; z=0; depth=0; p=0; out=[]
    perm=list(range(n)) if k==0 else list(reversed(range(n)))
    for x in seq:
        top=(z&1) if depth else 0
        if inverse:
            q=perm.index(x); v=(q-p)%n-1-a*top; p=q; out.append(v)
        else:
            v=x; q=(p+1+v+a*top)%n; out.append(perm[q]); p=q
        if v==0 or v==1:
            z=2*z+v; depth+=1
            if law=='B1': z&=1; depth=1
        elif v==2 and depth: z//=2; depth-=1
        tick()
    return out

def stack_c(r,seq,inverse=False):
    obs(); n,a,k,law=r['n'],r['a'],r['name'],r['law']; st=(); p=0; out=[]
    for x in seq:
        top=next(iter(st),0)
        if inverse:
            q=x if k==0 else n-1-x
            matches=[]
            for candidate in range(a):
                tick()
                if (p+1+candidate+a*top)%n==q: matches.append(candidate)
            v=matches[0] if len(matches)==1 else -1; out.append(v); p=q
        else:
            v=x; p=(p+1+v+a*top)%n; out.append(p if k==0 else n-1-p); tick()
        if v in (0,1): st=(v,)+st; st=st[:1] if law=='B1' else st
        elif v==2: st=st[1:]
    return out

def update(s,v,law): return s^(v>=2) if law=='GOOD' else int(v==1)
def swap(v,s): return 1-v if s and v in (0,1) else v

def reciprocal_a(r,seq,inverse=False,fault='none'):
    obs(); n,k,law=r['n'],r['name'],r['law']; s=0; p=0; out=[]; image=[]
    for x in seq:
        if inverse:
            q=name(x,n,k); b=(q-p)%n-1; p=q; v=swap(b,s); out.append(v)
            u=b if fault=='M2' and law=='BAD' else v
            s=update(s,u,law)
        else:
            v=x; b=swap(v,s); p=(p+1+b)%n; out.append(name(p,n,k)); image.append(b)
            s=update(s,v,'BAD' if fault=='M1' and law=='GOOD' else law)
        tick()
    return out if inverse else (out,image)

def reciprocal_b(r,seq,inverse=False):
    obs(); n,k,law=r['n'],r['name'],r['law']; perm=list(range(n)) if not k else list(range(n-1,-1,-1))
    if inverse:
        physical=[0]+[perm.index(x) for x in seq]
        transformed=[(v-u)%n-1 for u,v in zip(physical,physical[1:])]
        state=0; result=[]
        for b in transformed:
            v=(1-b if state and b<2 else b); result.append(v)
            state=(state+int(v>=2))%2 if law=='GOOD' else int(v==1); tick()
        return result
    src=list(seq)
    states=[sum(v>=2 for v in src[:i])%2 if law=='GOOD' else int(i>0 and src[i-1]==1) for i in range(len(src))]
    image=[1-v if s and v in (0,1) else v for s,v in zip(states,src)]
    coord=list(itertools.accumulate([1+v for v in image],lambda p,d:(p+d)%n))
    tick(len(src)); return [perm[v%n] for v in coord],image

def reciprocal_c(r,seq,inverse=False):
    obs(); n,a,k,law=r['n'],r['a'],r['name'],r['law']; s=0; p=0; out=[]; image=[]
    for x in seq:
        if inverse:
            q=x if k==0 else n-1-x; options=[]
            for v in range(a):
                b=(1-v) if s==1 and v<=1 else v; tick()
                if (p+1+b)%n==q: options.append(v)
            v=options[0] if len(options)==1 else -1; p=q; out.append(v)
        else:
            v=x; b=(1-v) if s==1 and v<=1 else v
            p=(p+b+1)%n; out.append(p if k==0 else n-1-p); image.append(b); tick()
        if law=='GOOD':
            if v>=2: s=1-s
        else: s=1 if v==1 else 0
    return out if inverse else (out,image)

def make_row(r,alg,fault='none',oracle=False):
    row=copy.deepcopy(r); src=row['source']; screen=r['screen']
    if screen=='S1':
        fn={'A':stack_a,'B':stack_b,'C':stack_c}[alg]
        enc=lambda seq: fn(r,seq,False,fault) if alg=='A' else fn(r,seq)
        dec=lambda seq: fn(r,seq,True) if alg!='A' else fn(r,seq,True)
        wire=enc(src); decoded=dec(wire); replay=wire[:] if oracle else enc(decoded)
    else:
        fn={'A':reciprocal_a,'B':reciprocal_b,'C':reciprocal_c}[alg]
        enc=lambda seq: fn(r,seq,False,fault) if alg=='A' else fn(r,seq)
        dec=lambda seq: fn(r,seq,True,fault) if alg=='A' else fn(r,seq,True)
        wire,image=enc(src); decoded=dec(wire)
        replay=wire[:] if oracle else enc(decoded)[0]
        second_wire,second_image=enc(image)
        row.update(image=image,second_wire=second_wire,second_image=second_image,reciprocal=(second_image==src))
    reset=name(0,r['n'],r['name'])
    no_double=all(x!=y for x,y in zip([reset]+wire,wire))
    row.update(wire=wire,decoded=decoded,replay=replay,valid=(decoded==src and replay==wire),no_double=no_double)
    return row

def summary(rows):
    result=dict(rows=len(rows),empty=sum(not r['source'] for r in rows),inverse_failures=sum(not r['valid'] for r in rows),
                double_failures=sum(not r['no_double'] for r in rows),changed_pairs=0,matched_pairs=0,
                opening_failures=0,adjacent_partition_failures=0,good_reciprocal_failures=0,bad_nonreciprocal=0,bad_100=0)
    paired={}
    for r in rows:
        M['parser_consumer']+=1
        kk=canonical({k:r[k] for k in ('screen','n','a','name','source')})
        paired.setdefault(kk,{})[r['law']]=r
        if r['screen']=='S2':
            result['good_reciprocal_failures']+=int(r['law']=='GOOD' and not r['reciprocal'])
            result['bad_nonreciprocal']+=int(r['law']=='BAD' and not r['reciprocal'])
            result['bad_100']+=int(r['law']=='BAD' and r['source']==[1,0,0] and not r['reciprocal'])
    cells={}
    for group in paired.values():
        if len(group)!=2: continue
        x,y=list(group.values()); M['pairs']+=1; M['primitive_labels']+=len(x['wire'])+len(y['wire'])
        result['matched_pairs']+=1; different=(x['wire']!=y['wire']); result['changed_pairs']+=different
        cell=str((x['n'],x['a'],x['name'])); cells[cell]=cells.get(cell,0)+different
        if x['screen']=='S2' and x['wire']:
            result['opening_failures']+=int(x['wire'][0]!=y['wire'][0])
        result['adjacent_partition_failures']+=sum((a==b)!=(c==d) for a,b,c,d in zip(x['wire'],x['wire'][1:],y['wire'],y['wire'][1:]))
    result['changed_by_cell']=cells
    return result

def decision(s,screen,status,mode):
    if status=='INCOMPLETE': return 'INCOMPLETE'
    failed=s['inverse_failures']+s['double_failures']+s['opening_failures']+s['adjacent_partition_failures']
    if screen=='S2': failed+=s['good_reciprocal_failures']
    if mode=='full':
        if screen=='S1': failed+=sum(v==0 for v in s['changed_by_cell'].values())+int(len(s['changed_by_cell'])!=6)
        else: failed+=int(s['bad_100']!=6)
    return 'FAIL' if failed else 'PASS'

def payload(screen,rows,mode,status='COMPLETE'):
    s=summary(rows); return dict(screen=screen,mode=mode,status=status,summary=s,decision=decision(s,screen,status,mode),rows=rows)

def render(p):
    head={k:v for k,v in p.items() if k!='rows'}
    return '# Marathon47 complete production report\n\n'+canonical(head)+'\n\n| index | complete physical row |\n|---|---|\n'+''.join('| '+str(i)+' | '+canonical(row)+' |\n' for i,row in enumerate(p['rows']))+'\nEND COMPLETE REPORT\n'

def parse(report):
    # Parse ENTIRE report before any physical oracle or expected summary.
    lines=report.splitlines(); M['parser_consumer']+=len(lines)
    if len(lines)<8 or lines[0]!='# Marathon47 complete production report' or lines[1]!='' or lines[3]!='' or lines[4]!='| index | complete physical row |' or lines[5]!='|---|---|' or lines[-2]!='' or lines[-1]!='END COMPLETE REPORT':
        raise ValueError('ENTIRE_REPORT_FORMAT')
    head=json.loads(lines[2]); rows=[]
    for i,line in enumerate(lines[6:-2]):
        prefix='| '+str(i)+' | '
        if not line.startswith(prefix) or not line.endswith(' |'): raise ValueError('ROW_FORMAT')
        rows.append(json.loads(line[len(prefix):-2]))
    head['rows']=rows; M['primitive_labels']+=coords(head)
    return head

def consume(report):
    try: p=parse(report)
    except (ValueError,KeyError,TypeError,json.JSONDecodeError) as e:
        return dict(verdict='REJECT',parser_complete=False,reason=str(e),mismatched_rows=0,checked_rows=0,checks=0)
    screen,mode,status=p.get('screen'),p.get('mode'),p.get('status')
    if screen not in ('S1','S2') or mode not in ('full','micro','empty','zero') or status not in ('COMPLETE','INCOMPLETE'):
        return dict(verdict='REJECT',parser_complete=True,reason='DOMAIN',mismatched_rows=0,checked_rows=0,checks=0)
    if status=='INCOMPLETE':
        ok=p==payload(screen,[],mode,'INCOMPLETE')
        return dict(verdict='VALID_INCOMPLETE' if ok else 'REJECT',parser_complete=True,reason='CAP',mismatched_rows=0,checked_rows=0,checks=1)
    expected_recipes=recipes(screen,'C',mode); expected=[make_row(r,'C',oracle=True) for r in expected_recipes]
    expected.sort(key=key); actual=p['rows']; maps={}; duplicates=0
    for r in actual:
        kk=key(r)
        if kk in maps: duplicates+=1
        maps[kk]=r
    mismatch=0; checks=0; details=[]
    for e in expected:
        r=maps.get(key(e)); checks+=len(e); M['parser_consumer']+=len(e)
        M['primitive_labels']+=coords(e)+(coords(r) if r else 0)
        if r!=e: mismatch+=1; details.append(dict(id=key(e),fields=[k for k in e if r is None or r.get(k)!=e[k]]))
    s=summary(actual); expect_summary=summary(expected)
    metadata_ok=(p['summary']==s and p['decision']==decision(s,screen,status,mode))
    complete=(len(actual)==len(expected) and not duplicates and set(maps)==set(map(key,expected)))
    # The lawful expected decision/whole-rule pilot is checked as well as every row.
    exact_summary=(s==expect_summary)
    verdict='ACCEPT' if complete and metadata_ok and exact_summary and not mismatch and p['decision']=='PASS' else 'REJECT'
    return dict(verdict=verdict,parser_complete=True,mismatched_rows=mismatch,checked_rows=len(expected),checks=checks,
                duplicates=duplicates,domain_complete=complete,metadata_ok=metadata_ok,exact_summary=exact_summary,
                summary=s,expected_summary=expect_summary,first_mismatches=details[:8])

def finalize(out,p,report_fault=None):
    report=render(p)
    if report_fault=='omit_report':
        lines=report.splitlines(); del lines[6]; report='\n'.join(lines)+'\n'
    elif report_fault=='truncate_report': report=report[:-25]
    c=consume(report)
    # Fixed row envelope pays all route/report copies including zero/omitted rows.
    n=max(len(p['rows']),c.get('checked_rows',0)); M['row_envelope']+=1024*n
    out.mkdir(parents=True,exist_ok=False)
    write(out/'SEMANTIC.json',p); write(out/'DECISION.json',{k:p[k] for k in ('status','decision','summary')})
    write(out/'REPORT.md',report)
    try: parsed=parse(report)
    except ValueError as e: parsed=dict(parse_error=str(e))
    write(out/'PARSED.json',parsed); write(out/'CONSUMER.json',c)
    seals={f:pin(out/f) for f in ('SEMANTIC.json','DECISION.json','REPORT.md','PARSED.json','CONSUMER.json')}
    write(out/'SEAL.json',seals)
    return c

def controls(out):
    out.mkdir(parents=True,exist_ok=False); outcomes=[]
    for screen in ('S1','S2'):
        rs=[make_row(r,'A') for r in recipes(screen,'A','micro')]; rs.sort(key=key)
        base=payload(screen,rs,'micro')
        for tag in ('baseline','empty','zero','incomplete'):
            if tag=='baseline': p=copy.deepcopy(base)
            elif tag=='incomplete': p=payload(screen,[],'micro','INCOMPLETE')
            else:
                p=payload(screen,[r for r in copy.deepcopy(rs) if not r['source']],tag)
            c=finalize(out/(screen+'_'+tag),p)
            expected='VALID_INCOMPLETE' if tag=='incomplete' else 'ACCEPT'
            outcomes.append(dict(screen=screen,route=tag,expected=expected,actual=c['verdict'],pass_=c['verdict']==expected))
        for tag in ('missing','duplicate','empty_omit','inverse','summary','decision','cap_complete','omit_report','truncate_report'):
            p=copy.deepcopy(base)
            if tag=='missing': p['rows'].pop()
            elif tag=='duplicate': p['rows'].append(copy.deepcopy(p['rows'][0]))
            elif tag=='empty_omit': p['rows']=[r for r in p['rows'] if r['source']]
            elif tag=='inverse':
                r=next(r for r in p['rows'] if r['source']); r['decoded'][0]=(r['decoded'][0]+1)%r['a']
            elif tag=='summary': p['summary']['double_failures']+=1
            elif tag=='decision': p['decision']='FAIL'
            elif tag=='cap_complete': p=payload(screen,[],'micro','COMPLETE')
            c=finalize(out/(screen+'_'+tag),p,tag)
            outcomes.append(dict(screen=screen,route=tag,expected='REJECT',actual=c['verdict'],pass_=c['verdict']=='REJECT',parser_complete=c['parser_complete']))
    write(out/'CONTROL_SUMMARY.json',outcomes)
    return all(x['pass_'] for x in outcomes)

def run(alg,out,fault):
    out.mkdir(parents=True,exist_ok=False); outcomes={}
    for screen in ('S1','S2'):
        rs=[make_row(r,alg,fault) for r in recipes(screen,alg)]; rs.sort(key=key)
        p=payload(screen,rs,'full'); c=finalize(out/screen,p)
        outcomes[screen]=dict(summary=p['summary'],consumer=c)
    write(out/'RESULT.json',outcomes)
    expected='ACCEPT' if fault=='none' else 'REJECT'
    return all(v['consumer']['verdict']==expected and (fault=='none' or v['consumer']['mismatched_rows']>0) and v['consumer']['checked_rows']==(260 if s=='S1' else 232) for s,v in outcomes.items())

def main():
    if sys.argv[1]=='probe':
        ready=Path(sys.argv[2]); ready.write_text('ready\n')
        signal.signal(signal.SIGTERM,lambda *_:sys.exit(23))
        signal.pause(); return
    mode=sys.argv[1]; out=Path(sys.argv[2]); t=time.process_time()
    if mode=='controls': ok=controls(out)
    else: ok=run(sys.argv[3],out,sys.argv[4])
    M['labels']=max(M['primitive_labels'],M['row_envelope']); M['cpu']=time.process_time()-t
    write(out/'METERS.json',M)
    assert M['observations']<=5000 and M['labels']<=600000 and M['transitions']<=2000000 and M['bytes_written']<=100000000,'METER_BOUND'
    print(canonical(dict(ok=ok,meters=M)),flush=True)
    if not ok: raise SystemExit(1)
if __name__=='__main__': main()
