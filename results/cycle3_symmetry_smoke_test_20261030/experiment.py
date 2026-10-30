#!/usr/bin/env python3
"""Step 452: one frozen absent-face naming reduction, serial paired known-text test."""
import os
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
import sys, json, time, datetime, hashlib, itertools, inspect, importlib.util
import multiprocessing, copy, math
sys.dont_write_bytecode = True
from pathlib import Path
from physical_audit import audit, replay, legal_actions

R = Path(__file__).resolve().parent
G = Path(os.environ.get('STEP452_STORAGE', str(R/'generated'))).resolve()
G.mkdir(parents=True, exist_ok=True)
START = datetime.datetime.fromisoformat('2026-10-30T03:20:33+00:00')
LIMIT = 14400; RESERVE = 1200; CAP = 300; SOLVER_SEED = 452
ARMS = ('baseline', 'variant'); MAIN = list(range(452100000, 452100008))
SPEC = importlib.util.spec_from_file_location('baseline274', R/'baseline_274.py')
B = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(B)


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, indent=2)+'\n')


def read(path):
    return json.loads(path.read_text())


def digest(path):
    h = hashlib.sha256(); size = 0
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1048576), b''):
            h.update(chunk); size += len(chunk)
    return {'sha256': h.hexdigest(), 'bytes': size}


def clock(stage):
    now = datetime.datetime.now(datetime.timezone.utc)
    elapsed = (now-START).total_seconds()
    row = {'stage': stage, 'utc': now.isoformat(), 'elapsed_s': elapsed,
           'delivery_reserve_s': RESERVE}
    with (R/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row, sort_keys=True)+'\n')
    print(json.dumps(row), flush=True)
    if elapsed > LIMIT:
        raise RuntimeError('four-hour deadline')
    return elapsed


def unknown(packet):
    return sorted(set(range(packet['n']))-set(itertools.chain.from_iterable(packet['cipher'])))


def representative(packet, key):
    out = copy.deepcopy(key); unseen = unknown(packet)
    sites = sorted(key['deck'].index(c) for c in unseen)
    for site, face in zip(sites, unseen):
        out['deck'][site] = face
    return out


def symmetry_clauses(p, initial):
    clauses = []
    for u, v in zip(unknown(p), unknown(p)[1:]):
        for x in range(p['n']):
            for y in range(x+1):
                clauses.append([-initial[u][x], -initial[v][y]])
    return clauses


# The original whole file is preserved byte for byte. These exact substitutions
# are shared bookkeeping around the original scientific encoding; the sole
# arm-dependent operation is the insertion immediately before key controls.
SOURCE = inspect.getsource(B._solve)
assert SOURCE.count(' if key is not None:\n') == 1
SOURCE = SOURCE.replace(' if key is not None:\n',
    " if ARM == 'variant':clauses.extend(symmetry_clauses(p,initial))\n if key is not None:\n")
needle = ' build=time.monotonic()-t0;sol=Cadical195(bootstrap_with=clauses);t1=time.monotonic()'
assert SOURCE.count(needle) == 1
SOURCE = SOURCE.replace(needle, ''' build=time.monotonic()-t0
 if BUILD_ONLY:
  return {'clauses':clauses,'pool':pool,'initial':initial,'ls':ls,'var':var,'build_s':build}
 if CNF_PATH is not None:
  with CNF_PATH.open('w') as f:
   f.write('p cnf %d %d\\n'%(pool.top,len(clauses)))
   for clause in clauses:f.write(' '.join(map(str,clause))+' 0\\n')
 serialization=time.monotonic()-t0-build
 load_start=time.monotonic();sol=Cadical195(bootstrap_with=clauses);sol.configure({'seed':SOLVER_SEED});load=time.monotonic()-load_start;t1=time.monotonic()''')
SOURCE = SOURCE.replace("'clauses':len(clauses)}))", "'clauses':len(clauses),'load_s':load,'serialization_s':serialization}))")
SOURCE = SOURCE.replace("'stats':st}", "'stats':st,'load_s':load,'serialization_s':serialization}")


def engine(packet, arm, key=None, build_only=False, cnf=None, conn=None):
    ns = dict(B.__dict__)
    ns.update(ARM=arm, BUILD_ONLY=build_only, CNF_PATH=cnf,
              SOLVER_SEED=SOLVER_SEED, symmetry_clauses=symmetry_clauses)
    exec(compile(SOURCE, str(R/'baseline_274.py')+':instrumented', 'exec'), ns)
    return ns['_solve'](packet, CAP, key, conn)


def check_packet(p):
    assert set(p) == {'n','reads','shuffle','words','cipher'}
    assert p['reads'] == [2*i for i in range(len(p['reads']))]
    assert p['shuffle'] == [(i+1)%p['n'] for i in range(p['n'])]
    assert len(p['words']) == len(p['cipher'])
    assert all(len(a)==len(b) for a,b in zip(p['words'],p['cipher']))


def generate(folder, specs):
    # Packet and answer are written separately. The free solver only opens packet.
    for seed, n, a in specs:
        p, k = B.plant(n,a,seed)
        check_packet(p)
        assert [len(w) for w in p['words']] == [40,48,56]
        dump(folder/'solver'/f'packet_{seed}.json',p)
        dump(folder/'evaluator'/f'answer_{seed}.json',k)
    return {str(seed):digest(folder/'solver'/f'packet_{seed}.json') for seed,_,_ in specs}


def solve_file(packetpath, arm, outpath, cap=CAP, supplied=None):
    started=time.monotonic(); ctx=multiprocessing.get_context('fork')
    parent, child=ctx.Pipe(False)
    cnf=outpath.with_suffix('.cnf'); outpath.parent.mkdir(parents=True,exist_ok=True)
    def work():
        try:
            p=read(packetpath); check_packet(p)
            # This parameter is used ONLY by explicitly supplied-key controls.
            k=read(supplied) if supplied else None
            result=engine(p,arm,k,cnf=cnf,conn=child)
            ta=time.monotonic()
            if result['status']=='SAT':
                result['physical']=audit(p,result['key'])
                if not result['physical']['valid']:
                    result['status']='BAD_WITNESS'
                if arm=='variant' and result['key']!=representative(p,result['key']):
                    result['status']='BAD_REPRESENTATIVE'
            result['audit_s']=time.monotonic()-ta
            child.send(('result',result))
        except BaseException as e:
            child.send(('error',repr(e)))
        finally:
            child.close()
    proc=ctx.Process(target=work); proc.start(); child.close()
    info={}; result=None; phase='build'; phase_start=started
    try:
        while True:
            remaining=cap-(time.monotonic()-started)
            if remaining<=0:
                result={'status':'UNKNOWN','stats':{},'phase_at_cap':phase,
                        'solver_s':None,'audit_s':None,**info}
                break
            if parent.poll(min(remaining,60)):
                try: kind,data=parent.recv()
                except EOFError: break
                if kind=='solving':
                    info=data;phase='solve';phase_start=time.monotonic()
                elif kind=='result':
                    result=data;break
                else:
                    result={'status':'ERROR','error':data,'stats':{},**info};break
            elif not proc.is_alive():break
    finally:
        if proc.is_alive():proc.terminate()
        proc.join();parent.close()
    if result is None:
        result={'status':'INTERRUPTED','stats':{},**info}
    result.update(end_to_end_s=time.monotonic()-started,cap_s=cap,arm=arm,
                  packet=digest(packetpath),unknown_labels=unknown(read(packetpath)))
    if result['status']=='UNKNOWN':
        result['solve_observed_s']=max(0,time.monotonic()-phase_start) if phase=='solve' else 0
    dump(outpath,result)
    return result


def fingerprint(k):
    return json.dumps(k,sort_keys=True,separators=(',',':'))


def projected_fiber(p,arm):
    build=engine(p,arm,build_only=True); solver=B.Cadical195(bootstrap_with=build['clauses'])
    keys=set(); n=p['n']; ls=build['ls']; initial=build['initial']; var=build['var']
    try:
        while solver.solve():
            m=set(v for v in solver.get_model() if v>0)
            pos=[next(x for x in range(n) if initial[c][x] in m) for c in range(n)]
            selected=[next(j for j in range(len(rows)) if var('a',a,j) in m) for a,rows in enumerate(ls)]
            key={'deck':B.inverse(pos),'actions':[ls[a][j] for a,j in enumerate(selected)]}
            assert audit(p,key)['valid']
            f=fingerprint(key);assert f not in keys;keys.add(f)
            solver.add_clause([-initial[c][x] for c,x in enumerate(pos)]+[-var('a',a,j) for a,j in enumerate(selected)])
    finally:solver.delete()
    return keys


def enumerate_keys(n,rs,words):
    p={'n':n,'reads':rs,'shuffle':[(i+1)%n for i in range(n)],'words':words}
    fibers={}; keys=[]
    lists=[legal_actions(n,rs,a) for a in range(len(rs))]
    for d in itertools.permutations(range(n)):
        for ts in itertools.product(*lists):
            k={'deck':list(d),'actions':list(ts)}
            # Independent gather encryptor to form the exhaustive physical fibers.
            cs=[]
            for word in words:
                deck=list(d); row=[]
                for a in word:
                    row.append(deck[rs[a]])
                    deck=[deck[(ts[a][x]+1)%n] for x in range(n)]
                cs.append(row)
            q={**p,'cipher':cs};assert audit(q,k)['valid']
            rep=representative(q,k)
            assert audit(q,rep)['valid'] and representative(q,rep)==rep
            # The complete face-location trajectories transform by the same pi.
            old=replay(q,k)[1]; new=replay(q,rep)[1]
            pi={c:rep['deck'][k['deck'].index(c)] for c in range(n)}
            assert all(new[b][t][pi[c]]==state[c] for b,states in enumerate(old) for t,state in enumerate(states) for c in range(n))
            code=tuple(itertools.chain.from_iterable(cs))
            fibers.setdefault(code,set()).add(fingerprint(k));keys.append((q,k,rep))
    return p,fibers,keys


def barrier():
    clock('before exhaustive preparation'); summary={}
    for name,n,rs,words in [('N4_A2',4,[0,2],[[0,1],[1,0]]),('smallest_N3_A1',3,[0],[[0],[0]])]:
        p,fibers,keys=enumerate_keys(n,rs,words); sat=0;counts=[0,0];orbit_changes=0
        total=sum(len(w) for w in words)
        for code in itertools.product(range(n),repeat=total):
            off=0;cs=[]
            for w in words:cs.append(list(code[off:off+len(w)]));off+=len(w)
            q={**p,'cipher':cs};expected=fibers.get(code,set())
            expected_variant={fingerprint(representative(q,json.loads(k))) for k in expected}
            f0=projected_fiber(q,'baseline');f1=projected_fiber(q,'variant')
            assert f0==expected and f1==expected_variant and f1<=f0
            assert bool(f0)==bool(f1)
            counts[0]+=len(f0);counts[1]+=len(f1);sat+=bool(f0)
        orbit_changes=sum(k!=rep for _,k,rep in keys)
        assert counts[0]==len(keys)
        summary[name]={'legal_keys':len(keys),'packets':n**total,'sat_fibers':sat,
                       'empty_fibers':n**total-sat,'baseline_keys':counts[0],
                       'variant_representatives':counts[1],'noncanonical_keys':orbit_changes,
                       'full_projected_fibers_equal_expected':True,
                       'all_keys_orbit_and_full_trajectory_audited':True}
    assert summary['N4_A2']['legal_keys']==600
    assert (summary['N4_A2']['sat_fibers'],summary['N4_A2']['empty_fibers'])==(108,148)
    dump(R/'BARRIER.json',summary);clock('exhaustive barrier checkpoint')


def validate_rows(folder,seeds,seal):
    expected={(seed,arm) for seed in seeds for arm in ARMS}
    rows=seal['rows'];seen=[(r['seed'],r['arm']) for r in rows]
    if len(seen)!=len(expected) or len(set(seen))!=len(seen) or set(seen)!=expected:
        raise ValueError('missing/duplicate arm rows')
    audits=[]
    for entry in rows:
        seed,arm=entry['seed'],entry['arm'];pp=folder/'solver'/f'packet_{seed}.json'
        op=folder/'solver'/f'output_{seed}_{arm}.json'
        if digest(pp)!=seal['packets'][str(seed)] or digest(op)!=entry['hash']:
            raise ValueError('hash mismatch')
        p=read(pp);check_packet(p);o=read(op)
        if o['arm']!=arm or o['packet']!=digest(pp):raise ValueError('wrong arm/packet')
        if o['status'] not in ('SAT','UNKNOWN','UNSAT_UNCERTIFIED','INTERRUPTED'):
            raise ValueError('invalid status')
        row={'seed':seed,'arm':arm,'status':o['status']}
        if o['status']=='SAT':
            ta=time.monotonic();physical=audit(p,o['key']);row['independent_audit_s']=time.monotonic()-ta
            if not physical['valid']:raise ValueError('invalid physical witness')
            if arm=='variant' and o['key']!=representative(p,o['key']):raise ValueError('noncanonical witness')
            row['physical']=physical
        # Rebuild exact same scientific CNF after search, including all counts.
        b=engine(p,arm,build_only=True)
        if o.get('variables')!=b['pool'].top or o.get('clauses')!=len(b['clauses']):
            if o['status']!='UNKNOWN' or o.get('phase_at_cap')!='build':
                raise ValueError('semantic CNF count mismatch')
        audits.append(row)
    return audits


def paired(folder,seeds,seal,audits,grade=True):
    validate={(a['seed'],a['arm']):a for a in audits};rows=[]
    for seed in seeds:
        item={'seed':seed,'arms':{}}
        p=read(folder/'solver'/f'packet_{seed}.json')
        truth=read(folder/'evaluator'/f'answer_{seed}.json') if grade else None
        if grade:
            regen,k=B.plant(p['n'],len(p['reads']),seed)
            assert regen==p and k==truth and audit(p,truth)['valid']
        item['unknown_labels']=unknown(p)
        for arm in ARMS:
            o=read(folder/'solver'/f'output_{seed}_{arm}.json')
            a=validate[(seed,arm)]
            v={k:o.get(k) for k in ('status','build_s','load_s','serialization_s','solver_s','audit_s','end_to_end_s','variables','clauses','stats','solve_observed_s')}
            v['capped_s']=min(o['cap_s'],o['end_to_end_s']) if o['status']=='SAT' else o['cap_s']
            v['physically_valid']=a.get('physical',{}).get('valid',False)
            if grade and o['status']=='SAT':
                v['exact_original_key']=o['key']==truth
                v['exact_canonical_key']=o['key']==representative(p,truth)
            item['arms'][arm]=v
        b=item['arms']['baseline'];v=item['arms']['variant']
        item['both_solved']=b['physically_valid'] and v['physically_valid']
        item['capped_baseline_over_variant']=b['capped_s']/v['capped_s']
        if item['both_solved']:item['solved_pair_ratio']=b['end_to_end_s']/v['end_to_end_s']
        rows.append(item)
    both=[r['solved_pair_ratio'] for r in rows if r['both_solved']]
    summary={'cases':len(seeds),'both_solved':len(both),'solved_pair_denominator':len(seeds),
             'active_reduction_cases':sum(len(r['unknown_labels'])>=2 for r in rows),
             'arms':{},'solved_pair_ratios':both,
             'geometric_mean_solved_pair_ratio':math.exp(sum(map(math.log,both))/len(both)) if both else None}
    for arm in ARMS:
        xs=[r['arms'][arm] for r in rows]
        summary['arms'][arm]={'valid_solved':sum(x['physically_valid'] for x in xs),
                             'unknown':sum(x['status']=='UNKNOWN' for x in xs),
                             'uncertified_unsat':sum(x['status']=='UNSAT_UNCERTIFIED' for x in xs),
                             'total_capped_s':sum(x['capped_s'] for x in xs),
                             'total_end_to_end_s':sum(x['end_to_end_s'] for x in xs),
                             'exact_original_keys':sum(x.get('exact_original_key',False) for x in xs)}
    summary['all_case_capped_ratio']=summary['arms']['baseline']['total_capped_s']/summary['arms']['variant']['total_capped_s']
    return {'rows':rows,'summary':summary}


def table_text(comparison):
    s=comparison['summary'];lines=['| Seed | Unseen | Baseline status / s | Variant status / s | Capped B/V |',
                                 '| --- | ---: | --- | --- | ---: |']
    for r in comparison['rows']:
        b=r['arms']['baseline'];v=r['arms']['variant']
        lines.append(f"| {r['seed']} | {len(r['unknown_labels'])} | {b['status']} / {b['end_to_end_s']:.3f} | {v['status']} / {v['end_to_end_s']:.3f} | {r['capped_baseline_over_variant']:.4f} |")
    lines+=['',f"Baseline physically solved {s['arms']['baseline']['valid_solved']}/{s['cases']}; variant {s['arms']['variant']['valid_solved']}/{s['cases']}. Both solved {s['both_solved']}/{s['cases']}. Active reduction {s['active_reduction_cases']}/{s['cases']}. All-case capped baseline/variant ratio {s['all_case_capped_ratio']:.6f}."]
    return '\n'.join(lines)+'\n'


def make_seal(folder,seeds):
    rows=[]
    for seed in seeds:
        for arm in ARMS:
            op=folder/'solver'/f'output_{seed}_{arm}.json'
            rows.append({'seed':seed,'arm':arm,'hash':digest(op),'status':read(op)['status']})
    return {'sealed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'rows':rows,'packets':{str(seed):digest(folder/'solver'/f'packet_{seed}.json') for seed in seeds}}


def expect_reject(fn):
    try:fn()
    except (ValueError,AssertionError,KeyError,FileNotFoundError,json.JSONDecodeError):return True
    raise AssertionError('semantic tamper accepted')


def route_controls():
    clock('before route and adverse controls');folder=G/'development';seed=452000000
    generate(folder,[(seed,8,3)])
    p=read(folder/'solver'/f'packet_{seed}.json');k=read(folder/'evaluator'/f'answer_{seed}.json')
    for arm in ARMS:
        o=solve_file(folder/'solver'/f'packet_{seed}.json',arm,folder/'solver'/f'output_{seed}_{arm}.json')
        assert o['status']=='SAT'
    seal=make_seal(folder,[seed]);dump(folder/'SEAL.json',seal)
    aa=validate_rows(folder,[seed],seal);comp=paired(folder,[seed],seal,aa)
    dump(folder/'PAIRED.json',comp);(folder/'TABLE.md').write_text(table_text(comp))
    # Full route from empty rebuild storage, including fresh serialized solver calls.
    fresh=G/'empty_route';assert not fresh.exists();generate(fresh,[(seed,8,3)])
    for arm in ARMS:
        o=solve_file(fresh/'solver'/f'packet_{seed}.json',arm,fresh/'solver'/f'output_{seed}_{arm}.json')
        assert o['status']=='SAT'
    ss=make_seal(fresh,[seed]);dump(fresh/'SEAL.json',ss)
    ac=validate_rows(fresh,[seed],ss);co=paired(fresh,[seed],ss,ac)
    dump(fresh/'PAIRED.json',co);(fresh/'TABLE.md').write_text(table_text(co))
    assert all(r['physical']['valid'] for r in ac)
    controls={};op=folder/'solver'/f'output_{seed}_baseline.json';valid=read(op)
    for name,mut in [('illegal_deck',lambda x:x['key'].__setitem__('deck',[0]*8)),
                     ('illegal_action',lambda x:x['key'].__setitem__('actions',[[0]*8]*3)),
                     ('count',lambda x:x.__setitem__('clauses',x['clauses']+1))]:
        o=copy.deepcopy(valid);mut(o);dump(op,o);s=make_seal(folder,[seed])
        controls[name]=expect_reject(lambda:validate_rows(folder,[seed],s))
    dump(op,valid);seal=make_seal(folder,[seed])
    for name,rows in [('missing',seal['rows'][:-1]),('duplicate',seal['rows']+[seal['rows'][0]])]:
        s={**seal,'rows':rows};controls[name]=expect_reject(lambda:validate_rows(folder,[seed],s))
    op.write_text('{');s=copy.deepcopy(seal);s['rows'][0]['hash']=digest(op)
    controls['truncated']=expect_reject(lambda:validate_rows(folder,[seed],s));dump(op,valid)
    op.unlink();controls['missing_file']=expect_reject(lambda:validate_rows(folder,[seed],seal));dump(op,valid)
    changed=copy.deepcopy(comp);changed['summary']['cases']+=1
    controls['rehashed_paired_count']=expect_reject(lambda:semantic_compare(comp,changed))
    report=table_text(comp);controls['rehashed_report']=expect_reject(lambda:check_table(report,report.replace('Baseline physically solved','Tampered physically solved')))
    for mode in ('reset','emission','shuffle','action'):
        q=copy.deepcopy(p)
        if mode=='shuffle':q['shuffle']=[(x+2)%8 for x in range(8)]
        elif mode=='action':
            bad=copy.deepcopy(k);bad['actions'][0]=next(t for t in legal_actions(8,[],0) if any((t[r]+1)%8==p['reads'][0] for r in p['reads']))
            controls['universal_action']=not audit(p,bad)['valid'];continue
        else:
            allcs=[];deck=k['deck'][:]
            for word in p['words']:
                if mode!='reset':deck=k['deck'][:]
                cs=[]
                for a in word:
                    t=k['actions'][a]
                    if mode=='emission':deck=[deck[(t[x]+1)%8] for x in range(8)]
                    cs.append(deck[p['reads'][a]])
                    if mode!='emission':deck=[deck[(t[x]+1)%8] for x in range(8)]
                allcs.append(cs)
            q['cipher']=allcs
        controls[mode]=not audit(q,k)['valid']
    # Noncommuting, order-three controls exercise the actual encoding plus checker.
    orientations=[]
    for n in (5,6):
        rs=[0,2];ls=[legal_actions(n,rs,a) for a in range(2)]
        acts=next((x,y) for x in ls[0] for y in ls[1] if [x[y[i]] for i in range(n)]!=[y[x[i]] for i in range(n)])
        q={'n':n,'reads':rs,'shuffle':[(i+1)%n for i in range(n)],'words':[[0,1,0,1,1,0],[1,0,1,0]]}
        key={'deck':list(range(n)),'actions':list(acts)};q['cipher']=B.physical(q,key)
        assert any(t[t[i]]!=i for t in acts for i in range(n))
        for arm in ARMS:
            result=engine(q,arm,key=representative(q,key) if arm=='variant' else key)
            assert result['status']=='SAT' and audit(q,result['key'])['valid']
        orientations.append(n)
    # Actual wall-cap cancellation, not a mocked UNKNOWN result.
    for arm in ARMS:
        result=solve_file(folder/'solver'/f'packet_{seed}.json',arm,folder/'solver'/f'timeout_{arm}.json',cap=0.000001)
        controls['actual_timeout_'+arm]=result['status']=='UNKNOWN'
    assert all(controls.values())
    result={'controls':controls,'noncommuting_noninvolutory_N':orientations,
            'serialized_both_solver_route_and_empty_rebuild':True,
            'all_controls_pass':True,'larger_unsat':'uncertified; no proof claims'}
    dump(R/'PREPARATION.json',result);clock('route and adverse controls checkpoint')


def semantic_compare(a,b):
    if a!=b:raise ValueError('semantic comparison mismatch')


def check_table(expected,actual):
    if expected!=actual:raise ValueError('numerical prose/table mismatch')


def code_hashes():
    return {name:digest(R/name) for name in ('experiment.py','physical_audit.py','baseline_274.py','DESIGN.md')}


def freeze():
    elapsed=clock('before pre-pilot freeze')
    assert elapsed+3*2*CAP+16*CAP+600+RESERVE<LIMIT
    original=R.parent/'cycle3_r1_cnf_second_encoding_20261029'/'experiment.py'
    assert digest(original)==digest(R/'baseline_274.py')
    import pysat
    protocol={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'code':code_hashes(),'instrumented_source_sha256':hashlib.sha256(SOURCE.encode()).hexdigest(),
              'baseline_byte_identical':True,'baseline_source':str(original.relative_to(R.parent.parent)),
              'preparation':digest(R/'PREPARATION.json'),'barrier':digest(R/'BARRIER.json'),
              'model':'N20/A6, readers 2a, shuffle +1, emit-before-pull, identity/oriented 3cycle, universal legality',
              'source_key_law':'baseline274.plant unchanged; body lengths40/48/56',
              'development_seeds':[452000000],
              'pilot_specs':[[452010000,8,3,'free'],[452010001,20,6,'supplied'],[452010002,20,6,'free']],
              'main_seeds':MAIN,'cap_end_to_end_s':CAP,'solver':'CaDiCaL195','pysat_version':pysat.__version__,
              'solver_seed':SOLVER_SEED,'workers':1,'numerical_pools':1,
              'order':'baseline/variant even case index; variant/baseline odd index; serial',
              'selection':'first complete SAT witness; no tuning or second reduction',
              'pilot_gate':'all supplied and N8 controls valid; at least one free N20 arm complete physically valid; barrier/control PASS; forecast fits',
              'success_rule':'valid independent complete witness; compare all-case capped end-to-end times and solved-pair ratios with denominator; exact key separately',
              'unsat_rule':'tiny exhaustive fibers only certified; larger UNSAT uncertified; caps UNKNOWN',
              'sealing':'all main packets before search; all outputs sealed before independent audits/answer files; free workers only packet',
              'reserve_s':RESERVE,'forecast_rebuild_allowance_s':600,
              'scope':'synthetic known-text smoke only; no Eye or recovery/exclusion credit'}
    dump(R/'PROTOCOL.json',protocol);clock('pre-pilot freeze checkpoint')


def verify_freeze():
    protocol=read(R/'PROTOCOL.json')
    assert protocol['code']==code_hashes()
    return protocol


def pilot():
    protocol=verify_freeze();clock('before excluded pilot generation');folder=G/'pilot'
    specs=[tuple(x[:3]) for x in protocol['pilot_specs']]
    generate(folder,specs);rows=[]
    for seed,n,a,mode in protocol['pilot_specs']:
        for arm in ARMS:
            clock(f'before pilot {seed} {arm}')
            supplied=folder/'evaluator'/f'answer_{seed}.json' if mode=='supplied' else None
            if supplied and arm=='variant':
                canonical=representative(read(folder/'solver'/f'packet_{seed}.json'),read(supplied))
                supplied=folder/'evaluator'/f'canonical_control_{seed}.json';dump(supplied,canonical)
            o=solve_file(folder/'solver'/f'packet_{seed}.json',arm,folder/'solver'/f'output_{seed}_{arm}.json',supplied=supplied)
            rows.append({'seed':seed,'mode':mode,'arm':arm,**{k:v for k,v in o.items() if k!='key'}})
            clock(f'pilot {seed} {arm} checkpoint')
    seeds=[x[0] for x in specs];seal=make_seal(folder,seeds);dump(R/'PILOT_OUTPUT_SEAL.json',seal)
    audits=validate_rows(folder,seeds,seal)
    # Pilot answers are opened only after both-arm outputs have been sealed.
    comp=paired(folder,seeds,seal,audits);dump(R/'PILOT_PAIRED.json',comp)
    passed=all(r['status']=='SAT' and r['physical']['valid'] for r in rows if r['mode']=='supplied' or r['seed']==452010000)
    passed &= any(r['status']=='SAT' and r['physical']['valid'] for r in rows if r['seed']==452010002)
    elapsed=clock('pilot checkpoint')
    observed=sum(r['end_to_end_s'] for r in rows)
    forecast={'elapsed_s':elapsed,'observed_pilot_arm_total_s':observed,
              'worst_case_main_s':16*CAP,'reconstruction_allowance_s':600,
              'delivery_reserve_s':RESERVE,
              'projected_finish_elapsed_s':elapsed+16*CAP+600+RESERVE}
    passed &= forecast['projected_finish_elapsed_s']<LIMIT
    dump(R/'PILOT.json',{'pass':bool(passed),'rows':rows,'forecast':forecast})
    return passed


def main():
    verify_freeze();assert read(R/'PILOT.json')['pass'];elapsed=clock('before main generation')
    assert elapsed+16*CAP+600+RESERVE<LIMIT
    folder=G/'main';hashes=generate(folder,[(s,20,6) for s in MAIN])
    dump(R/'MAIN_INPUT_SEAL.json',{'packets':hashes,'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'answer_files_opened_by_solver':False})
    for index,seed in enumerate(MAIN):
        for arm in ARMS if index%2==0 else tuple(reversed(ARMS)):
            assert clock(f'before main {seed} {arm}')<LIMIT-RESERVE
            result=solve_file(folder/'solver'/f'packet_{seed}.json',arm,folder/'solver'/f'output_{seed}_{arm}.json')
            print(json.dumps({'seed':seed,'arm':arm,'status':result['status'],'end_to_end_s':result['end_to_end_s']}),flush=True)
            clock(f'main {seed} {arm} checkpoint')
    seal=make_seal(folder,MAIN);dump(R/'OUTPUT_SEAL.json',seal);clock('full main outputs sealed')
    audits=validate_rows(folder,MAIN,seal);dump(R/'INDEPENDENT_AUDIT.json',{'rows':audits})
    clock('independent physical audit checkpoint before opening main evaluator keys')
    comparison=paired(folder,MAIN,seal,audits);dump(R/'PAIRED.json',comparison)
    (R/'PAIRED_TABLE.md').write_text(table_text(comparison));clock('main grading checkpoint')
    rebuild();manifest()


def rebuild():
    verify_freeze();clock('before empty storage reconstruction');folder=G/'empty_rebuild'
    assert not folder.exists();folder.mkdir()
    source=G/'main';seal=read(R/'OUTPUT_SEAL.json')
    hashes=generate(folder,[(s,20,6) for s in MAIN])
    assert hashes==seal['packets']
    # Search is deliberately not repeated; copy sealed outputs as immutable inputs.
    for seed in MAIN:
        for arm in ARMS:
            name=f'output_{seed}_{arm}.json'
            (folder/'solver'/name).write_bytes((source/'solver'/name).read_bytes())
    audits=validate_rows(folder,MAIN,seal)
    comp=paired(folder,MAIN,seal,audits)
    # Auditor wall times are deliberately excluded from deterministic numerical prose.
    semantic_compare(comp,read(R/'PAIRED.json'))
    dump(folder/'PAIRED.json',comp);(folder/'TABLE.md').write_text(table_text(comp))
    check_table(table_text(comp),(R/'PAIRED_TABLE.md').read_text())
    checks={'deterministic_packets':len(MAIN),'replacement_search_performed':False,
            'sealed_witnesses_reaudited':sum(a['status']=='SAT' for a in audits),
            'reconstructed_arm_encodings':2*len(MAIN),'paired_summary_exact':True,
            'numerical_table_and_prose_exact':True,'empty_start':True,
            'source_packet_hashes_equal':True}
    dump(R/'REBUILD.json',checks);clock('empty storage reconstruction checkpoint')


def manifest():
    files=[]
    for path in sorted(G.rglob('*')):
        if path.is_file():files.append({'path':str(path.relative_to(R)),**digest(path)})
    dump(R/'GENERATED_MANIFEST.json',{'files':files})
    clock('manifest checkpoint')


if __name__=='__main__':
    try:
        os.nice(5)
    except PermissionError:
        print("Own-process niceness unavailable in sandbox; serial worker retained",flush=True)
    mode=sys.argv[1]
    if mode=='prepare':
        clock('recorded start; design before tests');barrier();route_controls();freeze()
    elif mode=='pilot':pilot()
    elif mode=='main':main()
    elif mode=='manifest':manifest()
    else:raise ValueError(mode)
