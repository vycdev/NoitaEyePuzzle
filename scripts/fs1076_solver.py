from fs1076_model import *
CAP=300
LIMIT=200000
def decode_solution(model,ct,s,n=83,a=27):
 inv=s['inverse'];rank=[[inv[y]for y in row]for row in ct];pt=literal_decode(model,s['key'],rank,n=n,a=a)
 if pt is None:return None
 naming=[inv.index(j)for j in range(n)]
 assert [[naming[x]for x in row]for row in physical(model,s['key'],pt,n=n)]==ct
 return pt
def coreof(pt):return ''.join('@'+''.join(chr(97+x)for x in row[1:])for row in pt)
def firstof(pt):return ''.join(chr(97+row[0])for row in pt if row)
def class_plain(c,v,lengths=L):
 flat=[ord(x)-97 for x in c['core']];off=0;pt=[]
 for i,n in enumerate(lengths):
  row=flat[off:off+n];row[0]=ord(v['first'][i])-97;pt.append(row);off+=n
 return pt
def solve(model,ct,label,n=83,a=27,framed=True,cap=CAP,limit=LIMIT):
 clock('call_before',label=label)
 K=sizes(model,n)[0];packet=str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'
 ip=G/f'inputs/call_{label}.txt';ip.write_text(packet);op=G/f'outputs/call_{label}.json'
 good=not framed or(list(map(len,ct))==L and all(lcp(ct[i],ct[j])==k for i,j,k in TREE)and[x==y for x,y in zip(ct[0][:49],ct[1][:49])]==MASK)
 tick=time.monotonic()
 if not good:out=dict(status='STRUCTURE_REJECTED',clock_interval=[0,K*K],clock_visits=0,whole_domain_pruned=K*K*n,classes=[])
 else:
  with op.open('w')as f:
   p=subprocess.run([str(G/'enum'),str(MODELS.index(model)),str(n),str(a),str(cap),str(limit)],input=packet,text=True,stdout=f,stderr=subprocess.PIPE,timeout=cap+30)
  assert p.returncode==0,(p.returncode,p.stderr);out=read(op)
 if not good:write(op,out)
 call=dict(label=label,model=model,n=n,a=a,cap=cap,limit=limit,status=out['status'],input=pin(ip),output=pin(op),binary=pin(G/'enum'),classes=len(out['classes']),exact_texts=sum(len(c['variants'])for c in out['classes']),keys=sum(c['class_size']for c in out['classes']),seconds=time.monotonic()-tick)
 with(G/'calls.jsonl').open('a')as f:f.write(canon(call)+'\n')
 return out,call
def freeze():
 clock('enumeration_freeze_before')
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fs1076_enum.cpp'),'-o',str(G/'enum')],check=True)
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fn1074_tiny.cpp'),'-o',str(G/'tiny')],check=True)
 write(R/'ENUM_FREEZE1076.json',dict(status='FROZEN_BEFORE_ENGINEERING_PILOTS',solver=pin(ROOT/'scripts/fs1076_enum.cpp'),wrapper=pin(Path(__file__)),binary=pin(G/'enum'),cap_seconds=CAP,class_cap=LIMIT,quotient='Core plaintext excludes the first character of every body. Merge every identical core across namings/clocks. Preserve every distinct first-character vector as a variant with a legal representative; language ranks each class by its best exact variant. q values producing identical full texts are counted, not stored separately. Unemitted-label permutations use ascending unused ranks and contribute factorial(unemitted) to raw-key class size. No differing suffix texts are merged.',class_size='Exact enumerated key count under unemitted-label gauge, plus separately specified factorial multiplier. Canonical key is first encountered under deterministic clock/MRV/value/q order. Distinct first-vector variants each have a canonical key and exact key count.',capped='UNRESOLVED; no selector, owner pass, empty-domain or exclusion credit',selector='Never prunes legality. Complete sets only; deterministic frozen language score on all nine bodies.',models=MODELS))
 checkpoint('freeze plaintext-class enumeration before engineering controls')
if __name__=='__main__':freeze()
