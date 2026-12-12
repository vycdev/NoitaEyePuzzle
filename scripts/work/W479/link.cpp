#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdint>
using namespace std;
constexpr int K=83;
// Input has -1 for gaps and panel boundaries. Output id is minimum rank.
extern "C" void link4(int rows,int length,const int16_t *x,int16_t *out){
 for(int r=0;r<rows;r++,x+=length,out+=K){
  int size[K]={}, counts[2*K][K]={};
  double sim[K][K]={}, norm[K]={};
  vector<int> members[K], live;
  for(int t=0;t<length;t++){
   int a=x[t];
   if(a<0)continue;
   size[a]=1;
   if(t && x[t-1]>=0){
    int b=x[t-1];
    ++counts[b][a];
    ++counts[K+a][b];
   }
  }
  fill(out,out+K,-1);
  for(int a=0;a<K;a++) if(size[a]){live.push_back(a);members[a].push_back(a);}
  for(auto &c:counts){
   vector<int> nz;
   for(int a:live) if(c[a]){
    norm[a]+=c[a]*c[a];
    for(int b:nz)sim[b][a]+=c[a]*c[b];
    nz.push_back(a);
   }
  }
  for(int a:live)for(int b:live)if(a<b && sim[a][b])
   sim[b][a]=sim[a][b]/=sqrt(norm[a]*norm[b]);
  while(live.size()>4){
   int i=-1,j=-1;
   double best=-1;
   for(int a:live)for(int b:live)if(b>a && sim[a][b]>best+1e-12){
    best=sim[a][b];i=a;j=b;
   }
   for(int k:live) if(k!=i && k!=j)
    sim[k][i]=sim[i][k]=(size[i]*sim[i][k]+size[j]*sim[j][k])/(size[i]+size[j]);
   size[i]+=size[j];
   members[i].insert(members[i].end(),members[j].begin(),members[j].end());
   live.erase(find(live.begin(),live.end(),j));
  }
  for(int a:live)for(int b:members[a])out[b]=a;
 }
}
