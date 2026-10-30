// Independent step746 implementation. No producer headers or code imports.
#include <algorithm>
#include <array>
#include <cstring>
#include <functional>
#include <set>
#include <vector>
using namespace std;
struct Arc {int a,b,l,r,d,tag; array<int,83> f;};
extern "C" {
// Literal rebuild from every starting position, rather than a sliding map.
int discover746(const int *s,const int *off,const int *len,int minimum,int *out,int capacity){
 int cut[9]={};
 for(int j=0;j<9;j++)for(int i=0;i<j;i++){int p=0;while(p<min(len[i],len[j])&&s[off[i]+p]==s[off[j]+p])p++;cut[j]=max(cut[j],p);}
 int n=0;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int d=1-len[i];d<len[j];d++){
  int lo=max({cut[i],cut[j]-d,0,-d}),hi=min(len[i],len[j]-d),last=-1;
  if(hi-lo<minimum)continue;
  for(int l=lo;l<hi;l++){
   array<int,83> f,g;f.fill(-1);g.fill(-1);int r=l,eq=0,k=0;
   for(;r<hi;r++){int x=s[off[i]+r],y=s[off[j]+r+d];if((f[x]>=0&&f[x]!=y)||(g[y]>=0&&g[y]!=x))break;if(f[x]<0)k++;f[x]=y;g[y]=x;eq+=x==y;}
   int z=r-l;
   if(r!=last&&z>=minimum&&eq*4<=z&&z-k>=3){
    if(n>=capacity)return -1;int *p=out+90*n++;p[0]=i;p[1]=j;p[2]=l;p[3]=r;p[4]=d;p[5]=k;p[6]=eq;for(int x=0;x<83;x++)p[7+x]=f[x];
   }
   last=r;
  }
 }
 return n;
}
// Passage descriptors: i,j,start,end,offset,AE, 83 mapping entries.
int floors746(const int *s,const int *off,const int *h,int n,long long *out){
 vector<Arc> e;vector<int> adj[9];int extras=0,nc=0,best=0,bad=0;set<int> deltas[9][9];
 for(int z=0;z<n;z++){
  const int *p=h+89*z;extras+=!p[5];deltas[p[0]][p[1]].insert(p[4]);
  for(int w=0;w<z;w++){
   const int *q=h+89*w;if(p[5]&&q[5])continue;
   for(int x=0;x<83;x++){int a=p[6+x],b=q[6+x];if(a>=0&&b>=0&&p[6+b]>=0&&q[6+a]>=0)nc+=p[6+b]!=q[6+a];}
  }
  Arc a{p[0],p[1],p[2],p[3],p[4],2*z,{}};for(int x=0;x<83;x++)a.f[x]=p[6+x];
  Arc b{p[1],p[0],p[2]+p[4],p[3]+p[4],-p[4],2*z+1,{}};b.f.fill(-1);for(int x=0;x<83;x++)if(a.f[x]>=0)b.f[a.f[x]]=x;
  adj[a.a].push_back(e.size());e.push_back(a);adj[b.a].push_back(e.size());e.push_back(b);
 }
 for(const Arc &a:e)for(int zi:adj[a.b]){const Arc &b=e[zi];if(b.b==a.a)continue;
  for(int qi:adj[b.b]){const Arc &c=e[qi];if(c.b!=a.a||a.d+b.d+c.d)continue;
   int lo=max({a.l,b.l-a.d,c.l-a.d-b.d}),hi=min({a.r,b.r-a.d,c.r-a.d-b.d});array<bool,83> labels{};int fail=0,agree=0;
   for(int pos=lo;pos<hi;pos++)labels[s[off[a.a]+pos]]=true;
   for(int x=0;x<83;x++)if(labels[x]){int y=a.f[x];if(y<0||b.f[y]<0||c.f[b.f[y]]<0)return -2;if(c.f[b.f[y]]==x)agree++;else fail++;}
   bad+=fail;if(!fail)best=max(best,agree);
  }
 }
 long long closures=0,nodes=0;bool capped=false;
 // Enumerate a cycle once: least numbered body, then first-edge tag tie break.
 function<void(int,int,int,int,int,int,int,int,int)> visit=[&](int root,int at,int mask,int delta,int lo,int hi,int first,int last,int depth){
  if(++nodes>20000000){capped=true;return;}
  for(int z:adj[at]){const Arc &a=e[z];if(a.tag==(last^1))continue;int l=max(lo,a.l-delta),r=min(hi,a.r-delta);if(l>=r)continue;
   if(a.b==root){if(depth<8&&delta+a.d==0&&first<(a.tag^1))closures++;}
   else if(depth<7&&a.b>root&&!(mask&(1<<a.b)))visit(root,a.b,mask|(1<<a.b),delta+a.d,l,r,first,a.tag,depth+1);
   if(capped||closures>=69)return;
  }
 };
 for(int root=0;root<9&&!capped&&closures<69;root++)for(int z:adj[root]){const Arc &a=e[z];if(a.b>root)visit(root,a.b,(1<<root)|(1<<a.b),a.d,a.l,a.r,a.tag,a.tag,1);if(capped||closures>=69)break;}
 int maxoff=0;for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)maxoff=max(maxoff,(int)deltas[i][j].size());
 out[0]=n;out[1]=extras;out[2]=closures;out[3]=nc;out[4]=best;out[5]=bad;out[6]=capped?2:(closures>=69?1:0);out[7]=maxoff;out[8]=nodes;return 0;
}
}
