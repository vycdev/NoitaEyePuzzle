from gr1029_helpers import *
OLD=ROOT/'results/marathon76_1025_20261104';OG=OLD/'generated'
def parse_input(path):
 z=iter(Path(path).read_text().split());n,a,m=int(next(z)),int(next(z)),int(next(z));cap=float(next(z));width,depth,kind=[int(next(z))for _ in range(3)];ct=[];cr=[]
 for _ in range(m):
  ll,cl=int(next(z)),int(next(z));ct.append([int(next(z))for _ in range(ll)]);cr.append([int(next(z))for _ in range(cl)])
 return dict(n=n,a=a,ct=ct,cr=cr),dict(kind=kind,width=width,depth=depth,cap=cap)
def run(name,d,kind=0,width=8192,depth=32,cap=240,flags=(),queries=None,binary=None,batch=None):
 clock('before_call',name=name,kind=kind)
 inp=G/f'inputs/{name}.in';out=G/f'outputs/{name}.jsonl';assert not out.exists(),name
 data=encode(d,kind,width,depth,cap)
 if queries is not None:data+=str(len(queries))+'\n'+'\n'.join(q or '-'for q in queries)+'\n'
 if batch:data+=batch
 inp.write_text(data)
 model=str(H13/f"generated/models/A{d['a']}_order5.bin")if kind in[0,4]and d['a']in[27,30]else'-'
 command=[str(binary or G/'grow2'),model,*flags];start=time.monotonic()
 with inp.open()as f,out.open('w')as o:p=subprocess.run(command,stdin=f,stdout=o,stderr=subprocess.PIPE,timeout=cap+60,env=os.environ)
 if p.returncode:raise RuntimeError((name,p.returncode,p.stderr.decode()))
 rows=[json.loads(s)for s in out.read_text().splitlines()];rec=dict(name=name,kind=kind,input=pin(inp),output=pin(out),binary=pin(binary or G/'grow2'),model=None if model=='-'else pin(model),flags=list(flags),wall_seconds=time.monotonic()-start,summary=rows[-1])
 with(G/'CALLS1029.jsonl').open('a')as f:f.write(json.dumps(rec)+'\n')
 write(G/f'SEAL_{name}.json',rec)
 return rows,rec
