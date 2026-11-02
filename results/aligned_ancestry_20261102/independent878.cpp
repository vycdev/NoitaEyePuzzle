// Independent previous-occurrence sliding-window isomorph detector.
#include <algorithm>
#include <array>
#include <vector>
#include <set>
#include <cmath>
#include <random>
using namespace std;
struct Hit {int i,j,s,t,u,v,d,n,rich,literal;int f[83];};
extern "C" int recount868(const int* x,Hit* out,int cap){
 const int L[]={98,102,117,101,136,123,118,119,113},O[]={0,98,200,317,418,554,677,795,914};
 int cut[9]={},n=0;
 for(int j=1;j<9;j++)for(int i=0;i<j;i++){int p=0;while(p<min(L[i],L[j])&&x[O[i]+p]==x[O[j]+p])p++;cut[j]=max(cut[j],p);}
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int d=1-L[i];d<L[j];d++){
  int lo=max(cut[i],cut[j]-d),hi=min(L[i],L[j]-d),left=lo;
  int pa[83],pb[83];fill(pa,pa+83,-1);fill(pb,pb+83,-1);
  auto emit=[&](int s,int t){
   if(t-s<24)return;int f[83];fill(f,f+83,-1);set<int>a;int lit=0;
   for(int k=s;k<t;k++){int v=x[O[i]+k],w=x[O[j]+k+d];a.insert(v);f[v]=w;lit+=v==w;}
   if(t-s-int(a.size())<3||4*lit>t-s)return;
   if(n>=cap){n=-1000000;return;}
   Hit h{i,j,s,t,s+d,t+d,d,t-s,t-s-int(a.size()),lit,{}};copy(f,f+83,h.f);out[n++]=h;
  };
  for(int r=lo;r<hi;r++){
   int a=x[O[i]+r],b=x[O[j]+r+d],u=pa[a],v=pb[b];
   int next=u==v?left:max(left,max(u,v)+1);
   if(next>left){emit(left,r);if(n<0)return -1;left=next;}
   pa[a]=r;pb[b]=r;
  }
  emit(left,hi);if(n<0)return -1;
 }
 sort(out,out+n,[](const Hit&a,const Hit&b){return array<int,5>{a.i,a.j,a.s,a.u,a.t}<array<int,5>{b.i,b.j,b.s,b.u,b.t};});return n;
}
// Single-thread random-scan Metropolis on a quotient graph. Each undirected
// distinct lag edge contributes once, independent of copied occurrence count.
extern "C" int potts868(int n,int ne,const int* ea,const int* eb,const int* typ,
 const int* forbidden,unsigned long long seed,int sweeps,int interacting,int* colors){
 mt19937_64 rng(seed);vector<vector<pair<int,int>>> adj(n);
 for(int e=0;e<ne;e++){if(ea[e]==eb[e])continue;adj[ea[e]].push_back({eb[e],typ[e]});adj[eb[e]].push_back({ea[e],typ[e]});}
 for(int a=0;a<n;a++)colors[a]=-1;
 for(int a=0;a<n;a++){
  vector<int> valid;for(int c=0;c<83;c++){bool ok=c!=forbidden[a];for(auto[b,t]:adj[a])if(t==1&&colors[b]==c)ok=false;if(ok)valid.push_back(c);}
  if(valid.empty())return 1;colors[a]=valid[rng()%valid.size()];
 }
 uniform_real_distribution<double> U(0,1);
 for(int tick=0;tick<sweeps*n;tick++){
  int a=rng()%n,c=rng()%83,old=colors[a];if(c==old||c==forbidden[a])continue;
  bool legal=true;double delta=0;
  for(auto[b,t]:adj[a]){
   if(t==1&&colors[b]==c){legal=false;break;}
   if(interacting&&t!=1){double w=t==2?-log(4.):log(2.);delta+=w*((c==colors[b])-(old==colors[b]));}
  }
  if(legal&&(delta>=0||U(rng)<exp(delta)))colors[a]=c;
 }
 return 0;
}
