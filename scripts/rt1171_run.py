"""Own-child native dispatcher; each native keeps the direct child PID by exec."""
from rt1171_common import *
def prepare(req,dest):
 n=req.get('n',83);a=req.get('a',27);ct=req['ciphertext'];pt=[list(c)+[-1]*(len(r)-len(c))for r,c in zip(ct,req.get('crib',[[]for _ in ct]))]
 rows=[f"{n} {a} {len(ct)} {req.get('seconds',595)} {req.get('seed',1171)} {int(req.get('disabled',False))} {int(req.get('enumerate_all',False))}",' '.join(map(str,req.get('known_q',[-1]*n)))]
 for c,t in zip(ct,pt):rows.extend([str(len(c)),' '.join(map(str,t)),' '.join(map(str,c))])
 fixed=req.get('fixed_tapes',{});rows.append(str(len(fixed)))
 for x,s in fixed.items():rows.append(' '.join(map(str,[int(x),*([0,0,0,0]if not s else sum(s,[]))])))
 Path(dest).write_text('\n'.join(rows)+'\n')
def call(method,tag,req,cap=600):
 clock('call_start',tag=tag,method=method,cap=cap)
 req=dict(req,seconds=min(req.get('seconds',cap-3),cap-3));ip=G/'inputs'/f'{tag}.json';native=G/'inputs'/f'{tag}.txt';out=G/'outputs'/f'{tag}.json';mon=G/'outputs'/f'{tag}_resource.json';log=G/'tmp'/f'{tag}.log'
 write(ip,req);prepare(req,native)
 cmd=[sys.executable,str(ROOT/'scripts/rt1171_limit.py'),str(cap),str(mon),str(ROOT/'scripts/rt1171_exec.py'),method,str(native),str(out)]
 env=dict(os.environ,TC2_1165_MEMORY=str(5632*1024**2))
 start=time.monotonic()
 with log.open('w')as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 r=read(mon);res=read(out)if out.exists()else dict(status='CAPPED'if r['reason']in('TIME','MEMORY')else'ERROR',keys=[])
 if r['reason']in('TIME','MEMORY'):res['status']='CAPPED'
 from rt1171_model import certify
 for k in res.get('keys',[]):
  pt=certify(req,k);assert pt is not None and pt==k['plaintext'],('INVALID_CERTIFICATE',tag)
 receipt=dict(tag=tag,method=method,status=res['status'],input=pin(ip),native_input=pin(native),output=pin(out)if out.exists()else None,resource=pin(mon),log=pin(log),seconds=time.monotonic()-start,exact_certificates=len(res.get('keys',[])),**r)
 write(R/f'CALL_{tag}1171.json',receipt)
 with(R/'CHILDREN1171.jsonl').open('a')as f:f.write(json.dumps(receipt,sort_keys=True)+'\n')
 return res,receipt
if __name__=='__main__':
 req=read(sys.argv[3]);call(sys.argv[1],sys.argv[2],req,float(sys.argv[4])if len(sys.argv)>4 else 600)
