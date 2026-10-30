#!/usr/bin/env python3
"""Owned step485 paired experiment; no historical driver is executed."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import sys,json,time,datetime,hashlib,itertools,inspect,importlib.util,multiprocessing,copy,math,shutil
from pathlib import Path
sys.dont_write_bytecode=True
from physical_audit import audit,replay,legal_actions
from certificate_checker import assignment_check,semantic_auxiliary,complete_check
from variant_485 import add_selectors,transition
R=Path(__file__).resolve().parent; G=R/'generated'; G.mkdir(exist_ok=True)
os.environ['TMPDIR']=str(G/'tmp');os.environ['XDG_CACHE_HOME']=str(G/'cache')
START=datetime.datetime.fromisoformat('2026-10-30T04:39:39+00:00')
LIMIT=14400; RESERVE=1200; CAP=300; SEED=485
ARMS=('baseline','variant'); MAIN=list(range(485100000,485100008))
spec=importlib.util.spec_from_file_location('owned_baseline274',R/'baseline_274.py')
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)

def dump(p,x):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def read(p):return json.loads(p.read_text())
def digest(p):
    h=hashlib.sha256();size=0
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b);size+=len(b)
    return {'sha256':h.hexdigest(),'bytes':size}
def clock(stage):
    now=datetime.datetime.now(datetime.timezone.utc);e=(now-START).total_seconds()
    row={'stage':stage,'utc':now.isoformat(),'elapsed_awake_s':e,'reserve_s':RESERVE}
    with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True)
    if e>=LIMIT:raise RuntimeError('four-hour hard limit')
    return e

# Byte-identical baseline scientific source, with common instrumentation.
BASE=inspect.getsource(B._solve)
BUILD_NEEDLE=' build=time.monotonic()-t0;sol=Cadical195(bootstrap_with=clauses);t1=time.monotonic()'
assert BASE.count(BUILD_NEEDLE)==1
COMMON=BASE.replace(BUILD_NEEDLE,''' build=time.monotonic()-t0
 if BUILD_ONLY:return {'clauses':clauses,'pool':pool,'initial':initial,'ls':ls,'var':var,'build_s':build}
 ts=time.monotonic()
 if CNF_PATH is not None:write_cnf(CNF_PATH,pool.top,clauses)
 serialization=time.monotonic()-ts
 ts=time.monotonic();sol=Cadical195(bootstrap_with=clauses);sol.configure({'seed':SEED});load=time.monotonic()-ts;t1=time.monotonic()''')
COMMON=COMMON.replace("'clauses':len(clauses)}))","'clauses':len(clauses),'serialization_s':serialization,'load_s':load}))")
COMMON=COMMON.replace("'stats':st}","'stats':st,'serialization_s':serialization,'load_s':load}")
COMMON=COMMON.replace(' if status:\n  m=', ' if status:\n  tx=time.monotonic()\n  m=')
COMMON=COMMON.replace(' sol.delete();return out', """ if status:
  out['arm']=ARM;out['full_model']=sol.get_model()
  out['auxiliary']=extract_aux(pool,m,n,len(rs))
  out['extract_s']=time.monotonic()-tx;tc=time.monotonic()
  out['cnf_audit']=complete_check(p,out,{'pool':pool,'clauses':clauses,'initial':initial,'ls':ls})
  out['certificate_s']=time.monotonic()-tc
 sol.delete();return out""")
FANOUT="""    for x in range(n):
     for y in range(n):clauses.append([-prev[x],-var('m',a,x,y),nxt[y]])"""
assert COMMON.count(FANOUT)==1
VARIANT=COMMON.replace(' initial=[[', ' add_selectors(var,exactly,clauses,ls,n)\n initial=[[')
VARIANT=VARIANT.replace(FANOUT, '    transition(var,clauses,prev,nxt,a,(b,c,tick+1),n)')
assert VARIANT!=COMMON and 'exactly(maps)' in VARIANT and 'exactly(nxt)' in VARIANT
SOURCES={'baseline':COMMON,'variant':VARIANT}

def write_cnf(path,n,clauses):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w') as f:
        f.write('p cnf %d %d\n'%(n,len(clauses)))
        for c in clauses:f.write(' '.join(map(str,c))+' 0\n')
def cnf_digest(n,clauses):
    h=hashlib.sha256();size=0
    for line in itertools.chain(['p cnf %d %d\n'%(n,len(clauses))],(' '.join(map(str,c))+' 0\n' for c in clauses)):
        raw=line.encode();h.update(raw);size+=len(raw)
    return {'sha256':h.hexdigest(),'bytes':size}
def extract_aux(pool,model,n,a):
    maps=[[[] for _ in range(n)] for _ in range(a)];rows={};hits={}
    # Never allocate a variable while extracting a frozen pool.
    selectors=[[[] for _ in range(3)] for _ in range(a)] if any(isinstance(pool.obj(i),tuple) and pool.obj(i)[0]=='s' for i in range(1,pool.top+1)) else []
    for i in range(1,pool.top+1):
        obj=pool.obj(i)
        if not isinstance(obj,tuple):continue
        if obj[0]=='m' and i in model:maps[obj[1]][obj[2]].append(obj[3])
        if obj[0]=='s' and i in model:selectors[obj[1]][obj[2]].append(obj[3])
        if obj[0] in ('p','h'):
            dest=rows if obj[0]=='p' else hits;k=obj[1:4];dest.setdefault(k,[])
            if i in model:dest[k].append(obj[4])
    return {'maps':maps,'selectors':selectors,
            'trajectories':[{'body':b,'face':c,'tick':t,'sites':sorted(xs)} for (b,c,t),xs in sorted(rows.items())],
            'hits':[{'body':b,'face':c,'tick':t,'true_roles':sorted(xs)} for (b,c,t),xs in sorted(hits.items())]}
def engine(p,arm,key=None,build_only=False,cnf=None,conn=None,source=None):
    ns=dict(B.__dict__);ns.update(BUILD_ONLY=build_only,CNF_PATH=cnf,SEED=SEED,ARM=arm,write_cnf=write_cnf,extract_aux=extract_aux,complete_check=complete_check,add_selectors=add_selectors,transition=transition)
    exec(compile(source or SOURCES[arm],str(R/'baseline_274.py')+':'+arm,'exec'),ns)
    return ns['_solve'](p,CAP,key,conn)
def packet_check(p):
    assert set(p)=={'n','reads','shuffle','words','cipher'}
    n=p['n'];assert type(n) is int and n>=3
    assert p['reads']==[2*i for i in range(len(p['reads']))] and max(p['reads'])<n
    assert p['shuffle']==list(range(1,n))+[0]
    assert len(p['words'])==len(p['cipher']) and p['words']
    for w,cs in zip(p['words'],p['cipher']):
        assert len(w)==len(cs) and w
        assert all(type(a) is int and 0<=a<len(p['reads']) for a in w)
        assert all(type(c) is int and 0<=c<n for c in cs)
def generate(folder,specs):
    for seed,n,a in specs:
        p,k=B.plant(n,a,seed);packet_check(p);assert [len(w) for w in p['words']]==[40,48,56]
        dump(folder/'solver'/f'packet_{seed}.json',p);dump(folder/'evaluator'/f'answer_{seed}.json',k)
    return {str(s):digest(folder/'solver'/f'packet_{s}.json') for s,_,_ in specs}
def auxiliary_audit(p,o):return semantic_auxiliary(p,o)
def solve_file(pp,arm,op,cap=CAP,supplied=None):
    started=time.monotonic();ctx=multiprocessing.get_context('fork');parent,child=ctx.Pipe(False)
    op.parent.mkdir(parents=True,exist_ok=True);cnf=op.with_suffix('.cnf')
    def work():
        try:
            p=read(pp);packet_check(p);k=read(supplied) if supplied else None
            o=engine(p,arm,k,cnf=cnf,conn=child);o['arm']=arm
            ta=time.monotonic()
            if o['status']=='SAT':
                o['physical']=audit(p,o['key']);assert o['physical']['valid']
                o['auxiliary_audit']=auxiliary_audit(p,o)
            o['cnf']=digest(cnf) if cnf.exists() else None
            o['audit_s']=time.monotonic()-ta+o.get('certificate_s',0)
            child.send(('result',o))
        except BaseException as e:child.send(('error',repr(e)))
        finally:child.close()
    proc=ctx.Process(target=work);proc.start();child.close();info={};o=None;phase='build'
    try:
        while True:
            remain=cap-(time.monotonic()-started)
            if remain<=0:
                o={'status':'UNKNOWN','phase_at_cap':phase,'stats':{},**info};break
            if parent.poll(min(remain,30)):
                try:kind,data=parent.recv()
                except EOFError:break
                if kind=='solving':info=data;phase='search'
                elif kind=='result':o=data;break
                else:o={'status':'ERROR','error':data,'stats':{},**info};break
            elif not proc.is_alive():break
    finally:
        if proc.is_alive():proc.terminate()
        proc.join();parent.close()
    if o is None:o={'status':'INTERRUPTED','stats':{},**info}
    elapsed=time.monotonic()-started
    if elapsed>cap and o['status']=='SAT':o={'status':'UNKNOWN','phase_at_cap':'delivery','stats':{},**info}
    o.update(end_to_end_s=elapsed,cap_s=cap,arm=arm,packet=digest(pp),supplied_key=supplied is not None)
    persisted=time.monotonic();dump(op,o)
    dump(op.with_suffix('.persistence.json'),{'outside_whole_arm_s':time.monotonic()-persisted,'output':digest(op)})
    return o

def fingerprint(k):return json.dumps(k,sort_keys=True,separators=(',',':'))
def projected_fiber(p,arm):
    b=engine(p,arm,build_only=True);sol=B.Cadical195(bootstrap_with=b['clauses']);out=set();n=p['n']
    try:
        while sol.solve():
            m={v for v in sol.get_model() if v>0}
            pos=[next(x for x in range(n) if b['initial'][c][x] in m) for c in range(n)]
            js=[next(j for j in range(len(ls)) if b['var']('a',a,j) in m) for a,ls in enumerate(b['ls'])]
            k={'deck':B.inverse(pos),'actions':[ls[j] for ls,j in zip(b['ls'],js)]}
            assert audit(p,k)['valid'];o={'key':k,'arm':arm,'auxiliary':extract_aux(b['pool'],m,n,len(p['reads'])),'full_model':sol.get_model()};complete_check(p,o,b)
            f=fingerprint(k);assert f not in out;out.add(f)
            sol.add_clause([-b['initial'][c][x] for c,x in enumerate(pos)]+[-b['var']('a',a,j) for a,j in enumerate(js)])
    finally:sol.delete()
    return out

def barrier():
    clock('before complete projected-fibre barrier');n=4;rs=[0,2];words=[[0,1],[1,0]]
    p={'n':n,'reads':rs,'shuffle':[1,2,3,0],'words':words};fibers={};keys=[]
    for d in itertools.permutations(range(n)):
        for ts in itertools.product(*(legal_actions(n,rs,a) for a in range(2))):
            k={'deck':list(d),'actions':list(ts)};cs=[]
            for w in words:
                deck=list(d);row=[]
                for a in w:
                    row.append(deck[rs[a]]);deck=[deck[(ts[a][x]+1)%n] for x in range(n)]
                cs.append(row)
            q={**p,'cipher':cs};assert audit(q,k)['valid']
            fibers.setdefault(tuple(itertools.chain.from_iterable(cs)),set()).add(fingerprint(k));keys.append((q,k))
    assert len(keys)==600
    rows=[];counts={a:0 for a in ARMS}
    for code in itertools.product(range(4),repeat=4):
        q={**p,'cipher':[list(code[:2]),list(code[2:])]};expected=fibers.get(code,set())
        for arm in ARMS:
            f=projected_fiber(q,arm);assert f==expected;counts[arm]+=len(f)
        rows.append({'cipher':list(code),'physical_keys':len(expected)})
    # Every independent legal key is also checked under supplied complete-key pins.
    for q,k in keys:
        for arm in ARMS:
            o=engine(q,arm,k);o['arm']=arm
            assert o['status']=='SAT' and o['key']==k;auxiliary_audit(q,o)
    assert len(fibers)==108 and 256-len(fibers)==148 and counts=={'baseline':600,'variant':600}
    dump(G/'barrier_fibres.json',rows)
    result={'legal_keys':600,'packets':256,'nonempty_fibres':108,'empty_fibres':148,'complete_projected_key_totals':counts,'all_complete_fibres_equal_physical':True,'supplied_key_controls_per_arm':600,'larger_unsat_certification':False}
    dump(R/'BARRIER.json',result);clock('complete projection barrier checkpoint')

def seal(folder,seeds):
    return {'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'packets':{str(s):digest(folder/'solver'/f'packet_{s}.json') for s in seeds},'rows':[{'seed':s,'arm':a,'hash':digest(folder/'solver'/f'output_{s}_{a}.json'),'cnf_hash':digest(folder/'solver'/f'output_{s}_{a}.cnf') if (folder/'solver'/f'output_{s}_{a}.cnf').exists() else None} for s in seeds for a in ARMS]}
def validate(folder,specs,sealed,cnf_dest=None):
    expected={(s,a) for s,_,_,_ in specs for a in ARMS};ids=[(r['seed'],r['arm']) for r in sealed['rows']]
    if len(ids)!=len(expected) or len(set(ids))!=len(ids) or set(ids)!=expected:raise ValueError('missing/duplicate arms')
    modes={s:mode for s,_,_,mode in specs};out=[]
    for entry in sealed['rows']:
        s=entry['seed'];a=entry['arm'];pp=folder/'solver'/f'packet_{s}.json';op=folder/'solver'/f'output_{s}_{a}.json'
        assert digest(pp)==sealed['packets'][str(s)] and digest(op)==entry['hash']
        p=read(pp);packet_check(p);o=read(op);assert o['arm']==a and o['packet']==digest(pp)
        assert o['status'] in ('SAT','UNKNOWN','UNSAT_UNCERTIFIED','INTERRUPTED') and o['supplied_key']==(modes[s]=='supplied')
        assert isinstance(o['end_to_end_s'],(int,float)) and math.isfinite(o['end_to_end_s']) and o['end_to_end_s']>=0
        assert isinstance(o['cap_s'],(int,float)) and 0<o['cap_s']<=CAP
        if o['status']=='SAT':
            assert o['end_to_end_s']<=o['cap_s'] and audit(p,o['key'])['valid'];aux=auxiliary_audit(p,o)
            assert o['physical']==audit(p,o['key']) and o['auxiliary_audit']==aux
        k=read(folder/'evaluator'/f'answer_{s}.json') if modes[s]=='supplied' else None
        b=engine(p,a,key=k,build_only=True)
        if o['status']=='SAT':assert complete_check(p,o,b)==o['cnf_audit']
        if o.get('variables')!=b['pool'].top or o.get('clauses')!=len(b['clauses']):
            assert o['status']=='UNKNOWN' and o.get('phase_at_cap')=='build','semantic count mismatch'
        original=op.with_suffix('.cnf')
        if not original.exists() and o.get('phase_at_cap')!='build':
            write_cnf(original,b['pool'].top,b['clauses'])
        if original.exists() and o.get('phase_at_cap')!='build':
            assert digest(original)==entry['cnf_hash']==o['cnf']
            assert cnf_digest(b['pool'].top,b['clauses'])==o['cnf'], 'rehashed noncanonical CNF'
        if cnf_dest is not None:
            cp=cnf_dest/f'encoding_{s}_{a}.cnf';write_cnf(cp,b['pool'].top,b['clauses'])
            original=op.with_suffix('.cnf')
            if original.exists() and o.get('phase_at_cap')!='build':assert digest(cp)==digest(original),'scientific CNF mismatch'
        out.append({'seed':s,'arm':a,'status':o['status'],'physical':audit(p,o['key']) if o['status']=='SAT' else None,'variables':b['pool'].top,'clauses':len(b['clauses'])})
    return out

def compare(folder,specs,sealed,checked):
    rows=[];valid={(r['seed'],r['arm']):r for r in checked}
    for s,n,a,mode in specs:
        p=read(folder/'solver'/f'packet_{s}.json');truth=read(folder/'evaluator'/f'answer_{s}.json');rp,rk=B.plant(n,a,s)
        assert p==rp and truth==rk and audit(p,truth)['valid']
        row={'seed':s,'mode':mode,'arms':{}}
        for arm in ARMS:
            o=read(folder/'solver'/f'output_{s}_{arm}.json');x={k:o.get(k) for k in ('status','end_to_end_s','build_s','serialization_s','load_s','solver_s','extract_s','audit_s','variables','clauses','stats')}
            x['valid']=valid[(s,arm)]['physical'] is not None;x['exact_key']=o.get('key')==truth if x['valid'] else False
            x['capped_s']=o['end_to_end_s'] if x['valid'] else o['cap_s'];row['arms'][arm]=x
        b=row['arms']['baseline'];v=row['arms']['variant'];row['both_solved']=b['valid'] and v['valid']
        row['capped_ratio']=b['capped_s']/v['capped_s'];row['variable_reduction']=1-v['variables']/b['variables'] if b['variables'] else None
        row['clause_reduction']=1-v['clauses']/b['clauses'] if b['clauses'] else None
        row['changed_cnf']=digest(folder/'solver'/f'output_{s}_baseline.cnf')!=digest(folder/'solver'/f'output_{s}_variant.cnf');rows.append(row)
    summary={'cases':len(rows),'both_solved':sum(r['both_solved'] for r in rows),'solved_pair_denominator':len(rows),'active':sum(r['changed_cnf'] for r in rows),'arms':{}}
    for arm in ARMS:
        xs=[r['arms'][arm] for r in rows]
        summary['arms'][arm]={'valid':sum(x['valid'] for x in xs),'exact_keys':sum(x['exact_key'] for x in xs),'total_capped_s':sum(x['capped_s'] for x in xs),'total_e2e_s':sum(x['end_to_end_s'] for x in xs),'statuses':{st:sum(x['status']==st for x in xs) for st in ('SAT','UNKNOWN','UNSAT_UNCERTIFIED','INTERRUPTED')}}
    summary['all_case_capped_ratio']=summary['arms']['baseline']['total_capped_s']/summary['arms']['variant']['total_capped_s']
    ratios=[r['arms']['baseline']['end_to_end_s']/r['arms']['variant']['end_to_end_s'] for r in rows if r['both_solved']]
    summary['solved_pair_ratios']=ratios;summary['solved_pair_geomean']=math.exp(sum(map(math.log,ratios))/len(ratios)) if ratios else None
    return {'rows':rows,'summary':summary}
def table(comp):
    lines=['| Seed | Baseline status / total s | Variant status / total s | B/V capped | Variables saved | Clauses saved |','| --- | --- | --- | ---: | ---: | ---: |']
    for r in comp['rows']:
        b=r['arms']['baseline'];v=r['arms']['variant']
        lines.append(f"| {r['seed']} | {b['status']} / {b['end_to_end_s']:.3f} | {v['status']} / {v['end_to_end_s']:.3f} | {r['capped_ratio']:.6f} | {100*r['variable_reduction']:.3f}% | {100*r['clause_reduction']:.3f}% |")
    s=comp['summary'];lines+=['',f"Physical solves: baseline {s['arms']['baseline']['valid']}/{s['cases']}, variant {s['arms']['variant']['valid']}/{s['cases']}; both {s['both_solved']}/{s['solved_pair_denominator']}. Active reduction {s['active']}/{s['cases']}. All-case capped B/V {s['all_case_capped_ratio']:.6f}.",f"Total measured end-to-end: baseline {s['arms']['baseline']['total_e2e_s']:.6f} s; variant {s['arms']['variant']['total_e2e_s']:.6f} s. Solved-pair geometric mean B/V {s['solved_pair_geomean']} over {s['both_solved']}/{s['cases']} pairs.",f"Exact planted keys: baseline {s['arms']['baseline']['exact_keys']}/{s['cases']}; variant {s['arms']['variant']['exact_keys']}/{s['cases']}.",'','| Seed | Arm | Build s | Write s | Load s | Search s | Audit s | Variables | Clauses | Conflicts | Decisions |','| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    def fmt(x):return 'unavailable' if x is None else f'{x:.6f}'
    for r in comp['rows']:
        for a,x in r['arms'].items():
            st=x['stats'] or {};lines.append(f"| {r['seed']} | {a} | {fmt(x['build_s'])} | {fmt(x['serialization_s'])} | {fmt(x['load_s'])} | {fmt(x['solver_s'])} | {fmt(x['audit_s'])} | {x['variables']} | {x['clauses']} | {st.get('conflicts','unavailable')} | {st.get('decisions','unavailable')} |")
    return '\n'.join(lines)+'\n'
def assert_equal(a,b):assert a==b,'semantic report mismatch'
def reject(fn):
    try:fn()
    except (AssertionError,ValueError,KeyError,TypeError,OSError,IndexError):return True
    raise AssertionError('invalid output accepted')

def reconstruct(source,dest,specs,sealed,comp):
    assert not dest.exists();hashes=generate(dest,[(s,n,a) for s,n,a,_ in specs]);assert hashes==sealed['packets']
    for s,_,_,_ in specs:
        for arm in ARMS:
            op=source/'solver'/f'output_{s}_{arm}.json';shutil.copyfile(op,dest/'solver'/op.name)
    checked=validate(dest,specs,sealed,cnf_dest=dest/'encodings')
    # Compare reconstructed CNFs to original bytes, rather than a newly trusted hash.
    for s,_,_,_ in specs:
        for arm in ARMS:
            original=source/'solver'/f'output_{s}_{arm}.cnf'
            if original.exists() and read(source/'solver'/f'output_{s}_{arm}.json').get('phase_at_cap')!='build':
                assert digest(dest/'encodings'/f'encoding_{s}_{arm}.cnf')==digest(original)
    co=compare(dest,specs,sealed,checked);assert_equal(co,comp)
    dump(dest/'PAIRED.json',co);(dest/'TABLE.md').write_text(table(co));assert_equal(table(co),table(comp))
    return {'empty_start':True,'packets':len(specs),'encodings':2*len(specs),'witnesses_reaudited':sum(r['status']=='SAT' for r in checked),'searches_rerun':0,'comparison_and_numerical_prose_exact':True}

def preparation():
    clock('before serialized preparation');folder=G/'development';s=485900000;specs=[(s,8,3,'free')];generate(folder,[(s,8,3)])
    for a in ARMS:assert solve_file(folder/'solver'/f'packet_{s}.json',a,folder/'solver'/f'output_{s}_{a}.json')['status']=='SAT'
    ss=seal(folder,[s]);checked=validate(folder,specs,ss,cnf_dest=folder/'encodings');co=compare(folder,specs,ss,checked)
    dump(folder/'SEAL.json',ss);dump(folder/'PAIRED.json',co);(folder/'TABLE.md').write_text(table(co))
    ta=time.monotonic();rebuild=reconstruct(folder,G/'empty_preparation',specs,ss,co);fullroute=time.monotonic()-ta
    controls={};op=folder/'solver'/f'output_{s}_variant.json';good=read(op)
    for name in ('map','trajectory','key','count','physical','auxiliary_count','time','status'):
        o=copy.deepcopy(good)
        if name=='map':o['auxiliary']['maps'][0][0]=[]
        elif name=='trajectory':o['auxiliary']['trajectories'][0]['sites']=[]
        elif name=='key':o['key']['deck']=[0]*8
        elif name=='count':o['clauses']+=1
        elif name=='physical':o['physical']['ticks']+=1
        elif name=='auxiliary_count':o['auxiliary_audit']['map_rows']+=1
        elif name=='time':o['end_to_end_s']=-1
        else:o['status']='SUCCESS'
        dump(op,o);mut=seal(folder,[s]);controls['rehashed_'+name]=reject(lambda:validate(folder,specs,mut))
    dump(op,good);ss=seal(folder,[s])
    for name,rows in [('missing_arm',ss['rows'][:-1]),('duplicate_arm',ss['rows']+[ss['rows'][0]])]:
        controls[name]=reject(lambda:validate(folder,specs,{**ss,'rows':rows}))
    for name,payload in [('truncated','{'),('malformed','[]')]:
        op.write_text(payload);mut=seal(folder,[s]);controls[name]=reject(lambda:validate(folder,specs,mut))
    op.unlink();controls['missing_file']=reject(lambda:validate(folder,specs,ss));dump(op,good)
    bad=copy.deepcopy(co);bad['summary']['cases']+=1;controls['rehashed_report_counts']=reject(lambda:assert_equal(compare(folder,specs,seal(folder,[s]),validate(folder,specs,seal(folder,[s]))),bad))
    controls['rehashed_numerical_prose']=reject(lambda:assert_equal(table(co),table(co).replace('Physical solves:','False solves:')))
    p=read(folder/'solver'/f'packet_{s}.json');k=read(folder/'evaluator'/f'answer_{s}.json')
    # Independent physical negative convention controls.
    for mode in ('reset','emission','shuffle'):
        q=copy.deepcopy(p)
        if mode=='shuffle':q['shuffle']=[(x+2)%8 for x in range(8)]
        else:
            cs=[];deck=k['deck'][:]
            for w in p['words']:
                if mode!='reset':deck=k['deck'][:]
                row=[]
                for a in w:
                    t=k['actions'][a]
                    if mode=='emission':deck=[deck[(t[x]+1)%8] for x in range(8)]
                    row.append(deck[p['reads'][a]])
                    if mode!='emission':deck=[deck[(t[x]+1)%8] for x in range(8)]
                cs.append(row)
            q['cipher']=cs
        controls[mode]=not audit(q,k)['valid']
    bad=copy.deepcopy(k);bad['actions'][0]=next(t for t in legal_actions(8,[],0) if any((t[r]+1)%8==p['reads'][0] for r in p['reads']))
    controls['universal_legality']=not audit(p,bad)['valid']
    orientations=[]
    for n in (5,6):
        rs=[0,2];ls=[legal_actions(n,rs,a) for a in range(2)]
        acts=next((x,y) for x in ls[0] for y in ls[1] if [x[y[i]] for i in range(n)]!=[y[x[i]] for i in range(n)])
        q={'n':n,'reads':rs,'shuffle':list(range(1,n))+[0],'words':[[0,1,0,1,1,0],[1,0,1,0]]};key={'deck':list(range(n)),'actions':list(acts)}
        q['cipher']=B.physical(q,key);assert audit(q,key)['valid'];assert any(t[t[i]]!=i for t in acts for i in range(n))
        for a in ARMS:
            o=engine(q,a,key);o['arm']=a;assert o['status']=='SAT' and o['key']==key;auxiliary_audit(q,o)
        orientations.append(n)
    # Full projected fibres when semantic actions and card faces are unused.
    unused={'n':4,'reads':[0,2],'shuffle':[1,2,3,0],'words':[[0],[0]],'cipher':[[0],[0]]}
    expected=set()
    for d in itertools.permutations(range(4)):
        for acts in itertools.product(*(legal_actions(4,[0,2],a) for a in range(2))):
            key={'deck':list(d),'actions':list(acts)}
            if audit(unused,key)['valid']:expected.add(fingerprint(key))
    assert len(expected)>1
    for a in ARMS:assert projected_fiber(unused,a)==expected
    # Supplied mode follows the complete serialized route BEFORE freeze.
    supplied_specs=[(485900001,8,3,'supplied')];sf=G/'supplied_preparation';generate(sf,[(485900001,8,3)])
    for a in ARMS:assert solve_file(sf/'solver'/'packet_485900001.json',a,sf/'solver'/f'output_485900001_{a}.json',supplied=sf/'evaluator'/'answer_485900001.json')['status']=='SAT'
    se=seal(sf,[485900001]);sc=compare(sf,supplied_specs,se,validate(sf,supplied_specs,se));reconstruct(sf,G/'empty_supplied_preparation',supplied_specs,se,sc)
    for a in ARMS:
        cancel=solve_file(folder/'solver'/f'packet_{s}.json',a,folder/'solver'/f'cancel_{a}.json',cap=.000001)
        controls['real_cap_'+a]=cancel['status']=='UNKNOWN'
    # Both actual UNSAT arms through serialized route, certified only by finite oracle.
    ef=G/'empty_fibre_route';q={'n':4,'reads':[0,2],'shuffle':[1,2,3,0],'words':[[0,1],[1,0]],'cipher':[[0,0],[0,0]]};dump(ef/'packet.json',q)
    for a in ARMS:assert solve_file(ef/'packet.json',a,ef/f'output_{a}.json')['status']=='UNSAT_UNCERTIFIED'
    controls['finite_empty_route']=True
    from fault_controls import run as extra_controls
    extended=extra_controls(sys.modules[__name__])
    controls.update(extended['controls'])
    assert all(controls.values())
    result={'pass':True,'controls':controls,'noncommuting_noninvolutory':orientations,'unused_components_full_fibre_keys':len(expected),'empty_rebuild':rebuild,'reconstruction_measured_s':fullroute,'supplied_serialized_route':True,'extended':extended,'no_larger_unsat_proof_claim':True}
    dump(R/'PREPARATION.json',result);clock('preparation checkpoint')
def code_hashes():return {n:digest(R/n) for n in ('experiment.py','baseline_274.py','physical_audit.py','certificate_checker.py','variant_485.py','fault_controls.py','DESIGN.md')}
def freeze():
    e=clock('before complete preparation freeze');assert e+8*CAP+16*CAP+600+RESERVE<LIMIT
    assert read(R/'PREPARATION.json')['pass'] and read(R/'BARRIER.json')['all_complete_fibres_equal_physical']
    assert digest(R/'baseline_274.py')==digest(R.parent/'cycle3_auxiliary_elimination_20261030'/'baseline_274.py')
    import pysat
    dump(R/'PROTOCOL.json',{'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'code':code_hashes(),'source_hashes':{a:hashlib.sha256(src.encode()).hexdigest() for a,src in SOURCES.items()},'preparation':digest(R/'PREPARATION.json'),'barrier':digest(R/'BARRIER.json'),'pilot_specs':[[485000000,8,3,'free'],[485000001,20,6,'supplied'],[485000002,20,6,'free'],[485000003,20,6,'free']],'main_seeds':MAIN,'cap_s':CAP,'solver':'CaDiCaL195','pysat':pysat.__version__,'solver_seed':SEED,'workers':1,'numerical_pools':1,'baseline_byte_identical':True,'model':'unchanged274 generator; N20/A6; readers2a; shuffle+1; oriented3cycles or identity; universal legality; bodies40/48/56; supplied words','variant':'support-selector sparse trajectories; all baseline exactly-one constraints retained','pilot_pass':'all controls valid; >=1 freeN20 solve PER ARM; changed CNFs; >=5% vars OR clauses reduction per pair OR >=10% lower total pilot paired E2E; forecast fits','forecast':'16 capped arms + twice measured full-route forecast + twice measured main reconstruction overhead +1200 reserve','order':'alternate baseline-first even,variant-first odd','selection':'first witness, no tuning or retries','grading':'all outputs sealed before independent audits and evaluator answer reads; free workers packet only','scope':'synthetic only; no Eye/recovery gate/exclusion credit'})
    clock('complete preparation freeze checkpoint')
def verify():
    p=read(R/'PROTOCOL.json');assert p['code']==code_hashes();return p

def pilot():
    pr=verify();clock('before excluded pilot generation');specs=pr['pilot_specs'];folder=G/'pilot';generate(folder,[(s,n,a) for s,n,a,_ in specs])
    for i,(s,n,a,mode) in enumerate(specs):
        for arm in ARMS if i%2==0 else tuple(reversed(ARMS)):
            clock(f'before pilot {s} {arm}');solve_file(folder/'solver'/f'packet_{s}.json',arm,folder/'solver'/f'output_{s}_{arm}.json',supplied=folder/'evaluator'/f'answer_{s}.json' if mode=='supplied' else None);clock(f'pilot {s} {arm} checkpoint')
    ss=seal(folder,[x[0] for x in specs]);dump(R/'PILOT_OUTPUT_SEAL.json',ss);clock('pilot outputs sealed before grading')
    ta=time.monotonic();checked=validate(folder,specs,ss,cnf_dest=folder/'rebuilt_encodings');co=compare(folder,specs,ss,checked);dump(R/'PILOT_PAIRED.json',co);(R/'PILOT_TABLE.md').write_text(table(co))
    rr=reconstruct(folder,G/'empty_pilot_rebuild',specs,ss,co);route=time.monotonic()-ta
    control=all(all(r['arms'][a]['valid'] for a in ARMS) for r in co['rows'] if r['mode']=='supplied' or r['seed']==485000000)
    free={a:sum(r['arms'][a]['valid'] for r in co['rows'] if r['mode']=='free' and r['seed']!=485000000) for a in ARMS}
    active=all(r['changed_cnf'] for r in co['rows']);totals={a:{k:sum(r['arms'][a][k] for r in co['rows']) for k in ('variables','clauses')} for a in ARMS}
    summed_size=any(1-totals['variant'][k]/totals['baseline'][k]>=.05 for k in ('variables','clauses'))
    size=summed_size and all(r['variable_reduction']>=.05 or r['clause_reduction']>=.05 for r in co['rows'] if r['seed']!=485000000)
    speed=co['summary']['arms']['variant']['total_e2e_s']<=.9*co['summary']['arms']['baseline']['total_e2e_s']
    elapsed=clock('pilot checked checkpoint');observed=sum(r['arms'][a]['end_to_end_s'] for r in co['rows'] for a in ARMS)
    # Four pilot pairs -> eight main pairs; twice observed full-route per-pair forecast.
    fullroute_forecast=2*(observed+route);reconstruction=max(60,route*4)
    forecast={'elapsed_s':elapsed,'pilot_total_arm_s':observed,'pilot_postsearch_route_s':route,'main_full_route_point_forecast_s':fullroute_forecast,'twice_full_route_forecast_s':2*fullroute_forecast,'bounded_main_attempt_s':16*CAP,'reconstruction_allowance_s':reconstruction,'reserve_s':RESERVE}
    forecast['finish_upper_elapsed_s']=elapsed+16*CAP+2*fullroute_forecast+reconstruction+RESERVE
    passed=control and all(v>=1 for v in free.values()) and active and (size or speed) and forecast['finish_upper_elapsed_s']<LIMIT
    dump(R/'PILOT.json',{'pass':bool(passed),'controls_valid':control,'free_N20_solves_per_arm':free,'changed_scientific_CNFs':active,'size_gate':size,'pilot_summed_formula_counts':totals,'timing_gate':speed,'forecast':forecast,'rebuild':rr,'no_variant_changes':True});clock('pilot decision checkpoint');return passed

def mainrun():
    verify();assert read(R/'PILOT.json')['pass'];assert clock('before main fresh generation')+16*CAP+600+RESERVE<LIMIT
    specs=[(s,20,6,'free') for s in MAIN];folder=G/'main';packets=generate(folder,[(s,20,6) for s in MAIN])
    dump(R/'MAIN_INPUT_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'packets':packets,'all_before_search':True})
    clock('all eight main packets sealed')
    for i,s in enumerate(MAIN):
        for a in ARMS if i%2==0 else tuple(reversed(ARMS)):
            assert clock(f'before main {s} {a}')<LIMIT-RESERVE
            o=solve_file(folder/'solver'/f'packet_{s}.json',a,folder/'solver'/f'output_{s}_{a}.json');print(json.dumps({'seed':s,'arm':a,'status':o['status'],'end_to_end_s':o['end_to_end_s']}),flush=True);clock(f'main {s} {a} checkpoint')
    ss=seal(folder,MAIN);dump(R/'OUTPUT_SEAL.json',ss);clock('all main outputs sealed before grading')
    checked=validate(folder,specs,ss,cnf_dest=folder/'checked_encodings');dump(R/'AUDIT.json',{'rows':checked});clock('independent audits before opening main evaluator keys')
    co=compare(folder,specs,ss,checked);dump(R/'PAIRED.json',co);(R/'PAIRED_TABLE.md').write_text(table(co));clock('main comparison checkpoint')
    rebuild();manifest()
def rebuild():
    verify();clock('before empty main reconstruction');specs=[(s,20,6,'free') for s in MAIN]
    rr=reconstruct(G/'main',G/'empty_main_rebuild',specs,read(R/'OUTPUT_SEAL.json'),read(R/'PAIRED.json'))
    assert_equal((R/'PAIRED_TABLE.md').read_text(),(G/'empty_main_rebuild'/'TABLE.md').read_text())
    dump(R/'REBUILD.json',rr);clock('empty main reconstruction checkpoint')
def manifest():
    dump(R/'GENERATED_MANIFEST.json',{'files':[{'path':str(p.relative_to(R)),**digest(p)} for p in sorted(G.rglob('*')) if p.is_file()]});clock('bulk manifest checkpoint')
if __name__=='__main__':
    try:os.nice(5)
    except PermissionError:print('Sandbox declines own niceness; one serial worker retained',flush=True)
    mode=sys.argv[1]
    if mode=='prepare':clock('recorded UTC start; proof before plants');barrier();preparation();freeze()
    elif mode=='pilot':pilot()
    elif mode=='main':mainrun()
    elif mode=='manifest':manifest()
    elif mode=='rebuild':rebuild()
    else:raise ValueError(mode)
