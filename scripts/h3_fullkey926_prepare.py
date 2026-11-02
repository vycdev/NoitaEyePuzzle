"""Deterministically adapt frozen search918 and action923 into owned H3 files."""
import os,sys,time,json,hashlib,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/h3_fullkey_20261102';G=R/'generated'
for p in [G/'tmp',G/'cache']:p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
def prepare():
 t=time.monotonic();s=(ROOT/'results/small_key_longjob2_20261102/search918.cpp').read_text();a=(ROOT/'scripts/short_rule_crib923.cpp').read_text()
 helpers=a[a.index('static vector<int> order923'):a.index('extern "C" void init923')]
 s=s.replace('// B2 ciphertext-only','// H3 ciphertext-only').replace('static vector<unsigned char> motion;','static vector<unsigned char> motion;\nstatic int rule923=2,domain_size926=27;\nstatic void initialize_h3();\nextern "C" void domain926(int n){domain_size926=n;}')
 start=s.index(' motion.resize(A*A*A*83);');end=s.index('// Every body emits',start)
 s=s[:start]+' initialize_h3();\n}\n'+helpers+'''static void initialize_h3(){
 motion.resize(12*1728*83);
 for(int a=0;a<12;a++)for(int c=0;c<1728;c++){
  int w[6],v=c;for(int j=5;j>=0;j--){int d=j<3?3:4;w[j]=v%d;v/=d;}
  make923(a,w,&motion[(a*1728+c)*83]);
 }
}
extern "C" void expand926(const int*w,int m,int off,int*deck,int*actions){
 int cs[6]={0,1,2,3,4,5};sort(cs,cs+6,[&](int i,int j){return pair<int,int>{w[i],i}<pair<int,int>{w[j],j};});
 int t=0;for(int j:cs)for(int x=j;x<83;x+=6)deck[t++]=(m*x+off)%83;
 int code=code923(w);for(int a=0;a<alpha;a++)for(int p=0;p<83;p++)actions[a*83+motion[((a%12)*1728+code)*83+p]]=p;
}
'''+s[end:]
 s=s.replace('static inline void pointers(const int* w,const unsigned char** ptr){for(int a=0;a<alpha;a++)ptr[a]=moves(a,w[a%6],w[(a+1)%6]);}','static inline void pointers(const int* w,const unsigned char** ptr){int code=code923(w);for(int a=0;a<alpha;a++)ptr[a]=&motion[((a%12)*1728+code)*83];}')
 s=s.replace('  int want=-1;if(known){int s=0;for(int j=max(0,t-3);j<t;j++)s+=known[offs[b]+j]+1;want=(known[offs[b]+t]+s)%alpha;}','  int want=-1; // Ciphertext-only: no opening predicate exists.')
 s=s.replace('  if(known&&a!=known[o+t])return false;matched++;','  matched++;')
 s=s.replace('if(x>=low){w[j]=x;visit(depth+1,x);}','if(x>=low&&x<domain_size926){w[j]=x;visit(depth+1,x);}')
 s=s.replace('for(int x=low;x<alpha;x++){w[j]=x;visit(depth+1,x);}','for(int x=low;x<domain_size926;x++){w[j]=x;visit(depth+1,x);}')
 (ROOT/'scripts/h3_fullkey926_search.cpp').write_text(s)
 p=(ROOT/'scripts/short_rule_crib_check.py').read_text();p=p[:p.index('\ndef toy(')].replace('from short_rule_crib_common import *','from h3_fullkey926_common import *')
 (ROOT/'scripts/h3_fullkey926_physical.py').write_text(p)
 c=(ROOT/'scripts/short_rule_crib_counter.cpp').read_text();c=c[:c.index('extern "C" int countind923')]
 c=c.replace('const int*cols,int mul,int off){','const int*cols,int mul,int off,int*pt){').replace('text[t]=a;if(kn','text[t]=a;pt[starts[b]+t]=a;if(kn')
 c+='''
typedef void (*emit926_t)(const int*,int,int,const int*);
extern "C" int count926(const int*c,const int*labels,int nl,int domain,const int*fixed,emit926_t emit,uint64_t*stats){
 vector<array<int,6>> routes;array<int,6> cols={0,1,2,3,4,5};do{routes.push_back(cols);}while(next_permutation(cols.begin(),cols.end()));
 uint64_t tested=0,hits=0;int w[6],values[6],pt[1027];
 for(int li=0;li<nl;li++){auto route=routes[labels[3*li]];function<void(int,int)> grow=[&](int depth,int lo){
  if(depth<6){for(int v=lo;v<domain;v++){values[depth]=v;grow(depth+1,v);}return;}
  for(int j=0;j<6;j++)w[route[j]]=values[j];
  for(int j=1;j<6;j++)if(values[j]==values[j-1]&&route[j]<route[j-1])return;
  for(int j=0;j<6;j++)if(fixed[j]>=0&&fixed[j]!=w[j])return;
  tested++;if(physicalind(c,nullptr,w,route.data(),labels[3*li+1],labels[3*li+2],pt)){hits++;if(emit)emit(w,labels[3*li+1],labels[3*li+2],pt);}
 };grow(0,0);}
 stats[0]=tested;stats[1]=hits;return hits;
}
'''
 (ROOT/'scripts/h3_fullkey926_counter.cpp').write_text(c)
 for src,out in [('scripts/h3_fullkey926_search.cpp','search926.dylib'),('scripts/h3_fullkey926_counter.cpp','counter926.dylib'),('results/h3_fullkey_20261102/generated/pins/904/source759_904.cpp','source759.dylib')]:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/src),'-o',str(G/out)],check=True)
 elapsed=time.monotonic()-t
 with (R/'MACHINE.jsonl').open('a') as f:f.write(json.dumps(dict(stage='stage1_build',seconds=elapsed,total_seconds=elapsed,includes='all three serial compiler wall times'))+'\n')
if __name__=='__main__':prepare()
