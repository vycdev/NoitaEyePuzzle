"""Unchanged981 search/988 generator consumer with step991 owned IO."""
from fpm991_common import *
from fpm991_models import CATALOG
from fpm991_physical import replay

def launch(name,model,ct,crib,cap=60,fixedq=None,domains=None):
    check_new(cap,300)
    spec=next(x for x in CATALOG if x['id']==model)
    domains=spec['domains'] if domains is None else domains
    args=[83,27,9,27,cap,1000,0,0,-1]
    for d in domains:args += [len(d)]+d
    args += [-1]*83 if fixedq is None else fixedq
    for body,c in zip(ct,crib):args += [len(body),len(c)]+body+c
    ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl')
    assert not ip.exists() and not op.exists(),'No scientific call overwrite'
    ip.write_text(' '.join(map(str,args))+'\n');start=time.monotonic();utc_start=time.time_ns()
    fi=ip.open();fo=op.open('w')
    p=subprocess.Popen([str(G/'engine'),str(G/'tables'/(model+'.actions'))],stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True)
    return dict(name=name,model=model,ct=ct,crib=crib,cap=cap,domains=domains,ip=ip,op=op,start=start,utc_start=utc_start,fi=fi,fo=fo,process=p)

def finish(context):
    name,model,ct,crib,cap,domains,ip,op,start,utc_start,fi,fo,p=[context[k]for k in ['name','model','ct','crib','cap','domains','ip','op','start','utc_start','fi','fo','process']]
    _,stderr=p.communicate(timeout=max(1,cap+30-(time.monotonic()-start)));fi.close();fo.close()
    assert p.returncode==0,stderr
    rows=[json.loads(s)for s in op.read_text().splitlines()];s=rows[-1];hs=rows[:-1]
    waited=time.monotonic()-start
    # A blocking two-child scheduler needs no helper threads or polling. Final
    # output mtime measures a child that finished while its sibling was joined.
    # Add10ms overhead, bounded by the observed complete monotonic interval.
    file_wall=max(0,(op.stat().st_mtime_ns-utc_start)/1e9)
    wall=min(waited,max(s['seconds'],file_wall)+.01)
    s.update(name=name,model=model,wall_seconds=wall,controller_join_upper_seconds=waited,wall_method='final outputmtime+10ms bounded by observed monotonicjoin; native search seconds lowerbound',input_sha256=sha(ip),output_sha256=sha(op),cap_seconds=cap,domain=math.prod(map(len,domains)))
    assert s['hits']==len(hs)
    if s['exhaustive']:assert s['words']==math.prod(map(len,domains))
    for h in hs:
        replay(model,h['w'],h['q'],h['text'],ct)
        assert all(b[:len(c)]==c for b,c in zip(h['text'],crib))
    append(G/'calls991.jsonl',s)
    print(name,s['status'],s['hits'],round(s['wall_seconds'],4),flush=True)
    return s

def call(name,model,ct,crib,cap=60,fixedq=None,domains=None):
    context=launch(name,model,ct,crib,cap,fixedq,domains)
    try:return finish(context)
    finally:
        if context['process'].poll()is None:context['process'].terminate();context['process'].wait(timeout=10)
        context['fi'].close();context['fo'].close()

def batch(jobs):
    assert 1<=len(jobs)<=2
    start=time.monotonic();contexts=[]
    try:
        for job in jobs:contexts.append(launch(**job))
        rows=[finish(c)for c in contexts]
    finally:
        for c in contexts:
            if c['process'].poll()is None:c['process'].terminate();c['process'].wait(timeout=10)
            c['fi'].close();c['fo'].close()
    overlap=max(0,sum(s['wall_seconds']for s in rows)-(time.monotonic()-start))
    append(G/'overlap.jsonl',dict(name=jobs[0]['name'],seconds=overlap))
    return rows

def hits(name):
    return [json.loads(s)for s in (G/'outputs'/(name+'.jsonl')).read_text().splitlines()][:-1]
