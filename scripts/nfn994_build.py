from nfn994_common import *
from nfn994_models import *
def build():
 clock('stage1_build_before');t=time.monotonic();s=(ROOT/'scripts/fpm991_engine.cpp').read_text()
 s=s.replace('uint8_t pull[27][27][NN];','uint8_t pull[27][43][NN];\nint layout; uint64_t deaths[BB][LL][4]={}; int occurrence[BB][LL]={}; vector<int> capfront;\nvoid dead(int b,int t,int why){deaths[b][t][why]++;}')
 s=s.replace('if((nodes&1023)==0&&timeout())return;','if((nodes&1023)==0&&timeout()){for(int b=0;b<B;b++)capfront.push_back(s.t[b]);return;}')
 s=s.replace('if(pos>=3*A||pos%3)return;int a=pos/3;','if(pos>=3*A||pos%3){dead(b,s.t[b],0);return;}int a=pos/3;')
 s=s.replace('if(s.t[b]<(int)crib[b].size()&&crib[b][s.t[b]]!=a)return;','if(s.t[b]<(int)crib[b].size()&&crib[b][s.t[b]]!=a){dead(b,s.t[b],1);return;}')
 s=s.replace('if(sites.empty())return;','if(sites.empty()){dead(b,s.t[b],3);return;}')
 s=s.replace('supplied_actions[((w[0]*27+w[1])*A+a)*N+p]','supplied_actions[(((layout==0)?index:(layout==2?0:w[0]*base+w[1]))*A+a)*N+p]')
 s=s.replace('if(!bind(s,y,p)){prefixreject++;return;}','if(!bind(s,y,p)){prefixreject++;dead(b,s.t[b],2);return;}')
 s=s.replace('if(argc!=2)return 4;','if(argc!=3)return 4;layout=stoi(argv[2]);')
 s=s.replace('started=chrono::steady_clock::now();keyword(0);','for(int b=0;b<B;b++)for(int t=0;t<(int)ct[b].size();t++){occurrence[b][t]=1;for(int u=0;u<t;u++)occurrence[b][t]+=(ct[b][u]==ct[b][t]);}\n started=chrono::steady_clock::now();keyword(0);\n cout<<"{\\\"diagnostic\\\":true,\\\"cap_frontier\\\":[";for(int b=0;b<(int)capfront.size();b++)cout<<(b?",":"")<<capfront[b];cout<<"],\\\"deaths\\\":[";bool first=true;for(int b=0;b<B;b++)for(int t=0;t<(int)ct[b].size();t++)if(deaths[b][t][0]+deaths[b][t][1]+deaths[b][t][2]+deaths[b][t][3]){cout<<(first?"":",")<<"["<<b<<","<<t<<","<<occurrence[b][t];for(int k=0;k<4;k++)cout<<","<<deaths[b][t][k];cout<<"]";first=false;}cout<<"]}\\n";')
 p=ROOT/'scripts/nfn994_engine.cpp';p.write_text(s)
 subprocess.run(['clang++','-O3','-std=c++17',str(p),'-o',str(G/'engine')],check=True,capture_output=True)
 for src in ['kernel','detect']:(ROOT/f'scripts/nfn994_null_{src}.cpp').write_bytes((ROOT/f'scripts/lfn981_null_{src}.cpp').read_bytes())
 subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/nfn994_null_kernel.cpp'),str(ROOT/'scripts/nfn994_null_detect.cpp'),'-o',str(G/'null994.dylib')],check=True,capture_output=True)
 tables=[table(m,n)for m in PRIORS for n in [10,11]]
 write(R/'BUILD994.json',dict(engine_sha256=sha(p),binary_sha256=sha(G/'engine'),tables=tables,source='fpm991_engine.cpp copy; only alphabet table stride and report-only diagnostics change',null_source_byte_identical=True));charge('stage1_compile_tables',time.monotonic()-t);clock('stage1_build_checkpoint')
if __name__=='__main__':build()
