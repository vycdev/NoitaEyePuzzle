"""Frozen P1 portfolio with sparse space cribs; same60/240second split."""
from ss1062_pactions import *
from ss1062_pphysical import encrypt as physical_encrypt

def default(ct,cr,cap=60,N=83,A=27,q=None,word=None):
    return dict(ct=ct,cr=cr,a=A,n=N,cap=cap,limit=1,en=0,variant=0,seed=1062500000,domains=[[x] for x in word] if word is not None else [list(range(A)),list(range(A)),[0],[0]],q=q or [-1]*N)
def call(p,label,arm):
    p=dict(p,variant=arm);ip=G/f'inputs/{label}.in';op=G/f'outputs/{label}.jsonl'
    assert not ip.exists();ip.write_text(encode995(p));tick=time.monotonic()
    cmd=[str(G/'pengine'),str(G/f'A{p["a"]}_N{p["n"]}.actions'),str(G/'models/A27_order5.bin') if p['a']==27 else '-']
    r=subprocess.run(cmd,input=ip.read_text(),text=True,capture_output=True,timeout=p['cap']+30,check=True);op.write_text(r.stdout)
    rows=[json.loads(s) for s in r.stdout.splitlines()];summary=rows[-1];assert summary['type']=='summary'
    rec=dict(label=label,arm=arm,input=pin(ip),output=pin(op),wall_seconds=time.monotonic()-tick,summary=summary)
    with (G/'pcalls.jsonl').open('a') as f:f.write(json.dumps(rec,sort_keys=True)+'\n')
    return [x for x in rows if x['type']=='witness'],rec

def portfolio(p,label):
    p=dict(p,cap=60);hs,a=call(p,label+'_anneal',2);calls=[a]
    if not hs and a['summary']['status']!='EMPTY':
        hs,b=call(dict(p,cap=240),label+'_lds',1);calls.append(b)
    result=dict(label=label,witnesses=hs,calls=calls,total_seconds=sum(c['wall_seconds'] for c in calls))
    path=G/f'outputs/{label}_selected.json';write(path,result)
    return result,pin(path)
def verify(w,p):
    plain=decode(tuple(w['keyword']),w['q'],p['ct'],p['a'],p['n'])
    assert plain is not None
    assert all(v<0 or plain[b][t]==v for b,row in enumerate(p['cr']) for t,v in enumerate(row))
    if p['n']==83:assert physical_encrypt('M61_A4',w['keyword'],w['q'],plain,p['a'])==p['ct']
    return plain

def generic_encrypt(word,q,text,N,A):
    out=[];inverse=[q.index(p) for p in range(N)]
    for row in text:
        deck=list(range(N));c=[]
        for ch in row:
            c.append(inverse[deck[3*ch]]);deck=[deck[p] for p in pull('M61_A4',tuple(word),ch,A,N)]
        out.append(c)
    return out
