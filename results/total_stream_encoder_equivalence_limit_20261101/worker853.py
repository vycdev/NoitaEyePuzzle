import os,sys,signal,faulthandler,resource,time,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));faulthandler.enable()
signal.alarm(0)
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):signal.setitimer(timer,0)
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[name]='1'
os.environ.update(TMPDIR=str(HERE/'generated/tmp'),XDG_CACHE_HOME=str(HERE/'generated/cache'),PYTHONDONTWRITEBYTECODE='1')
print('STEP853_ENTRY '+sys.argv[1],file=sys.stderr,flush=True)
if sys.argv[1]=='probe':
    signal.signal(signal.SIGTERM,lambda *_:sys.exit(23))
    print('OWNED_READY',flush=True);signal.pause();raise SystemExit(99)
limit=20 if sys.argv[1]=='controls' else 12
resource.setrlimit(resource.RLIMIT_CPU,(limit,limit+1))
import route853 as R,decl853 as D
G=HERE/'generated'
if sys.argv[1]=='controls':
    controls=[];tot=R.meter()
    cases=[('law-a','a','law',None,False,'COMPLETE'),('law-b','b','law',None,False,'COMPLETE'),('cap','a','law',None,False,'INCOMPLETE'),('late','a','late',None,False,'COMPLETE'),('inverse-update','a','inverseupdate',None,False,'COMPLETE'),('false-prefix','a','law','prefix-equivalent',True,'COMPLETE')]
    cases += [(f,'a','law',f,False,'COMPLETE') for f in ('omit-machine','omit-empty','omit-unreachable','free-memory','verdict','report-corruption','truncation')]
    lawful={}
    for name,engine,mode,fault,prefix,status in cases:
        result=R.run(G/('control-'+name),engine,mode,'prefix' if prefix else True,fault,status)
        expected=name in ('law-a','law-b','cap')
        assert result['consumer']['accepted']==expected,(name,result)
        assert result['consumer']['rows_checked']==(3 if prefix else 24)
        if prefix:
            assert result['summary']['differences']==0 and result['observer_issues']==0
            assert result['consumer']['error_count']==1
        if mode in ('late','inverseupdate'):assert result['observer_issues']>0
        for k,v in result['meter'].items():tot[k]+=v
        controls.append(dict(name=name,expected_accept=expected,seal=result))
        if expected:lawful[name]=result
    assert lawful['law-a']['streams']==lawful['law-b']['streams']
    # Actual delayed-halt and prefix/covariance checks on fully generated paths.
    p=json.loads((G/'control-law-a/parsed.json').read_text())['physical']
    a=p['H4-control:000'];b=p['H4-control:0000']
    assert a['base']['wire']==a['program']['wire']
    assert b['base']['wire'][:3]==b['program']['wire'][:3] and b['base']['wire'][3]!=b['program']['wire'][3]
    assert b['program']['wire'][:3]==a['program']['wire']
    named=p['transport-control:0000']
    assert named['source']==[1]*4 and named['program']['wire']==[2-c for c in b['program']['wire']]
    assert named['program']['forward_states'][0]['q']=='K3'
    # Control collection/reads/checks have explicit spare provisions.
    tot['bytes']+=2*(G/'control-law-a/parsed.json').stat().st_size
    tot['labels']+=1000;tot['records']+=100;tot['pairs']+=100
    for k,v in tot.items():assert v<=D.CONTROL[k],(k,v,D.CONTROL[k])
    (HERE/'CONTROLS.json').write_text(R.canonical(dict(cases=controls,meter=tot,lawful=3,rejected=10,delayed_event=4,prefix_length=3,initial_halt=True,covariance=True))+'\n')
else:
    name,engine,mode=sys.argv[1:4]
    result=R.run(G/name,engine,mode)
    if mode=='law':
        assert result['consumer']['accepted'] and result['observer_issues']==0
        assert result['summary']['rows']==1068 and result['summary']['epsilon']==76
        assert result['consumer']['divergence'].get('5')==2
    else:
        assert not result['consumer']['accepted'] and result['observer_issues']>0
        assert result['consumer']['wire_violations']>0 and result['consumer']['inverse_violations']>0
        assert result['consumer']['epsilon_bad']==0
        assert not any('double' in k for k in result['issue_counts'])
    (HERE/(name.upper()+'.json')).write_text(R.canonical(result)+'\n')
