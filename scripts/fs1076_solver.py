from fs1076_model import *
CAP=300
LIMIT=200000
class ClassStream:
 def __init__(self,path):self.path=Path(path)
 def __iter__(self):
  import ijson
  with self.path.open('rb')as f:yield from ijson.items(f,'classes.item',use_float=True)
 def __len__(self):return sum(1 for _ in self)
 def __bool__(self):
  return next(iter(self),None)is not None
def loadout(path):
 with Path(path).open('rb')as f:prefix=f.read(4096).split(b'"classes":',1)[0]
 out=json.loads(prefix+b'"classes":[]}');out['classes']=ClassStream(path);return out
def decode_solution(model,ct,s,n=83,a=27):
 inv=s['inverse'];rank=[[inv[y]for y in row]for row in ct];pt=literal_decode(model,s['key'],rank,n=n,a=a)
 if pt is None:return None
 naming=[inv.index(j)for j in range(n)]
 assert [[naming[x]for x in row]for row in physical(model,s['key'],pt,n=n)]==ct
 return pt
def coreof(pt):return ''.join('@'+''.join(chr(97+x)for x in row[1:])for row in pt)
def firstof(pt):return ''.join(chr(97+row[0])for row in pt if row)
def fast_decode(model,ct,s,n=83):
 u,v,q=s['key'];iv=s['inverse'];b=n-1;weave=sorted(range(b),key=lambda x:(x%3,x//3));inverse=[weave.index(x)for x in range(b)];ans=[]
 for row in ct:
  p=q;body=[]
  for t,y in enumerate(row):
   z=iv[y]
   if model=='ROTATE7':
    o=(u*t+v*(t//7))%n;zz=(z-o)%n;h=(p-o)%n;a=zz-(zz>h)
   else:
    r=z-(z>p)
    if model=='FOLD11'and r>=n//2:r=b-1-(r-n//2)
    if model=='WEAVE3':r=inverse[r]
    a=(r-u*t-v*(t//(11 if model=='FOLD11'else 3 if model=='WEAVE3'else 7)))%b
   body.append(a);p=z
  ans.append(body)
 return ans
def class_plain(c,v,lengths=L):
 flat=[ord(x)-97 for x in c['core']];off=0;pt=[]
 for i,n in enumerate(lengths):
  row=flat[off:off+n];row[0]=ord(v['first'][i])-97;pt.append(row);off+=n
 return pt
def solve(model,ct,label,n=83,a=27,framed=True,cap=CAP,limit=LIMIT,binary=None,modelid=None,clocksize=None,output_grace=30):
 awake=clock('call_before',label=label)
 if awake+cap+1200>12600:raise RuntimeError('TASK_TIME_LIMIT_NEW_CALL_FORBIDDEN: reserve full frozen call plus20minutes for recount/delivery')
 K=clocksize or sizes(model,n)[0];binary=binary or G/'enum';modelid=MODELS.index(model)if modelid is None else modelid;packet=str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'
 ip=G/f'inputs/call_{label}.txt';ip.write_text(packet);op=G/f'outputs/call_{label}.json'
 good=not framed or(list(map(len,ct))==L and all(lcp(ct[i],ct[j])==k for i,j,k in TREE)and[x==y for x,y in zip(ct[0][:49],ct[1][:49])]==MASK)
 tick=time.monotonic()
 if not good:out=dict(status='STRUCTURE_REJECTED',clock_interval=[0,K*K],clock_visits=0,whole_domain_pruned=K*K*n,classes=[])
 else:
  with op.open('w')as f:
   p=subprocess.run([str(binary),str(modelid),str(n),str(a),str(cap),str(limit)],input=packet,text=True,stdout=f,stderr=subprocess.PIPE,timeout=cap+output_grace)
  assert p.returncode==0,(p.returncode,p.stderr);out=loadout(op)
 if not good:write(op,out)
 stats=dict(classes=0,exact_texts=0,keys=0)
 for c in out['classes']:
  stats['classes']+=1;stats['exact_texts']+=len(c['variants']);stats['keys']+=c['class_size'];assert c['class_size']==sum(v['key_count']for v in c['variants'])
 call=dict(label=label,model=model,n=n,a=a,cap=cap,limit=limit,status=out['status'],input=pin(ip),output=pin(op),binary=pin(binary),unemitted_labels=n-len(set(sum(ct,[]))),raw_key_class_size_multiplier=math.factorial(n-len(set(sum(ct,[])))),**stats,seconds=time.monotonic()-tick)
 with(G/'calls.jsonl').open('a')as f:f.write(canon(call)+'\n')
 return out,call
def freeze():
 clock('enumeration_freeze_before')
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fs1076_enum.cpp'),'-o',str(G/'enum')],check=True)
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fn1074_tiny.cpp'),'-o',str(G/'tiny')],check=True)
 write(R/'ENUM_FREEZE1076.json',dict(status='FROZEN_BEFORE_ENGINEERING_PILOTS',solver=pin(ROOT/'scripts/fs1076_enum.cpp'),wrapper=pin(Path(__file__)),binary=pin(G/'enum'),cap_seconds=CAP,class_cap=LIMIT,quotient='Core plaintext excludes the first character of every body. Merge every identical core across namings/clocks. Preserve every distinct first-character vector as a variant with a legal representative; language ranks each class by its best exact variant. q values producing identical full texts are counted, not stored separately. Unemitted-label permutations use ascending unused ranks and contribute factorial(unemitted) to raw-key class size. No differing suffix texts are merged.',class_size='Exact enumerated key count under unemitted-label gauge, plus separately specified factorial multiplier. Canonical key is first encountered under deterministic clock/MRV/value/q order. Distinct first-vector variants each have a canonical key and exact key count.',capped='UNRESOLVED; no selector, owner pass, empty-domain or exclusion credit',selector='Never prunes legality. Complete sets only; deterministic frozen language score on all nine bodies.',models=MODELS))
 checkpoint('freeze plaintext-class enumeration before engineering controls')
if __name__=='__main__':freeze()
