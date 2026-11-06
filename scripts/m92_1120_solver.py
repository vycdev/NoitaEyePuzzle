"""WHOLE1117: exact physical census; passage equations permanently disabled."""
from m92_1120_measure import *
def packet(model,ct,hits=None,n=83,A=27,switch=49,eqmode=0):
 assert not hits and eqmode==0,'WHOLE1117 forbids passage equations'
 T=[[(s+d)%n for d in steps(model,n,A)] for s in range(n)]
 rows=[' '.join(map(str,row)) for row in T]
 rows += [str(len(ct))]+[str(len(row))+' '+' '.join(map(str,row)) for row in ct]
 rows += [str(switch)]+[' '.join(map(str,chart(model,b,n))) for b in range(len(ct))]
 rows += ['0 0'];return '\n'.join(rows)+'\n'
def solve(model,ct,label,hits=None,n=83,A=27,switch=49,eqmode=0,cap=30,limit=2**20,score=False,count_only=False):
 assert not hits and eqmode==0
 ip=G/f'inputs/{label}.txt';op=G/f'outputs/{label}.json';kp=G/f'outputs/{label}.keys.jsonl'
 ip.write_text(packet(model,ct,n=n,A=A,switch=switch));args=[str(G/('count' if count_only else 'census')),model,('countonly' if count_only else 'free'),str(cap),str(limit),str(n),str(A),str(G/'selector27.bin') if score else '',str(kp)]
 start=time.monotonic()
 try:
  with op.open('w') as f:p=subprocess.run(args,input=ip.read_text(),text=True,stdout=f,stderr=subprocess.PIPE,timeout=cap+5)
  assert p.returncode==0,p.stderr;obj=read(op)
 except subprocess.TimeoutExpired:
  obj=dict(status='UNRESOLVED_EXTERNAL_CAP',accepted_keys=0,witnesses=[],selected=None);write(op,obj)
 if obj['status']!='COMPLETE':obj['selected']=None;write(op,obj)
 row=dict(count_only=count_only,model=model,label=label,eqmode=0,n=n,A=A,switch=switch,cap=cap,key_cap=limit,status=obj['status'],accepted_keys=obj['accepted_keys'],seconds=time.monotonic()-start,input=pin(ip),output=pin(op),all_keys=pin(kp))
 with (G/'calls.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print('WHOLE',label,obj['status'],obj['accepted_keys'],round(row['seconds'],3),flush=True)
 return obj,row
def pushed(path):
 data=subprocess.check_output(['git','show','origin/main:'+str(path.relative_to(ROOT))],cwd=ROOT)
 assert hashlib.sha256(data).hexdigest()==sha(path),('NOT_PUSHED',str(path))
