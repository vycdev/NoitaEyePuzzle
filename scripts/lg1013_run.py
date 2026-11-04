import sys;sys.dont_write_bytecode=True
"""Serialized call boundary; search never receives evaluator plaintext/naming."""
from lg1013_common import *
from lg1013_actions import decode
PHYSICAL=load_module(ROOT/'scripts/fn1004_physical.py','physical')
def solve(name,p,arm=1,trace=None):
 p=dict(p);p.update(variant=arm,seed=p.get('seed',1013010000),profile=0)
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert not ip.exists()and not op.exists(),name
 ip.write_text(encode995(p));clock('before_call',name=name,cap=p['cap'])
 args=([sys.executable,str(ROOT/'scripts/lg1013_cp.py'),'A4']if arm==4 else[str(G/'engine'),str(G/f'A{p["a"]}_N{p["n"]}.actions'),str(G/f'models/A{p["a"]}_order5.bin')if p['a']in[27,30]else'-'])
 if trace:args.append(str(trace))
 start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 with ip.open()as fi,op.open('w')as fo:run=subprocess.run(args,stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True,timeout=p['cap']+40)
 if run.returncode:raise RuntimeError((name,run.returncode,run.stderr))
 rows=[json.loads(s)for s in op.read_text().splitlines()];summary=rows[-1];assert summary['type']=='summary'
 after=resource.getrusage(resource.RUSAGE_CHILDREN);summary.update(name=name,arm=arm,wall_seconds=time.monotonic()-start,cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,input_sha256=sha(ip),output_sha256=sha(op),cap=p['cap'])
 with(G/'CALLS1013.jsonl').open('a')as f:f.write(canon(summary)+'\n')
 print(name,summary['status'],summary['keys'],summary['nodes'],round(summary['wall_seconds'],3),flush=True)
 return rows[:-1],summary

def verify(w,p):
 text=decode(tuple(w['keyword']),w['q'],p['ct'],p['a'],p['n'])
 if text is None or any(t[:len(c)]!=c for t,c in zip(text,p['cr'])):return None
 if p['n']==83:assert PHYSICAL.encrypt('M61_A4',w['keyword'],w['q'],text,p['a'])==p['ct']
 return text

def seal(name,summaries):
 write(R/name,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in summaries],before_evaluator_comparison=True))

def default(ct,cr,A,N=83,word=None,cap=30,limit=1000000,en=0):
 return dict(ct=ct,cr=cr,a=A,n=N,domains=[[v]for v in word]if word is not None else[list(range(A)),list(range(A)),[0],[0]],q=[-1]*N,cap=cap,limit=limit,en=en,variant=0,seed=1013010000,profile=0)
