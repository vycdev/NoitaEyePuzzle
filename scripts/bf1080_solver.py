from bf1080_common import *
CAP=120;TOP=5
def framed(ct):return list(map(len,ct))==L and all(lcp(ct[i],ct[j])==k for i,j,k in TREE)and[x==y for x,y in zip(ct[0][:49],ct[1][:49])]==MASK
def solve(model,ct,label,n=83,a=27,framing=True,tight=None,table=None,order=None,source_order=None,given=None,cap=CAP):
 awake=clock('call_before',label=label)
 if awake+cap+1200>12600:raise RuntimeError('TASK_TIME_LIMIT: full frozen call plus20minute closeout reserve')
 if tight is None:tight=read(R/'IMPLEMENTATION1080.json')['production_tight_bound']
 table=table or OG/f'selector{a}.bin';order=order or(5 if a==27 else 4);source_order=source_order or list(range(a))
 packet=str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'+' '.join(map(str,source_order))+'\n'+('1\n'+' '.join(map(str,sum(given,[])))if given is not None else'0')+'\n'
 ip=G/f'inputs/call_{label}.txt';ip.write_text(packet);op=G/f'outputs/call_{label}.json';tick=time.monotonic()
 if framing and not framed(ct):out=dict(status='EMPTY',K=TOP,classes=[],certificate='EXACT_PUBLIC_FRAMING_REJECT',roots_complete=True,clock_visits=0,seconds=0,frontier_nodes=0)
 else:
  with op.open('w')as f:
   p=subprocess.run([str(G/'search'),str(MODELS.index(model)),str(n),str(a),str(cap),str(TOP),str(table),str(order),str(int(tight))],input=packet,text=True,stdout=f,stderr=subprocess.PIPE,timeout=cap+20)
  assert p.returncode==0,(label,p.returncode,p.stderr);out=read(op)
 if framing and not framed(ct):write(op,out)
 if out['status']=='CERTIFIED_TOPK':
  assert out['roots_complete']and out['classes']and(out['frontier_nodes']==0 or(out['cutoff']is not None and out['frontier_upper']<out['cutoff']))
 if out['status']=='EMPTY':assert out['roots_complete']and not out['classes']and not out['frontier_nodes']
 call=dict(label=label,model=model,n=n,a=a,cap_seconds=cap,K=TOP,status=out['status'],classes=len(out['classes']),input=pin(ip),output=pin(op),binary=pin(G/'search'),table=pin(table),order=order,tight_bound=tight,given_plaintext=given is not None,source_order=source_order,seconds=time.monotonic()-tick)
 with(G/'calls.jsonl').open('a')as f:f.write(canon(call)+'\n')
 return out,call
def decode(model,ct,solution,a=27,n=83,source_order=None):
 iv=solution['inverse'];rank=[[iv[y]for y in row]for row in ct];raw=literal_decode(model,solution['key'],rank,n=n,a=a);assert raw is not None
 naming=[iv.index(j)for j in range(n)];assert [[naming[x]for x in row]for row in physical(model,solution['key'],raw,n=n)]==ct
 so=source_order or list(range(a));return [[so[v]for v in row]for row in raw]
def plaintext(c,lengths=L):
 flat=[ord(x)-97 for x in c['text']];assert len(flat)==sum(lengths);return [flat[sum(lengths[:i]):sum(lengths[:i+1])]for i in range(len(lengths))]
def verify(model,ct,out,a=27,n=83,source_order=None):
 for c in out['classes']:assert decode(model,ct,c['solution'],a,n,source_order)==plaintext(c,list(map(len,ct)))and coreof(plaintext(c,list(map(len,ct))))==c['core']
 return len(out['classes'])
def compile_search():
 clock('compile_before');subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/bf1080_search.cpp'),'-o',str(G/'search')],check=True)
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fn1074_tiny.cpp'),'-o',str(G/'tiny')],check=True)
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fs1076_score.cpp'),'-o',str(G/'score')],check=True)
 write(R/'BUILD1080.json',dict(source=pin(ROOT/'scripts/bf1080_search.cpp'),binary=pin(G/'search'),wrapper=pin(Path(__file__)),compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],flags=['-O3','-std=c++17'],workers=1,threads=1))
if __name__=='__main__':compile_search()
