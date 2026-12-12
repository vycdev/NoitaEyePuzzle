#include <algorithm>
#include <cmath>
#include <vector>
#include <cstdint>
using namespace std;
constexpr int K=83,W=136;
using S=int16_t;
// No linkage recurrence: each candidate is scored from its original pairs.
extern "C" int check(int n,const S *Z,const S *H){
 for(int r=0;r<n;r++){
  auto z=Z+r*9*W,h=H+r*K;
  vector<int> block[K],live;
  int feat[K][2*K]={};
  double sim[K][K]={};
  for(int j=0;j<6;j++)for(int t=0;t<W;t++){
   int u=j*W+t,x=z[u];
   if(x<0)continue;
   if(block[x].empty())block[x].push_back(x);
   for(int d:{-1,1})if(t+d>=0 && t+d<W && z[u+d]>=0)
    feat[x][z[u+d]+(d<0?K:0)]++;
  }
  for(int a=0;a<K;a++)if(!block[a].empty()){
   vector<int> support;
   int l=0;
   for(int t=0;t<2*K;t++)if(feat[a][t]){
    support.push_back(t);l+=feat[a][t]*feat[a][t];
   }
   for(int b:live){
    int dot=0;
    for(int t:support)dot+=feat[a][t]*feat[b][t];
    if(dot)sim[a][b]=sim[b][a]=dot/sqrt(l*sim[b][b]);
   }
   sim[a][a]=l;
   live.push_back(a);
  }else if(h[a]!=-1)return r;
  while(live.size()>4){
   double best=-2;
   int x=-1,y=-1;
   for(int a:live)for(int b:live)if(a<b){
    double v=0;
    for(int i:block[a])for(int j:block[b])v+=sim[i][j];
    v/=block[a].size()*block[b].size();
    if(v>best+1e-12){x=a;y=b;best=v;}
   }
   block[x].insert(block[x].end(),block[y].begin(),block[y].end());
   live.erase(find(live.begin(),live.end(),y));
  }
  for(int a:live)for(int b:block[a])if(h[b]!=a)return r;
 }
 return -1;
}
extern "C" void direct(int n,int step,const S *Z,const S *H,double *s){
 for(int r=0;r<n;r++){
  auto z=Z+r*step+6*W,h=H+r*K;
  int c[3][K]={},same=0,all=0;
  double expected=0;
  for(int j=0;j<3;j++,z+=W){
   int e=0,m=0,like=0;
   for(int t=0;t<W;t++)if(z[t]>=0 && h[z[t]]>=0){
    c[j][z[t]]++;m++;
    for(int u=0;u<t;u++)if(z[u]>=0 && h[z[u]]==h[z[t]])like+=2;
    if(t && z[t-1]>=0 && h[z[t-1]]>=0){
     e++;same+=h[z[t-1]]==h[z[t]];
    }
   }
   all+=e;
   if(e)expected+=e*double(like)/(m*(m-1));
  }
  int den[2]={},num[2]={};
  for(int a=0;a<K;a++)if(h[a]>=0)for(int b=0;b<a;b++)if(h[b]>=0){
   int k=h[a]==h[b];
   for(auto &v:c)num[k]+=abs(v[a]-v[b]);
   den[k]+=3;
  }
  *s++=(same-expected)/all;
  *s++=double(num[0])/den[0]-double(num[1])/den[1];
 }
}
