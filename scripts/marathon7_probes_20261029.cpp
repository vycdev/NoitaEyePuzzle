// Faster adapter for the frozen detector and unchanged length-eight counter.
// Uniform feasible block matching, then uniform exact-count no-double residuals.
#define main historical_counter_main
#include "repetition_counter_20261029.cpp"
#undef main
#include <random>
#include <fstream>
#include <string>
struct Hit {int i,j,s,e,d;array<int,83> f;};
vector<Hit> detect_fast(const vector<vector<int>>&S){
 vector<int>cuts(S.size());vector<Hit>H;
 for(int i=0;i<(int)S.size();i++)for(int j=0;j<i;j++){int t=0;while(t<(int)min(S[i].size(),S[j].size())&&S[i][t]==S[j][t])t++;cuts[i]=max(cuts[i],t);}
 for(int i=0;i<(int)S.size();i++)for(int j=i+1;j<(int)S.size();j++)for(int off=1-(int)S[i].size();off<(int)S[j].size();off++){
  const auto&x=S[i];const auto&y=S[j];int lo=max({cuts[i],cuts[j]-off,0,-off}),hi=min((int)x.size(),(int)y.size()-off);if(hi-lo<24)continue;
  int e=lo,last=-1,distinct=0,ident=0;array<int,83>f,g,cnt;f.fill(-1);g.fill(-1);cnt.fill(0);
  for(int s=lo;s<hi;s++){
   while(e<hi){int a=x[e],b=y[e+off];if((f[a]>=0&&f[a]!=b)||(g[b]>=0&&g[b]!=a))break;if(!cnt[a]){f[a]=b;g[b]=a;distinct++;}cnt[a]++;ident+=a==b;e++;}
   int len=e-s;if(e>last){if(len>=24&&4*ident<=len&&len-distinct>=3)H.push_back({i,j,s,e,off,f});last=e;}
   int a=x[s],b=y[s+off];cnt[a]--;ident-=a==b;if(!cnt[a]){f[a]=-1;g[b]=-1;distinct--;}
  }
 }return H;
}
void measure(const vector<vector<int>>&S,ostream&o,int chain=-1,int draw=-1,int changed=0){
 auto H=detect_fast(S);bodies=S;edges.clear();adj.assign(S.size(),{});ranks.clear();
 closures=offyes=offno=timedyes=timedno=ge24=visits=relations=opportunities=0;begin_time=chrono::steady_clock::now();limit_s=3;visit_cap=2000000000;max_length=8;early_above=false;
 int nc=0,breaks=0,maxoff=0,doubles=0;array<int,83>counts{};int total=0;
 for(auto&s:S)for(int t=0;t<(int)s.size();t++){counts[s[t]]++;total++;if(t)doubles+=s[t]==s[t-1];}
 double flat=0,mean=total/83.;for(int c:counts)flat+=(c-mean)*(c-mean)/mean;
 for(int k=0;k<(int)H.size();k++){
  auto h=H[k];Edge e{h.i,h.j,h.s,h.e,h.d,2*k,h.f};Edge rev;rev.a=h.j;rev.b=h.i;rev.l=h.s+h.d;rev.r=h.e+h.d;rev.d=-h.d;rev.id=2*k+1;rev.f.fill(-1);for(int x=0;x<83;x++)if(e.f[x]>=0)rev.f[e.f[x]]=x;
  adj[e.a].push_back(edges.size());edges.push_back(e);adj[rev.a].push_back(edges.size());edges.push_back(rev);
 }
 for(int i=0;i<(int)H.size();i++)for(int j=i+1;j<(int)H.size();j++)for(int x=0;x<83;x++){
  auto&f=H[i].f;auto&g=H[j].f;if(H[i].i==H[j].i&&H[i].j==H[j].j&&H[i].d==H[j].d&&f[x]>=0&&g[x]>=0)breaks+=f[x]!=g[x];
  if(f[x]>=0&&g[x]>=0&&f[g[x]]>=0&&g[f[x]]>=0){opportunities++;nc+=f[g[x]]!=g[f[x]];}
 }
 for(int i=0;i<(int)S.size();i++)for(int j=i+1;j<(int)S.size();j++){vector<int>os;for(auto&h:H)if(h.i==i&&h.j==j)os.push_back(h.d);sort(os.begin(),os.end());os.erase(unique(os.begin(),os.end()),os.end());maxoff=max(maxoff,(int)os.size());}
 int m=H.size();ranks.resize(m);vector<int>order(m);iota(order.begin(),order.end(),0);sort(order.begin(),order.end(),[](int a,int b){return to_string(2*a)+","<to_string(2*b)+",";});for(int i=0;i<m;i++)ranks[order[i]]=i;
 string status="ok";try{for(int s=0;s<(int)S.size();s++){array<int,83>id;iota(id.begin(),id.end(),0);dfs(s,s,1<<s,0,S[s].size(),0,id,-1,0);}check();}catch(const exception&e){status=e.what();}
 o<<"{\"chain\":"<<chain<<",\"draw\":"<<draw<<",\"changed_positions\":"<<changed<<",\"doubles\":"<<doubles<<",\"flatness\":"<<flat<<",\"passages\":"<<m<<",\"max_offsets\":"<<maxoff<<",\"closures\":"<<closures<<",\"noncommuting\":"<<nc<<",\"position_overlap_breaks\":"<<breaks<<",\"counter_status\":\""<<status<<"\"}\n";
}
#include <iomanip>
#include <set>
void probe_measure(const vector<vector<int>>&S,const array<int,9>&c0,int flags,ostream&o,int chain=-1,int draw=-1,int changed=0){
 auto H=(flags&9)?detect_fast(S):vector<Hit>{};int open[9]={24,24,24,5,9,5,20,20,20};
 int blocks[5][5]={{6,67,7,70,34},{7,33,8,32,33},{7,67,8,65,33},{1,28,2,33,28},{6,67,8,68,30}};
 vector<vector<int>>kind(9);for(int i=0;i<9;i++){kind[i].resize(S[i].size());for(int t=0;t<=open[i];t++)kind[i][t]=1;}
 for(auto&b:blocks)for(int t=0;t<b[4];t++){if(!kind[b[0]][b[1]+t])kind[b[0]][b[1]+t]=2;if(!kind[b[2]][b[3]+t])kind[b[2]][b[3]+t]=2;}
 o<<setprecision(17)<<"{\"chain\":"<<chain<<",\"draw\":"<<draw<<",\"changed_positions\":"<<changed;
 if(flags&1){int paired=0,align=0,a=0,b=0;set<int>offset[4];bool support[9][83]={};for(int i=0;i<9;i++)for(int t=open[i];t<(int)S[i].size();t++)support[i][S[i][t]]=true;
  for(auto&h:H)if(h.i%2==0&&h.j==h.i+1){paired++;offset[h.i/2].insert(h.d);}
  for(int i=0;i<4;i++)for(int j=i+1;j<4;j++)for(int d:offset[i])align+=offset[j].count(d);
  for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int x=0;x<83;x++)if(support[i][x]&&support[j][x]){if(i%2==0&&j==i+1)a++;else b++;}
  double stat=8*paired-((int)H.size()-paired)+align+a/4.-b/32.;o<<",\"P1\":"<<stat;
 }
 if(flags&2){int stat=0;for(int i=0;i<9;i++)stat+=c0[i]==S[i][open[i]+1];o<<",\"P2\":"<<stat;}
 if(flags&4){int adj=0,peak=0;for(int i=0;i<9;i++){int mx=0;auto target=[](int x){return x==28||x==35;};for(int t=0;t+1<(int)S[i].size();t++)adj+=!kind[i][t]&&!kind[i][t+1]&&target(S[i][t])&&target(S[i][t+1]);for(int t=0;t+8<=(int)S[i].size();t++){bool free=true;int count=0;for(int k=0;k<8;k++){free&=!kind[i][t+k];count+=target(S[i][t+k]);}if(free)mx=max(mx,count);}peak+=mx;}o<<",\"P3\":"<<32*adj+peak;}
 if(flags&8){int longest=0;for(auto&h:H)longest=max(longest,h.e-h.s);o<<",\"P4\":"<<longest;}
 o<<"}\n";
}
int main(int argc,char**argv){
 int n;if(!(cin>>n))return 2;vector<vector<int>>S(n);for(auto&s:S){int len;cin>>len;s.resize(len);for(int&x:s)cin>>x;}
 array<int,9>c0;for(int&x:c0)cin>>x;int flags;cin>>flags;
 if(argc>1&&string(argv[1])=="measure"){probe_measure(S,c0,flags,cout);return 0;}
 if(argc<4)return 2;int chain=stoi(argv[1]),draws=stoi(argv[2]);double seconds_cap=stod(argv[3]);auto stage_start=chrono::steady_clock::now();
 bool allowed[83][83];for(auto&row:allowed)for(bool&x:row){int a;cin>>a;x=a;}
 array<int,83>P,inverse;for(int&x:P)cin>>x;for(int i=0;i<83;i++)inverse[P[i]]=i;
 mt19937_64 rng(202610290656ULL+chain*1000003ULL);auto below=[&](int k){return (int)uniform_int_distribution<int>(0,k-1)(rng);};
 auto move=[&](){
  if(below(16)!=0){int a=below(83),b=below(83),u=inverse[a],v=inverse[b];if(a!=b&&allowed[u][b]&&allowed[v][a]){P[u]=b;P[v]=a;inverse[a]=v;inverse[b]=u;}return;}
  int len=2+below(82);array<int,83>us;iota(us.begin(),us.end(),0);shuffle(us.begin(),us.end(),rng);
  for(int j=0;j<len;j++)if(!allowed[us[j]][P[us[(j+1)%len]]])return;
  array<int,83>old=P;for(int j=0;j<len;j++){int a=old[us[(j+1)%len]];P[us[j]]=a;inverse[a]=us[j];}
 };
 int open[9]={24,24,24,5,9,5,20,20,20};int blocks[5][5]={{6,67,7,70,34},{7,33,8,32,33},{7,67,8,65,33},{1,28,2,33,28},{6,67,8,68,30}};
 vector<vector<int>>kind(n);vector<array<int,83>>tot(n);
 for(int i=0;i<n;i++){kind[i].resize(S[i].size());for(int t=0;t<(int)S[i].size();t++){tot[i][S[i][t]]++;if(t<=open[i])kind[i][t]=1;}}
 for(auto&b:blocks)for(int t=0;t<b[4];t++){if(!kind[b[0]][b[1]+t])kind[b[0]][b[1]+t]=2;if(!kind[b[2]][b[3]+t])kind[b[2]][b[3]+t]=2;}
 for(int i=0;i<262144;i++)move();
 for(int draw=0;draw<draws;draw++){
  if(chrono::duration<double>(chrono::steady_clock::now()-stage_start).count()>seconds_cap){cerr<<"STAGE_CAP\n";return 3;}
  for(int i=0;i<1024;i++)move();vector<vector<int>>T=S;int changed=0;
  for(int i=0;i<n;i++){
   auto remaining=tot[i];vector<int>free,pool;
   for(int t=0;t<(int)S[i].size();t++)if(kind[i][t]){T[i][t]=kind[i][t]==1?S[i][t]:P[S[i][t]];if(kind[i][t]==2)changed+=T[i][t]!=S[i][t];if(--remaining[T[i][t]]<0)return 4;}else free.push_back(t);
   for(int x=0;x<83;x++)for(int k=0;k<remaining[x];k++)pool.push_back(x);if(pool.size()!=free.size())return 5;
   bool ok=false;for(int attempt=0;attempt<100000;attempt++){shuffle(pool.begin(),pool.end(),rng);for(int k=0;k<(int)free.size();k++)T[i][free[k]]=pool[k];ok=true;for(int t=1;t<(int)T[i].size();t++)if(T[i][t]==T[i][t-1]){ok=false;break;}if(ok)break;}if(!ok)return 6;
  }
  // Rejection/permutation preserves counts by construction. Explicit A-E and
  // opening checks prevent a fast adapter from silently changing the target.
  for(int i=0;i<n;i++){array<int,83>c{};for(int t=0;t<(int)T[i].size();t++){c[T[i][t]]++;if(t<=open[i]&&T[i][t]!=S[i][t])return 7;}if(c!=tot[i])return 8;}
  for(auto&b:blocks)for(int t=0;t<b[4];t++)if(T[b[0]][b[1]+t]!=P[S[b[0]][b[1]+t]]||T[b[2]][b[3]+t]!=P[S[b[2]][b[3]+t]])return 9;
  probe_measure(T,c0,flags,cout,chain%8,draw,changed);cout.flush();
 }
}
