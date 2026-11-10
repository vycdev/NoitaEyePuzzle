"""Whole-prefix1256 fit, followed by retractable exact puzzle extension."""
from pf1275_puzzle import *
import numpy as np,heapq
from threading import Timer
from tc1245_sat import MatrixWords,Cap
RANK=8;BEAM=64;MASS=.01;MAX_ROWS=16;MIN_ROWS=8;MAX_ASSUMPTIONS=128
_tree=ast.parse((ROOT/'scripts/rx1254_soft.py').read_text())
exec(compile(ast.Module(body=[v for v in _tree.body if isinstance(v,ast.FunctionDef)],type_ignores=[]),'pinned1254soft','exec'),globals())
defs('scripts/rd1256_solver.py',{'local_legal','candidates','replay','round_tables','exact','solve'},globals())
prefix_solve=solve

def ambiguity(p,key,output,stop):
    """A whole-move uniqueness query per letter; caps never imply pinned.

    The activation clause asks for any row different from the certified move.
    Only UNSAT after exact refinements proves a move pinned by this prefix.
    """
    z=dict(p,cap=stop);w=MatrixWords(z,output);rows=[];timer=Timer(max(.01,w.search_cap-w.elapsed()),w.s.interrupt);timer.daemon=True;timer.start()
    try:
        if not w.setup():raise AssertionError('CERTIFIED_PREFIX_BECAME_UNSAT')
        for j in range(w.a):
            if j in w.literal_T:rows.append(dict(letter=j,status='PINNED_FIXED'));continue
            act=w.ids.id();w.clause(-act,*[-w.action[j][r][v] for r,v in enumerate(key['T'][j])]);status='UNKNOWN'
            while True:
                w.checktime();ok=w.s.solve_limited(assumptions=[act],expect_interrupt=True);w.rounds+=1
                if ok is None:raise Cap('AMBIGUITY_TIME_CAP')
                if not ok:status='PINNED_UNSAT';break
                sm={v for v in w.s.get_model() if v>0};T,q,pt=w.candidate(sm)
                if w.gate_refine(sm,T):continue
                bad=w.scalar_conflicts(T,q,pt)
                if bad:
                    for c in [v for v in bad if (v[1],v[0]) not in w.active_obs][:4]:w.product(c[1],c[0])
                    continue
                alternative=dict(T=T,q=q,plaintext=pt);model.verify(p,alternative)
                status='AMBIGUOUS_WITNESS';write(str(output)+f'.alternative_{j}.json',alternative);break
            rows.append(dict(letter=j,status=status));w.clause(-act)
    except Cap as e: rows.append(dict(reason=str(e)))
    finally:timer.cancel();timer.join();w.s.delete()
    tested={v['letter'] for v in rows if 'letter' in v}
    rows.extend(dict(letter=j,status='UNKNOWN_UNTESTED') for j in range(w.a) if j not in tested)
    pinned=[v['letter'] for v in rows if v.get('status','').startswith('PINNED')]
    return dict(queries=rows,pinned=pinned,not_proved_pinned=[j for j in range(w.a) if j not in pinned],seconds=w.elapsed())

def extension(p,key,output,stop,pinned=()):
    """Use decoded letters and candidate moves only as retractable assumptions.

    A contradiction releases all unproved moves in its causal history. Read
    positions are fixed by the narrow law; exact suffix letter variables choose
    the read event. Core release retracts candidate rows and decoded suffixes.
    No soft-letter fit, source text, or answer enters this search.
    """
    present={v for row in p['crib'] for v in row if v is not None}
    fw=forward(p,key['T'],resolved=present|set(pinned));contradictions=[]
    if fw['complete']:return dict(status='SAT',keys=[fw['key']],backtracks=0,contradictions=[],mode='FORWARD',decoded=fw['plaintext'])
    contradictions.append(fw['contradiction']);involved=set(fw['contradiction']['involved_letters'])-set(pinned)
    z=dict(p,cap=stop);w=MatrixWords(z,output);active=[];released=[];status='CAPPED';reason='BOUNDED_EXTENSION';keys=[]
    timer=Timer(max(.01,w.search_cap-w.elapsed()),w.s.interrupt);timer.daemon=True;timer.start()
    try:
        if not w.setup():status='UNSAT';reason='EXACT_FULL_PROBLEM_CONTRADICTION'
        else:
            for j in range(w.a):
                if j in w.literal_T or j in involved:continue
                for r,v in enumerate(key['T'][j]):
                    lit=w.action[j][r][v]
                    if abs(lit)!=w.true:active.append(dict(kind='move',letter=j,row=r,value=v,lit=lit))
            for b,row in enumerate(fw['plaintext']):
                for t,x in enumerate(row):
                    if p['crib'][b][t] is None:
                        lit=w.x[w.cells[b][t]][x]
                        if abs(lit)!=w.true:active.append(dict(kind='suffix',cell=[b,t],value=x,lit=lit))
            w.s.set_phases([w.action[j][r][v] for j,row in enumerate(key['T']) for r,v in enumerate(row) if abs(w.action[j][r][v])!=w.true])
            while len(released)<128 and w.rounds<2048:
                w.checktime();ok=w.s.solve_limited(assumptions=[v['lit'] for v in active],expect_interrupt=True);w.rounds+=1
                if ok is None:raise Cap('EXTENSION_SAT_TIME_CAP')
                if not ok:
                    if not active:status='UNSAT';reason='EXACT_FULL_PROBLEM_UNSAT';break
                    core=set(w.s.get_core() or [v['lit'] for v in active]);hits=[v for v in active if v['lit'] in core]
                    suffix=[v for v in hits if v['kind']=='suffix']
                    if suffix:
                        victim=min(suffix,key=lambda v:(v['cell'][1],v['cell'][0]));b,t=victim['cell']
                        removed=[v for v in active if v['kind']=='suffix' and (v['cell'][1],v['cell'][0])>=(t,b)]
                    else:
                        j=next((v['letter'] for v in hits if v['letter'] not in pinned),None)
                        if j is None:raise AssertionError('PROVED_PINNED_CORE_WITH_NO_SUFFIX')
                        removed=[v for v in active if v['kind']=='move' and v['letter']==j]
                        involved.add(j)
                    ids={id(v) for v in removed};active=[v for v in active if id(v) not in ids]
                    released.append(dict(core_size=len(core),removed=[{k:x for k,x in v.items() if k!='lit'} for v in removed]));continue
                sm={v for v in w.s.get_model() if v>0};T,q,pt=w.candidate(sm)
                if w.gate_refine(sm,T):continue
                bad=w.scalar_conflicts(T,q,pt)
                if bad:
                    for c in [v for v in bad if (v[1],v[0]) not in w.active_obs][:4]:w.product(c[1],c[0])
                    continue
                k=dict(T=T,q=q,plaintext=pt);model.verify(p,k);w.checktime();keys=[k];status='SAT';reason='EXACT_FULL_REENCRYPTION';break
    except Cap as e:reason=str(e)
    finally:timer.cancel();timer.join();w.progress('extension_finished');w.s.delete()
    return dict(status=status,reason=reason,keys=keys,backtracks=len(released),contradictions=contradictions,released=released,searched_letters=sorted(involved),read_positions='fixed model bank; suffix read events exact variables',seconds=w.elapsed(),mode='RETRACTABLE_EXACT',decoded=fw['plaintext'])

def solve(p,output):
    start=float(os.environ.get('TC1245_CASE_STARTED_MONO',time.monotonic()));cap=p['cap'];q=truncated(p);q['cap']=min(cap-60,840)
    prefix=prefix_solve(q,str(output)+'.prefix.json')
    summary=dict(status='CAPPED',reason='PREFIX_CERTIFICATE_FAILED',keys=[],prefix_status=prefix['status'],prefix_seconds=time.monotonic()-start,prefix_key_count=len(prefix.get('keys',[])),prefix_lengths=list(map(len,q['crib'])),prefix_copies=len(q['copies']))
    write(str(output)+'.prefix.summary.json',summary)
    if prefix.get('keys'):
        key=prefix['keys'][0];model.verify(q,key)
        stop=min(time.monotonic()-start+30,cap-35)
        amb=ambiguity(q,key,str(output)+'.ambiguity.json',stop) if stop-time.monotonic()+start>2 else dict(pinned=[0],not_proved_pinned=list(range(1,27)),queries=[])
        write(str(output)+'.ambiguity.json',amb)
        ext=extension(p,key,str(output)+'.extension.json',cap-10,amb['pinned']);write(str(output)+'.extension.json',ext)
        summary.update(status=ext['status'],reason=ext.get('reason','FORWARD_EXACT'),keys=ext['keys'],extension=ext,ambiguity=amb)
    summary['seconds']=time.monotonic()-start;write(output,summary);return summary
if __name__=='__main__':
    mode,ip,op=sys.argv[1:];p=read(ip)
    if mode=='checks':
        from pf1275_checks import checks
        out=checks(p,op)
    else:out=solve(p,op)
    print(out['status'],flush=True)
