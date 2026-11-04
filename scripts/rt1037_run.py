"""Serialize only synthetic puzzle packets; every primary call is journaled."""
from rt1037_common import *

MODEL = ROOT/'results/language_naming_1013_20261104/generated/models/A27_order5.bin'

def normalize(p):
    return dict(n=p.get('n',p.get('N',83)),a=p.get('a',p.get('A',27)),
                cipher=p.get('cipher',p.get('ct')),crib=p.get('crib',p.get('cr',p.get('prefixes'))),
                domains=p.get('domains',p.get('dom')),q=p.get('q'))

def solve(name, packet, mode=1, cap=300, seed=1037000000, fault=0):
    assert name.startswith(('control','fault','exposed','replay','pilot','gate','oracle'))
    p=normalize(packet);n,a=p['n'],p['a']
    assert p['cipher'] is not None and p['crib'] is not None
    data=[n,a,len(p['cipher']),mode,cap,seed,fault]
    domains=p['domains'] or [list(range(a))]*4
    for d in domains:data.extend([len(d),*d])
    data.extend(p['q'] or [-1]*n)
    for c,k in zip(p['cipher'],p['crib']):data.extend([len(c),len(k),*c,*k])
    ip=G/(name+'.in');op=G/(name+'.jsonl')
    assert not op.exists(), 'scientific output already exists: '+str(op)
    ip.write_text(' '.join(map(str,data))+'\n')
    began=time.monotonic()
    with ip.open() as src,op.open('w') as dst:
        subprocess.run([str(G/'engine'),str(MODEL) if mode==1 and a==27 else '-'],
                       stdin=src,stdout=dst,check=True,timeout=cap+15)
    rows=[json.loads(x) for x in op.read_text().splitlines()]
    summary=rows[-1];assert summary['type']=='summary'
    summary.update(name=name,wall_seconds=time.monotonic()-began,input=pin(ip),output=pin(op),
                   cap=cap,mode=mode,seed=seed,fault=fault)
    with (G/'CALLS1037.jsonl').open('a') as f:f.write(json.dumps(summary)+'\n')
    print(json.dumps({k:summary[k] for k in ('name','status','roots','keys','seconds','evaluations')}),flush=True)
    return rows,summary

def seal(name, summaries):
    result=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                before_answer_reveal=True,outputs=[s['output'] for s in summaries])
    write(R/(name+'.json'),result)
    return result
