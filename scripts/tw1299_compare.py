"""Conditional TCROUND59 comparison required when the component diagnosis stops."""
from tw1299_run import *

def call(tag,packet,cap=1200):
    elapsed=clock('tcround_'+tag,solver=True);assert LIMIT-elapsed>cap+300,'CLOSEOUT_RESERVE'
    ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists();write(ip,packet)
    start=time.monotonic();env=os.environ.copy();env['TQ1283_STARTED_MONO']=str(start)
    with op.with_suffix('.log').open('w') as fd:
        ch=subprocess.Popen([PY,'-B','scripts/tw1299_tcround.py',str(ip),str(op),str(cap)],stdout=fd,stderr=subprocess.STDOUT,env=env)
        event('CHILDREN',dict(event='launch',tag=tag,pid=ch.pid,cap=cap))
        try:
            ch.wait(timeout=cap);assert ch.returncode==0,(tag,ch.returncode,op.with_suffix('.log').read_text()[-2000:])
        finally:
            if ch.poll() is None:ch.kill();ch.wait()
            event('CHILDREN',dict(event='reap',tag=tag,pid=ch.pid,returncode=ch.returncode,seconds=time.monotonic()-start))
    assert op.exists();dump('SEAL_'+tag,dict(sealed_utc=utc(),output=pin(op),log=pin(op.with_suffix('.log'))))
    return read(op)

def ensure_controls():
    if not (R/'TCROUND_CONTROLS.json').exists():
        dump('TCROUND_PRECHECK_PROTOCOL',dict(utc=utc(),purpose='Known-key59/83 independent adapter checks only',cap_seconds=30,numerical_workers=1,pins=[pin(ROOT/'scripts/tw1299_tcround.py'),pin(ROOT/'scripts/tw1299_compare.py')]))
        controls=[]
        for n in (59,83):
            key,_=keygen(129914000+n,n);rng=random.Random(n+1);pt=[[rng.randrange(27) for _ in range(l)] for l in L]
            p=dict(n=n,a=27,readers=readers(n),ciphertext=encrypt(pt,key,n),crib=pt,language='en',fixed_q=key['q'],fixed_actions={str(j):t for j,t in enumerate(key['T'])})
            out=call('tcround_control'+str(n),p,30);assert out['keys'];got=out['keys'][0]
            assert certificate(p,dict(T=got['T'],q=inverse(got['q'])),pt)
            controls.append(dict(n=n,certificate=True,seconds=out['seconds']))
        dump('TCROUND_CONTROLS',dict(utc=utc(),rows=controls,status='PASS'))
    controls=read(R/'TCROUND_CONTROLS.json')['rows']
    for n in (59,83):
        tag='tcround_control'+str(n);p=read(G/'inputs'/(tag+'.json'));op=G/'outputs'/(tag+'.json')
        assert pin(op)==read(R/('SEAL_'+tag+'.json'))['output']
        got=read(op)['keys'][0];assert certificate(p,dict(T=got['T'],q=inverse(got['q'])),got['plaintext'])
    return controls

def run():
    clock('tcround_comparison_before');s=read(R/'STAGE1.json');assert s['decision'] in ('unexplained','mixed')
    targets=[r for r in s['rows'] if r['arm']=='B' and not r['success']]
    freeze=dict(utc=utc(),targets=[r['case'] for r in targets],cap=1200,workers=1,solver='Pinned1256 soft120s/240iterations, top8 legal moves per letter,64-key beam,128 moved-row retractable SAT assumptions; exact folded1245 completion. No identity assumptions.',purpose='Diagnose failure of restricted1292 moves arm; no retuning and no fresh-validation credit. Stop after this comparison as frozen for mixed/unexplained Stage1.',pins=[pin(ROOT/'scripts/tw1299_tcround.py'),pin(ROOT/'scripts/tw1299_compare.py'),pin(ROOT/'scripts/rd1256_solver.py'),pin(ROOT/'scripts/tc1245_sat.py'),pin(ROOT/'scripts/tc1245_model.py'),pin(ROOT/'scripts/tc1245_fold.py')])
    dump('TCROUND_COMPARISON_PROTOCOL',freeze)
    controls=ensure_controls()
    rows=[]
    for r in targets:
        tag='tcround_'+r['case'];p=read(G/'inputs'/(r['tag']+'.json'));out=call(tag,p)
        if out['keys']:
            got=out['keys'][0];key=dict(T=got['T'],q=inverse(got['q']));cert=certificate(p,key,got['plaintext']);assert cert
        else:
            key=dict(q=p['fixed_q'],T=out['rounding']['best_T']);cert=False
        e=projection(p,key);assert certificate(p,key,e['plaintext'])==cert
        ans=read(G/'answers'/(r['case']+'.json'))
        rows.append(dict(case=r['case'],status=out['status'],reason=out.get('reason'),certified=cert,seconds=out['seconds'],selected_objective=e['objective'],true_objective=r['true_objective'],B_selected_objective=r['selected_objective'],names_correct=sum(x==y for x,y in zip(key['q'],ans['key']['q'])),move_rows_exact=sum(x==y for x,y in zip(key['T'],ans['key']['T'])),identity_count=sum(t==list(range(p['n'])) for t in key['T']),selected_key=key,selection_kind='certified SAT/round/beam key' if cert else 'rounded proposal only, no completed SAT key',replay=cert))
        dump('TCROUND_COMPARISON',dict(utc=utc(),controls=controls,rows=rows));checkpoint('tcround_'+r['case'])
    checkpoint('tcround_comparison');print('TCROUND COMPARISON COMPLETE',[(r['case'],r['status'],r['certified']) for r in rows])

if __name__=='__main__':
    if '--controls' in sys.argv:ensure_controls()
    else:run()
