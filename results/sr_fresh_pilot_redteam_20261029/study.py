"""Serial, synthetic-only step218 controller. No actual Eye data."""
import collections,datetime,hashlib,importlib.util,itertools,json,math,os,re,statistics,subprocess,sys,time
from pathlib import Path
from independent import RNG,make_key,encode,decode,legal,runs
from finalizer import decide
from structural import windows,summary
from precheck import pvalue
P=Path(__file__).resolve().parent; G=P/'generated'; ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2'); START=datetime.datetime.fromisoformat('2026-10-29T17:37:45+00:00'); DEADLINE=START.timestamp()+10800
OPEN=[24,24,24,5,9,5,20,20,20]; LENGTHS=[98,102,117,101,136,123,118,119,113]
TREE=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
def clock(stage):
    n=datetime.datetime.now(datetime.timezone.utc); elapsed=(n-START).total_seconds()
    with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=n.isoformat(),charged_seconds=elapsed))+'\n')
    if elapsed>=10800: raise RuntimeError('three hour deadline')
    return elapsed
def digest(p):
    b=Path(p).read_bytes(); return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def lines(p):return [json.loads(s) for s in Path(p).read_text().splitlines() if s]
def write_lines(p,rows):
    with open(p,'x') as f:
        for x in rows:f.write(json.dumps(x,separators=(',',':'),allow_nan=False)+'\n')
def worker(mode,rows):
    env=os.environ.copy();env.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',UV_THREADPOOL_SIZE='1',TMPDIR=str(G),XDG_CACHE_HOME=str(G))
    q=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker.cjs'),mode],input=''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows),text=True,capture_output=True,env=env,check=True,timeout=max(1,DEADLINE-time.time()-1200))
    return [json.loads(s) for s in q.stdout.splitlines()]
def tree(a):
    return [next((k for k,(x,y) in enumerate(zip(a[i],a[j])) if x!=y),min(len(a[i]),len(a[j]))) for i,j in itertools.combinations(range(9),2)]
def audit_source(q):
    assert list(map(len,q['pt']))==LENGTHS
    assert q['edit_source_match']
    a=[x[:] for x in q['original_pt']]
    for e in q['edits']:
        assert e['L']==3 and e['at']==e['fork']+1 and e['members'] in e['children'] and len(e['tokens'])==3
        for i in e['members']:a[i][e['at']:e['at']+3]=e['tokens']
    assert a==q['pt'] and tree(q['pt'])==TREE and tree(q['S'])==TREE
    assert [e['fork'] for e in q['edits']]==[2,5,9,20,24]
def shuffle(k,t):
    r=RNG('alphabet-key-shuffle',t); pi=r.shuffle(list(range(len(k['read'])))); z=dict(k)
    for field in ('read','actions','pairs','attempts'):z[field]=[k[field][i] for i in pi]
    z['shuffle_pi']=pi
    return z
def packet(q,k,arm,control):
    s=[encode(x,k['deck'],k['read'],k['actions']) for x in q['pt']]
    assert tree(s)==tree(q['pt']) and all(x!=y for a in s for x,y in zip(a,a[1:]))
    assert all(legal(a,k['read'][i],k['read']) for i,a in enumerate(k['actions']))
    return dict(trial=q['trial'],language=q['language'],arm=arm,control=control,S=s,pt=q['pt'],key=k,book=q['book'],edits=q['edits'],original_pt=q['original_pt'],source_attempts=q['structural_attempts'],source_rejections=q['rejections'])
def gen(trials,dest):
    qs=worker('source',[dict(trial=t) for t in trials]); rows=[]
    for q in qs:
        audit_source(q); b=q['key']; sr=make_key(b,q['trial'])
        for arm,k in [('SR',sr),('TB3',b)]:
            for control in (False,True):rows.append(packet(q,shuffle(k,q['trial']) if control else k,arm,control))
    write_lines(dest,rows)
    for q in rows:
        for ct,pt in zip(q['S'],q['pt']): assert decode(ct,q['key']['deck'],q['key']['read'],q['key']['actions'])==pt
    return len(rows)
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(s); s.loader.exec_module(m);return m
def pins():
    x=json.loads((ROOT/'results/marathon15_20261029/MODULE_PINS.json').read_text())['pins']; out=[]
    for item in x:
        p=item['path']
        if '/scripts/' in p or '/sources/' in p or '/data/reference_texts/' in p or '/data/raw/gutenberg_' in p or p.endswith('/results/tc_late_onset_20261029/worker.cjs') or p.endswith('/results/two_class_deck_20261029/worker.cjs') or p.endswith('/results/marathon8b_20261029/FINGERPRINT_CARD_V2.json') or p.endswith('/results/marathon14_20261029/independent.py'):
            actual=digest(p); assert actual['sha256']==item['sha256'] and actual['bytes']==item['bytes'],p;out.append(actual)
    for p in ['independent.py','precheck.py','finalizer.py','study.py','worker.cjs','structural.py','barrier.py']:out.append(digest(P/p))
    return out
def balanced():
    arms=[[],[]];i=218020000
    while min(map(len,arms))<16:
        k=0 if i%9<3 else 1
        if len(arms[k])<16:arms[k].append(i)
        i+=1
    return [v for pair in zip(*arms) for v in pair]
def dist(v):
    a=sorted(x for x in v if x is not None and not math.isnan(x));return dict(n=len(a),missing=len(v)-len(a),median=statistics.median(a) if a else None,range=[a[0],a[-1]] if a else None)
def lags(s):
    c=[0]*64
    for i,j in itertools.combinations(range(9),2):
        a,b=s[i],s[j]; end=min(len(a),len(b));d=next((k for k in range(end) if a[k]!=b[k]),end)
        if 0<d<end:
            for k in range(1,min(64,end-1-d)+1):c[k-1]+=a[d+k]==b[d+k]
    return c
def regex_runs(S,drop=False):
    lengths=[];n=0
    for i,j in itertools.combinations(range(9),2):
        if drop and (i,j)==(0,1):continue
        a,b=S[i],S[j];end=min(len(a),len(b));d=next((t for t in range(end) if a[t]!=b[t]),end)
        if not 0<d<end:continue
        word=''.join('1' if a[t]==b[t] else '0' for t in range(d+1,min(end,d+65)))
        lengths += [len(x) for x in re.findall('1+',word)];n+=word.count('1')
    return dict(Lmax=max(lengths,default=0),N4=sum(x>=4 for x in lengths),N8=sum(x>=8 for x in lengths),RF=sum(x for x in lengths if x>=2)/n if n else None,returns=n)
def main():
    mode=sys.argv[1];clock('before '+mode)
    if mode=='freeze':
        assert json.loads((P/'BARRIER.json').read_text())['status']=='PASS';trials=balanced(); assert not (G/'pilot.jsonl').exists() and not (G/'rest.jsonl').exists()
        p=dict(trials=trials,namespace=218000000,source='T121 TB3 arm-A+BE3, salt 121000000; TC key salt 109 retained; shared per pair',law='SR rings 41/42, forward then cross swaps; c=.015673386; 16 local/cross swaps, whole transcript reject at 100000',order='shuffle F,N, shuffle F,N for 41 Bernoulli common crosses; per proposal unused tip then 16 x/Bernoulli/y; diagnostic alphabet shuffle uses same trial and namespace',rule='positive mean SR-TB3 Lmax, inclusive exact one-sided sign-flip p<.01, six structure counts >=4 and zero doubles',pilot='first four fixed groups; no score-based selection; remaining 28 only after correctness and conservative time forecast',controls='one joint alphabet-reader/action shuffle per arm; structured, not unreadable-text nulls',pins=pins())
        save(P/'PROTOCOL.json',p);save(P/'PROTOCOL_SHA.json',digest(P/'PROTOCOL.json'))
    elif mode=='pilot':
        p=json.loads((P/'PROTOCOL.json').read_text()); t=time.monotonic();n=gen(p['trials'][:4],G/'pilot.jsonl');elapsed=time.monotonic()-t
        remaining=DEADLINE-time.time();forecast=elapsed*10+1200
        assert n==16 and remaining>forecast,(elapsed,remaining,forecast)
        save(P/'PILOT_CHECK.json',dict(packets=n,seconds=elapsed,forecast_seconds=forecast,remaining_seconds=remaining,pass_correctness=True,pass_forecast=True,sha256=digest(G/'pilot.jsonl')['sha256']))
    elif mode=='rest':
        assert json.loads((P/'PILOT_CHECK.json').read_text())['pass_forecast']; p=json.loads((P/'PROTOCOL.json').read_text());gen(p['trials'][4:],G/'rest.jsonl')
        allrows=lines(G/'pilot.jsonl')+lines(G/'rest.jsonl');assert len(allrows)==128
        save(P/'CIPHERTEXT_SEAL.json',dict(pilot=digest(G/'pilot.jsonl'),rest=digest(G/'rest.jsonl'),packets=128))
    elif mode=='score':
        assert (P/'CIPHERTEXT_SEAL.json').exists(); rows=lines(G/'pilot.jsonl')+lines(G/'rest.jsonl'); scored=worker('score',rows)
        card=module('card',ROOT/'scripts/marathon8b_card_20261029.py'); audit=module('audit',ROOT/'results/marathon14_20261029/independent.py')
        out=[]; maxerr=0
        for j,(q,z) in enumerate(zip(rows,scored)):
            q.update(z); k=q['key']; assert len(q['S'])==9
            for ct,pt in zip(q['S'],q['pt']):
                assert decode(ct,k['deck'],k['read'],k['actions'])==pt and encode(pt,k['deck'],k['read'],k['actions'])==ct
            s,_=card.score(q); full=runs(q['S']); drop=runs(q['S'],(0,1));assert full==regex_runs(q['S']) and drop==regex_runs(q['S'],True)
            if q['trial'] in json.loads((P/'PROTOCOL.json').read_text())['trials'][:8] and not q['control']:
                d=audit.measure(q,OPEN)
                for name in ('flatness','b','bc','T_b','T_bc','EW_b'):
                    maxerr=max(maxerr,abs(d[name]-s[name]));assert abs(d[name]-s[name])<1e-8
                assert d['S2']==q['values']['S2'] and abs(d['C6']-q['values']['C6'])<1e-8
                h=windows(q['S']); order=lambda h:(h['i'],h['j'],h['start'],h['end'],h['offset'],tuple(tuple(x) for x in h['arrows']))
                assert sorted(map(order,h))==sorted(map(order,q['H']))
                st=summary(q['S'],h)
                for name in ('passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures'):assert st[name]==s[name],(name,st[name],s[name])
            lc=lags(q['S']);assert sum(lc[:32])==q['values']['S2']
            out.append(dict(trial=q['trial'],language=q['language'],arm=q['arm'],control=q['control'],full=full,dropped=drop,scalars={k:s[k] for k in ('flatness','b','bc','T_b','T_bc','EW_b','doubles')},card=s,hits=s['hits'],S2=q['values']['S2'],C6=q['values']['C6'],E8=(sum(lc[:8])/q['values']['S2'] if q['values']['S2'] else None),source_attempts=q['source_attempts'],key_attempts=q['key']['attempts']))
        write_lines(G/'score_rows.jsonl',out);save(P/'VALIDATION.json',dict(packets=len(rows),roundtrip_characters=sum(sum(map(len,q['pt'])) for q in rows),independent_scalar_and_structure_pairs=8,max_scalar_error=maxerr,independent_run_counts=256))
    elif mode=='final':
        rows=lines(G/'score_rows.jsonl'); pairs=[]; fields=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements']
        for t in json.loads((P/'PROTOCOL.json').read_text())['trials']:
            a=next(x for x in rows if x['trial']==t and x['arm']=='SR' and not x['control']);b=next(x for x in rows if x['trial']==t and x['arm']=='TB3' and not x['control'])
            pairs.append(dict(trial=t,language=a['language'],sr=a['full']['Lmax'],tb3=b['full']['Lmax'],floors=[a['hits'][k] for k in fields],doubles=a['scalars']['doubles']))
        result=decide(pairs); result['per_language']={l:statistics.mean(r['sr']-r['tb3'] for r in pairs if r['language']==l) for l in ('en','fi')};result['paired_rows']=pairs
        assert result['p']==pvalue([r['sr']-r['tb3'] for r in pairs]);bad=[dict(x) for x in pairs];bad[0]['sr']=None
        try:decide(bad)
        except ValueError:pass
        else:raise AssertionError('corrupted aggregate row accepted')
        result['distributions']={arm:{name:dist([(r['full'].get(name) if name in ('Lmax','N4','N8','RF') else r['scalars']['b'] if name=='b' else r.get(name)) for r in rows if r['arm']==arm and not r['control']]) for name in ('Lmax','N4','N8','RF','b','S2','C6','E8')} for arm in ('SR','TB3')}
        result['any13']={arm:sum(r['full']['Lmax']>=13 for r in rows if r['arm']==arm and not r['control']) for arm in ('SR','TB3')}
        result['dropped']={arm:{name:dist([r['dropped'][name] for r in rows if r['arm']==arm and not r['control']]) for name in ('Lmax','N4','N8','RF')} for arm in ('SR','TB3')}
        card=module('card',ROOT/'scripts/marathon8b_card_20261029.py')
        result['card_containment']={arm:card.summarize([r['card'] for r in rows if r['arm']==arm and not r['control']]) for arm in ('SR','TB3')}
        result['source_attempts']=dist([r['source_attempts'] for r in rows if r['arm']=='SR' and not r['control']])
        attempts=[n for r in rows if r['arm']=='SR' and not r['control'] for n in r['key_attempts']]
        result['sr_key_attempts']=dict(total=sum(attempts),transcripts=len(attempts),max=max(attempts))
        result['diagnostic_runs']={arm:{name:dist([r['full'][name] for r in rows if r['arm']==arm and r['control']]) for name in ('Lmax','N4','N8','RF')} for arm in ('SR','TB3')}
        save(P/'RESULTS.json',result)
    else:raise ValueError(mode)
    clock('checkpoint '+mode)
if __name__=='__main__':main()
