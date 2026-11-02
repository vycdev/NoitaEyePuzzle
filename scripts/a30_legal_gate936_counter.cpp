// Task-owned verbatim copy of pinned core751; appended self counter below.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <functional>
#include <numeric>
#include <vector>
using namespace std;
struct Hit {int i,j,s,t,u,v,d,n,rich,literal; int f[83];};
static int L[9]={98,102,117,101,136,123,118,119,113};
static int B[9]={0,98,200,317,418,554,677,795,914};
static bool ae(const Hit& h){int a[5][5]={{6,7,67,70,34},{7,8,33,32,33},{7,8,67,65,33},{1,2,28,33,28},{6,8,67,68,30}};for(auto& z:a)if(h.i==z[0]&&h.j==z[1]&&h.s==z[2]&&h.u==z[3]&&h.n==z[4])return true;return false;}
extern "C" int discover(const int* S,Hit* out,int cap){
 int cut[9]={};for(int j=1;j<9;j++)for(int i=0;i<j;i++){int c=0;while(c<min(L[i],L[j])&&S[B[i]+c]==S[B[j]+c])c++;cut[j]=max(cut[j],c);}
 int count=0;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int d=1-L[i];d<L[j];d++){
  int begin=max(cut[i],cut[j]-d),end=min(L[i],L[j]-d);
  for(int s=begin;s+24<=end;s++){
   Hit h{};fill(h.f,h.f+83,-1);int inv[83];fill(inv,inv+83,-1);int t=s,distinct=0,lit=0;
   for(;t<end;t++){int x=S[B[i]+t],y=S[B[j]+t+d];if((h.f[x]>=0&&h.f[x]!=y)||(inv[y]>=0&&inv[y]!=x))break;if(h.f[x]<0){distinct++;h.f[x]=y;inv[y]=x;}lit+=x==y;}
   int n=t-s;if(n<24||n-distinct<3||4*lit>n)continue;
   if(s>begin){int x=S[B[i]+s-1],y=S[B[j]+s-1+d];if((h.f[x]<0||h.f[x]==y)&&(inv[y]<0||inv[y]==x))continue;}
   h.i=i;h.j=j;h.s=s;h.t=t;h.u=s+d;h.v=t+d;h.d=d;h.n=n;h.rich=n-distinct;h.literal=lit;
   if(count>=cap)return -1;out[count++]=h;
  }
 }
 return count;
}
struct Edge {int a,b,s,t,d,code;array<int,83> f;};
extern "C" void algebra(const int* S,const Hit* H,int n,int64_t* out){
 int64_t nc=0;int extras=0,best=0,bad=0;
 for(int x=0;x<n;x++){extras+=!ae(H[x]);for(int y=0;y<x;y++){if(ae(H[x])&&ae(H[y]))continue;for(int a=0;a<83;a++){int b=H[x].f[a],c=H[y].f[a];if(b>=0&&c>=0&&H[x].f[c]>=0&&H[y].f[b]>=0)nc+=H[x].f[c]!=H[y].f[b];}}}
 vector<Edge> edges;vector<int> adj[9];
 for(int x=0;x<n;x++){auto h=H[x];Edge e{h.i,h.j,h.s,h.t,h.d,2*x,{}};copy(h.f,h.f+83,e.f.begin());adj[e.a].push_back(edges.size());edges.push_back(e);Edge v{h.j,h.i,h.u,h.v,-h.d,2*x+1,{}};v.f.fill(-1);for(int a=0;a<83;a++)if(h.f[a]>=0)v.f[h.f[a]]=a;adj[v.a].push_back(edges.size());edges.push_back(v);}
 for(auto& e:edges)for(int zi:adj[e.b]){auto& z=edges[zi];if(z.b==e.a)continue;for(int qi:adj[z.b]){auto& q=edges[qi];if(q.b!=e.a||e.d+z.d+q.d)continue;int lo=max({e.s,z.s-e.d,q.s-e.d-z.d}),hi=min({e.t,z.t-e.d,q.t-e.d-z.d});if(lo>=hi)continue;bool seen[83]={};int yes=0,no=0;for(int t=lo;t<hi;t++){int a=S[B[e.a]+t];if(seen[a])continue;seen[a]=true;int v=q.f[z.f[e.f[a]]];if(v==a)yes++;else no++;}bad+=no;if(!no)best=max(best,yes);}}
 int count=0;int64_t nodes=0;bool capped=false;
 function<void(int,int,int,int,int,int,int,int,int)> dfs=[&](int root,int at,int mask,int d,int lo,int hi,int first,int last,int depth){
  if(++nodes>20000000){capped=true;return;}
  for(int ei:adj[at]){auto&e=edges[ei];if(e.code==(last^1))continue;int a=max(lo,e.s-d),b=min(hi,e.t-d);if(a>=b)continue;
   if(e.b==root){if(depth+1<=8&&d+e.d==0&&first<(e.code^1))count++;}
   else if(depth+1<8&&e.b>root&&!(mask&(1<<e.b)))dfs(root,e.b,mask|(1<<e.b),d+e.d,a,b,first,e.code,depth+1);
   if(capped||count>=69)return;
  }
 };
 for(int root=0;root<9&&count<69&&!capped;root++)for(int ei:adj[root]){auto&e=edges[ei];if(e.b>root)dfs(root,e.b,(1<<root)|(1<<e.b),e.d,e.s,e.t,e.code,e.code,1);if(capped||count>=69)break;}
 out[0]=n;out[1]=extras;out[2]=count;out[3]=capped?2:count>=69?1:0;out[4]=nc;out[5]=best;out[6]=bad;out[7]=nodes;
}
extern "C" void encode751(const int* pt,int n,const int* deck,const int* read,const int* actions,const int* shuffle,int A,int delay,int rail,int decode,int* output){
 int D[83],next[83],queue[8];copy(deck,deck+83,D);fill(queue,queue+8,-1);
 for(int t=0;t<n;t++){int shift=0;for(int z=0;z<delay;z++)if(queue[z]>=0)shift+=queue[z]+1;int a=pt[t];if(decode){a=-1;for(int x=0;x<A;x++){int site=rail?2*((x+shift)%41):read[x];if(D[site]==pt[t]){a=x;break;}}}if(a<0||a>=A){output[0]=-999;return;}int site=rail?2*((a+shift)%41):read[a];output[t]=decode?a:D[site];int old=delay?queue[0]:a;const int* U=old<0?shuffle:actions+83*old;for(int p=0;p<83;p++)next[p]=D[U[p]];copy(next,next+83,D);if(delay){for(int z=1;z<delay;z++)queue[z-1]=queue[z];queue[delay-1]=a;}}
}
extern "C" void physical751(const int* cipher,int n,const int* deck,const int* read,const int* actions,const int* shuffle,int A,int delay,int rail,int* output){
 int pos[83],inverse[31][83],queue[8];for(int p=0;p<83;p++)pos[deck[p]]=p;for(int a=0;a<=A;a++){const int* U=a==A?shuffle:actions+83*a;for(int p=0;p<83;p++)inverse[a][U[p]]=p;}fill(queue,queue+8,-1);
 for(int t=0;t<n;t++){int shift=0;for(int z=0;z<delay;z++)if(queue[z]>=0)shift+=queue[z]+1;int a=-1;for(int x=0;x<A;x++)if(pos[cipher[t]]==(rail?2*((x+shift)%41):read[x])){a=x;break;}if(a<0){output[0]=-999;return;}output[t]=a;int old=delay?queue[0]:a;if(old<0)old=A;for(int label=0;label<83;label++)pos[label]=inverse[old][pos[label]];if(delay){for(int z=1;z<delay;z++)queue[z-1]=queue[z];queue[delay-1]=a;}}
}
extern "C" int self932(const int* S,Hit* out,int cap){
 int cut[9]={};for(int j=1;j<9;j++)for(int i=0;i<j;i++){int c=0;while(c<min(L[i],L[j])&&S[B[i]+c]==S[B[j]+c])c++;cut[j]=max(cut[j],c);}
 int count=0;
 for(int i=0;i<9;i++)for(int d=1;d<L[i];d++){
  int begin=cut[i],end=L[i]-d;
  for(int s=begin;s+24<=end;s++){
   Hit h{};fill(h.f,h.f+83,-1);int inv[83];fill(inv,inv+83,-1);int t=s,distinct=0,lit=0;
   for(;t<end;t++){int x=S[B[i]+t],y=S[B[i]+t+d];if((h.f[x]>=0&&h.f[x]!=y)||(inv[y]>=0&&inv[y]!=x))break;if(h.f[x]<0){distinct++;h.f[x]=y;inv[y]=x;}lit+=x==y;}
   int n=t-s;if(n<24||n-distinct<3||4*lit>n)continue;
   if(s>begin){int x=S[B[i]+s-1],y=S[B[i]+s-1+d];if((h.f[x]<0||h.f[x]==y)&&(inv[y]<0||inv[y]==x))continue;}
   h.i=i;h.j=i;h.s=s;h.t=t;h.u=s+d;h.v=t+d;h.d=d;h.n=n;h.rich=n-distinct;h.literal=lit;
   if(count>=cap)return -1;out[count++]=h;
  }
 }
 return count;
}
// Owned short-rule adapter: core751's general encode751 omits the naming sum
// on its non-rail path and is not the short-rule codec. Discovery stays verbatim.
extern "C" void encode932(const int* text,int n,const int* deck,const int* reads,const int* actions,int A,int* output){
 int state[83],next[83];copy(deck,deck+83,state);
 for(int t=0;t<n;t++){
  int shift=0;for(int j=max(0,t-3);j<t;j++)shift+=text[j]+1;
  output[t]=state[reads[(text[t]+shift)%A]];
  for(int p=0;p<83;p++)next[p]=state[t<3?(p+1)%83:actions[text[t-3]*83+p]];
  copy(next,next+83,state);
 }
}
