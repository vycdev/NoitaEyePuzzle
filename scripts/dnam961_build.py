"""Owned copies; only initial deck tables/expansion and report-only depths differ."""
from dnam961_common import *
PATCH=r'''
// A layout is fully known at a stable-order label, even before word values
// are bound: COL5/REVERSE/BOUST only inspect col[r], all others only q.
// Therefore no unbound word value enters initial936, warmup or failed caches.
static int selected961=-1, parameter961[3]={};
extern "C" void layout961(int id,const int*q){
 selected961=id;copy(q,q+3,parameter961);
 for(int r=0;r<720;r++){
  vector<int> v;
  auto columns=[&](int n,vector<int>cs){for(int c:cs)for(int x=c;x<83;x+=n)v.push_back(x);};
  vector<int> cs(col[r],col[r]+6);
  if(id<0)columns(6,cs);
  if(id==0){v.resize(83);iota(v.begin(),v.end(),0);}
  if(id==1){cs.erase(find(cs.begin(),cs.end(),5));columns(5,cs);}
  if(id==2){columns(6,cs);reverse(v.begin(),v.end());}
  if(id==3){int fill[83];for(int row=0;row<14;row++){int end=min(83,(row+1)*6);for(int x=row*6;x<end;x++)fill[x]=row%2?end-1-(x-row*6):x;}for(int c:cs)for(int x=c;x<83;x+=6)v.push_back(fill[x]);}
  if(id==4){cs={0,1,2,3,4,5};stable_sort(cs.begin(),cs.end(),[&](int a,int b){return q[a%2]<q[b%2];});columns(6,cs);}
  if(id==5){bool seen[83]={};for(int c:{q[0],q[1]})for(int x=c;x<83;x+=6)if(!seen[x]){v.push_back(x);seen[x]=true;}for(int i=0;i<83;i++){int x=q[2]?82-i:i;if(!seen[x])v.push_back(x);}}
  if(id==6){for(int c=0;c<q[0];c++){vector<int>s;for(int x=c;x<83;x+=q[0])s.push_back(x);reverse(s.begin(),s.end());v.insert(v.end(),s.begin(),s.end());}}
  for(int p=0;p<83;p++){route[r][p]=v[p];iroute[r][v[p]]=p;}
 }
}
extern "C" void route961(int r,int*out){copy(route[r],route[r]+83,out);}
'''

def main():
 clock('stage2_build_before');t=time.monotonic();build={}
 for A,stem in [(30,'a30_speed942'),(27,'a27_speed946')]:
  original=(ROOT/f'scripts/{stem}_engine.cpp').read_text();s=original
  pos=s.index('static int rule923=')
  s=s[:pos]+PATCH+'\n'+s[pos:]
  old='int n=0;for(int j:columns)for(int x=j;x<83;x+=6)deck[n++]=(mul*x+offset)%83;'
  new='int r=0;while(!equal(columns,columns+6,col[r]))r++;for(int p=0;p<83;p++)deck[p]=(mul*route[r][p]+offset)%83;'
  assert old in s;s=s.replace(old,new)
  s=s.replace('static int initial936[83],previous942[1027];','static int initial936[83],previous942[1027];\nstatic int bodydepth961[9]={};\nextern "C" void depth961_get(int*out){copy(bodydepth961,bodydepth961+9,out);}')
  s=s.replace('if(idx<0)return 0;','if(idx<0)return 0;\n   bodydepth961[b]=max(bodydepth961[b],t+1);')
  s=s.replace('fill(stats932,stats932+10,0);fill(depths936,depths936+1028,0);','fill(bodydepth961,bodydepth961+9,0);fill(stats932,stats932+10,0);fill(depths936,depths936+1028,0);')
  p=ROOT/f'scripts/dnam961_engine{A}.cpp';p.write_text('// Step961 exact correlated initial deck copy.\n'+s)
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(p),'-o',str(G/f'engine{A}.dylib')],check=True)
  build[str(A)]=dict(parent=f'scripts/{stem}_engine.cpp',parent_sha256=sha(ROOT/f'scripts/{stem}_engine.cpp'),source_sha256=sha(p),binary_sha256=sha(G/f'engine{A}.dylib'))
 for name,src in [('independent','scripts/engrt949_enum.cpp'),('null759','scripts/a30_speed942_null759.cpp'),('detect759','scripts/a30_speed942_detect759.cpp')]:
  p=ROOT/f'scripts/dnam961_{name}.cpp';p.write_bytes((ROOT/src).read_bytes())
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/dnam961_independent.cpp'),'-o',str(G/'independent.dylib')],check=True)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/dnam961_null759.cpp'),str(ROOT/'scripts/dnam961_detect759.cpp'),'-o',str(G/'null.dylib')],check=True)
 write(R/'BUILD.json',dict(engines=build,independent=sha(G/'independent.dylib'),null=sha(G/'null.dylib'),only_scientific_change='initial route; col[r] remains the stable-six-word order, so original rank constraints/counts and lazy action binding unchanged',extra_change='per-body max legal prefix diagnostic, report only'))
 charge('stage2_build',time.monotonic()-t);clock('stage2_build_checkpoint')
if __name__=='__main__':main()
