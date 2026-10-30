"""Fresh N4/N5 exact conditional comparisons and mutated endpoint regression."""
import collections, hashlib, itertools, json, random, subprocess
from fractions import Fraction as Q
from pathlib import Path
R=Path(__file__).resolve().parent
G=R/'generated/finite'; G.mkdir(parents=True,exist_ok=True)
HARNESS=r'''
int main(int argc,char**argv){
 ifstream in(argv[1]);ofstream out(argv[2]);int mode=stoi(argv[3]);
 in>>n>>a>>f>>m;for(auto& row:ct){int z;in>>z;row.resize(z);for(int& x:row)in>>x;}
 S.resize(n);read.resize(a);F.resize(f);for(int& x:S)in>>x;for(int& x:read)in>>x;for(int& x:F)in>>x;
 inside.assign(n,false);for(int x:F)inside[x]=true;
 auto dom=make_domain();domain=&dom;allowed.assign(a,{});normal.assign(a,0);chosen.assign(a,-1);
 for(int j=0;j<a;j++)for(int k=0;k<int(domain->size());k++){
  const auto& op=(*domain)[k];bool ok=true;for(int r:read)if(S[op.t[r]]==read[j]){ok=false;break;}
  if(ok){allowed[j].push_back(k);normal[j]+=op.mass;}}
 prepare_order(mode);State st;for(auto& d:st.d)for(int x=0;x<n;x++)d[x]=x;extend(st,1);
 for(auto& [text,terms]:exact_terms)for(auto& [v,count]:terms)out<<text<<'\t'<<join(v)<<'\t'<<count<<'\n';
}
'''
def build():
 pins=json.loads((R/'SOURCE_MANIFEST.json').read_text())['source_sha256']
 assert hashlib.sha256((R/'source/search349.cpp').read_bytes()).hexdigest()==pins['source/search349.cpp']
 src=(R/'source/search349.cpp').read_text().split('int main(')[0]
 for name,code in [('v4',src),('v3bug',src.replace('unsigned conflicts=selected_rejected','unsigned conflicts=base').replace('((conflicts|fail)&~(1u<<letter))|base','(fail&~(1u<<letter))|base'))]:
  p=G/(name+'.cpp');p.write_text(code+HARNESS)
  subprocess.run(['clang++','-O2','-std=c++17','-DCONTROL_EXACT','-DASSERT_NOGOOD',str(p),'-o',str(G/name)],check=True,capture_output=True)
def domain(n,f,m):
 c=Q(7836693,500000000);P=list(itertools.combinations(range(n),2));out=collections.defaultdict(Q)
 for recipe in itertools.product(P,repeat=m):
  t=list(range(n));w=Q(1)
  for x,y in recipe:
   w*=c/n*(Q(1,f)+Q(1,n-f)) if (x<f)!=(y<f) else (1-c)*Q(2,n)/((f if x<f else n-f)-1)
   t[x],t[y]=t[y],t[x]
  out[tuple(t)]+=w
 return sorted(out.items())
def brute(n,a,f,m,S,read,ct):
 dom=domain(n,f,m);allow=[[i for i,(t,w) in enumerate(dom) if all(S[t[r]]!=read[j] for r in read)] for j in range(a)]
 normal=[sum(dom[k][1] for k in v) for v in allow];terms={}
 for ks in itertools.product(*allow):
  bodies=[]; used=set();ok=True
  for row in ct:
   d=list(range(n));text=[]
   for c in row:
    hit=[j for j,r in enumerate(read) if d[r]==c]
    if not hit:ok=False;break
    j=hit[0];used.add(j);text.append(j);d=[d[S[dom[ks[j]][0][x]]] for x in range(n)]
   if not ok:break
   bodies.append(text)
  if ok:
   names={}; flat=''.join(str(names.setdefault(j,len(names))) for row in bodies for j in row)
   partial=tuple(ks[j] if j in used else -1 for j in range(a));terms[(flat,partial)]=1
 masses=collections.defaultdict(Q)
 for (text,ks),count in terms.items():
  v=Q(count)
  for j,k in enumerate(ks):
   if k>=0:v*=dom[k][1]/normal[j]
  masses[text]+=v
 return terms,dict(masses)
def main():
 build(); rng=random.Random(418000941); checks=0; catches=[]; cases=0
 for i in range(256):
  n=4+i%2;a=2;f=2;m=1+(i//2)%2;read=[0,1];dom=domain(n,f,m)
  while True:
   S=list(range(n));rng.shuffle(S)
   allowed=[[k for k,(t,w) in enumerate(dom) if all(S[t[r]]!=read[j] for r in read)] for j in range(a)]
   if all(allowed):break
  ops=[dom[rng.choice(v)][0] for v in allowed];ct=[]
  for b in range(9):
   d=list(range(n));row=[]
   for z in range(4+i%5):
    j=rng.randrange(a);row.append(d[read[j]]);d=[d[S[ops[j][x]]] for x in range(n)]
   ct.append(row)
  if i%3==0:ct[-1][-1]=(ct[-1][-1]+1)%n
  ip=G/'case.txt';ip.write_text(' '.join(map(str,[n,a,f,m]))+'\n'+'\n'.join(' '.join(map(str,[len(row),*row])) for row in ct)+'\n'+' '.join(map(str,S+read+list(range(f))))+'\n')
  expected,masses=brute(n,a,f,m,S,read,ct);normal=[sum(w for t,w in dom if all(S[t[r]]!=read[j] for r in read)) for j in range(a)]
  for mode in range(3):
   out=G/'output.tsv';p=subprocess.run([str(G/'v4'),str(ip),str(out),str(mode)],capture_output=True,text=True,timeout=30)
   if p.returncode:raise RuntimeError(p.stderr)
   found={}; computed=collections.defaultdict(Q)
   for line in out.read_text().splitlines():
    text,vec,num=line.split('\t');ks=tuple(map(int,vec.split(',')));count=int(num);found[text,ks]=count;w=Q(count)
    for j,k in enumerate(ks):
     if k>=0:w*=dom[k][1]/normal[j]
    computed[text]+=w
   assert found==expected and dict(computed)==masses,(i,mode)
   checks+=1
   if not catches:
    b=subprocess.run([str(G/'v3bug'),str(ip),str(out),str(mode)],capture_output=True,text=True,timeout=30)
    if b.returncode and 'UNSOUND NOGOOD' in b.stderr:catches.append({'case':i,'mode':mode,'stderr':b.stderr[:500],'input':ip.read_text()})
  cases+=1
 result={'status':'PASS','cases':cases,'checks':checks,'exact_fraction_class_and_leaf_matches':checks,'mutant_catches':catches,'endpoint_control':'separately tested by endpoint418.py'}
 (R/'FINITE_CONTROLS.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='mutant_catches'}),flush=True)
if __name__=='__main__':main()
