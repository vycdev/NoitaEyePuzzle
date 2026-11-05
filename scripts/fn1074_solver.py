from fn1074_model import *
def named_encode(model,key,plain,naming,n=83):
 ct,_=encode(model,key,plain,n=n);return [[naming[x]for x in row]for row in ct]
def decode_solution(model,ct,s,n=83,a=27,kind='free'):
 if kind=='free':inv=s['inverse'];key=s['key']
 else:
  aa,bb,*key=s;ai=pow(aa,-1,n);inv=[ai*(y-bb)%n for y in range(n)]
 rank=[[inv[y]for y in row]for row in ct];pt=literal_decode(model,key,rank,n=n,a=a)
 if pt is None:return None
 naming=[inv.index(j)for j in range(n)];assert [[naming[x]for x in row]for row in physical(model,key,pt,n=n)]==ct
 return pt
def solve(model,ct,label,kind='free',n=83,a=27,cap=120,limit=4096,framed=True,interval=None):
 clock('call_before',label=label,kind=kind)
 K=sizes(model,n)[0];end=K*K if kind=='free'else(n-1)*n*K*K
 lo,hi=interval or(0,end);packet=str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'
 ip=G/f'inputs/call_{label}.txt';ip.write_text(packet);op=G/f'outputs/call_{label}.json';binary=G/kind
 good=not framed or(list(map(len,ct))==L and all(lcp(ct[i],ct[j])==k for i,j,k in TREE)and[x==y for x,y in zip(ct[0][:49],ct[1][:49])]==MASK)
 tick=time.monotonic()
 if not good:out=dict(status='STRUCTURE_REJECTED',clock_interval=[lo,hi],clock_visits=0,whole_domain_pruned=(hi-lo)*n,solutions=[],keys=[])
 else:
  args=[str(binary),str(MODELS.index(model)),str(n),str(a),str(cap)]+([str(limit)]if kind=='free'else[])+[str(lo),str(hi)]
  p=subprocess.run(args,input=packet,text=True,capture_output=True,timeout=cap+15);assert p.returncode==0,(p.returncode,p.stderr);out=json.loads(p.stdout)
 write(op,out);sol=out.get('solutions',out.get('keys',[]))
 call=dict(label=label,kind=kind,model=model,n=n,a=a,cap=cap,limit=limit,interval=[lo,hi],nominal_domain=(hi-lo)*n,status=out['status'],input=pin(ip),output=pin(op),binary=pin(binary),solutions=len(sol),clock_visits=out['clock_visits'],seconds=time.monotonic()-tick)
 with(G/'calls.jsonl').open('a')as f:f.write(canon(call)+'\n')
 return out,call
