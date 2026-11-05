from fn1074_deferred_model import *
def solve(model,ct,label,n=83,a=27,framed=True,cap=120):
 clock('deferred_call_before',model=model,label=label);d=domain(model,n);packet=str(len(ct))+'\n'+'\n'.join(str(len(row))+' '+' '.join(map(str,row))for row in ct)+'\n';ip=G/f'inputs/call_{label}.txt';ip.write_text(packet);op=G/f'outputs/call_{label}.json';binary=G/'deferred';good=not framed or(list(map(len,ct))==L and all(lcp(ct[i],ct[j])==k for i,j,k in TREE)and[x==y for x,y in zip(ct[0][:49],ct[1][:49])]==MASK);tick=time.monotonic()
 if good:
  p=subprocess.run([str(binary),str(MODELS.index(model)),str(n),str(a)],input=packet,text=True,capture_output=True,timeout=cap);assert p.returncode==0,p.stderr;out=json.loads(p.stdout);assert out['status']=='COMPLETE'and out['visits']==d
 else:out=dict(status='STRUCTURE_REJECTED',whole_domain_pruned=d,visits=0,events=0,keys=[],plaintext=[])
 write(op,out);call=dict(label=label,kind='deferred',model=model,n=n,a=a,domain=d,interval=[0,d],visits=out['visits'],cap=cap,status=out['status'],input=pin(ip),output=pin(op),binary=pin(binary),solutions=len(out['keys']),seconds=time.monotonic()-tick)
 with(G/'calls.jsonl').open('a')as f:f.write(canon(call)+'\n')
 return out,call
