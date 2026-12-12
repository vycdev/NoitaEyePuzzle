#include <cmath>
#include <algorithm>
#include <cstdint>
#include <vector>
#include <cassert>
using namespace std;
using S=int16_t;
constexpr int K=83,W=136,B=6,L=16384,Q=512,F=9,D=B*L/2/Q;
struct Rand {
 uint64_t state;
 uint64_t get(){
  auto z=(state+=0x9e3779b97f4a7c15ULL);
  z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;
  z=(z^(z>>27))*0x94d049bb133111ebULL;
  return z^(z>>31);
 }
 int index(int n){return (get()>>32)*n>>32;}
};
struct Step {uint8_t a,b,loss;};
struct Plan {
 S init[B][K];
 Step steps[B][L];
 void make(uint64_t seed){
  Rand g{seed};
  for(int j=0;j<B;j++){
   auto h=init[j];
   for(int a=0;a<K;a++)h[a]=a/21;
   for(int a=1;a<K;a++)swap(h[a],h[g.index(a+1)]);
   for(auto &s:steps[j]){
    s.a=g.index(K);s.b=g.index(K-1);if(s.b>=s.a)s.b++;
    double u=((g.get()>>11)+.5)*0x1.0p-53;
    s.loss=int(-log(u)/log((.65/20)/(.35/62)));
   }
  }
 }
};
struct Graph {
 int A[K][K]={};
 vector<int> nb[K];
 int freq[K]={};
 void build(const S *z,int omit){
  for(int j=0;j<F;j++,z+=W)if(j!=omit){
   for(int t=0;t<W;t++)if(z[t]>=0){
    int a=z[t];
    freq[a]++;
    if(t && z[t-1]>=0){
     int b=z[t-1];assert(a!=b);
     A[a][b]++;A[b][a]++;
     nb[a].push_back(b);nb[b].push_back(a);
    }
   }
  }
 }
 int energy(const S *h){
  int m=0;
  for(int a=0;a<K;a++)for(int b:nb[a])m+=h[a]==h[b];
  return m/2;
 }
 void sample(const Plan &p,S *save,bool audit){
  for(int j=0;j<B;j++){
   S h[K];copy_n(p.init[j],K,h);
   int votes[K][4]={};
   for(int a=0;a<K;a++)for(int b:nb[a])votes[a][h[b]]++;
   int m=energy(h);
   for(int t=0;t<L;t++){
    auto s=p.steps[j][t];
    int a=s.a,b=s.b,x=h[a],y=h[b];
    if(x!=y){
     int gain=votes[a][y]-votes[a][x]+votes[b][x]-votes[b][y]-2*A[a][b];
     if(gain+s.loss>=0){
      m+=gain;
      swap(h[a],h[b]);
      for(int k:nb[a]){votes[k][x]--;votes[k][y]++;}
      for(int k:nb[b]){votes[k][y]--;votes[k][x]++;}
     }
    }
    if(t>=L/2 && (t+1)%Q==0){
     if(audit)assert(m==energy(h));
     for(int i=0;i<K;i++)*save++=freq[i]?h[i]:-1;
    }
   }
  }
 }
};
// Return additive numerators and denominators so Python can pool them independently.
void sums(const S *v,const S *h,int draws,double *result){
 int c[K]={},n=0,e=0;
 vector<pair<int,int>> edges;
 for(int t=0;t<W;t++)if(v[t]>=0 && h[v[t]]>=0){
  c[v[t]]++;n++;
  if(t && v[t-1]>=0 && h[v[t-1]]>=0)edges.emplace_back(v[t-1],v[t]);
 }
 e=edges.size();
 int total=0,pairs=0,large[K]={},peak=*max_element(c,c+K);
 for(int a=0;a<K;a++)if(h[a]>=0){
  for(int b=0;b<a;b++)if(h[b]>=0){pairs++;total+=abs(c[a]-c[b]);}
 }
 int like=0,same=0,within=0,npair=0;
 for(int k=0;k<draws;k++,h+=K){
  int m[4]={},size[4]={};
  for(auto [a,b]:edges)same+=h[a]==h[b];
  for(int a=0;a<K;a++)if(h[a]>=0){
   size[h[a]]++;m[h[a]]+=c[a];
  }
  for(int j=0;j<4;j++){like+=m[j]*(m[j]-1);npair+=size[j]*(size[j]-1)/2;}
  for(int t=1;t<=peak;t++){
   int hi[4]={};
   for(int a=0;a<K;a++)if(c[a]>=t)hi[h[a]]++;
   for(int j=0;j<4;j++)within+=hi[j]*(size[j]-hi[j]);
  }
 }
 assert(npair>0 && draws*pairs>npair && n>1);
 result[0]=(same-e*double(like)/(n*(n-1)))/draws;
 result[1]=e;
 result[2]=double(total*draws-within)/(pairs*draws-npair)-double(within)/npair;
}
extern "C" void folds(int n,int audit,const S *z,const S *truth,const uint64_t *seeds,S *saved,double *out){
 vector<Plan> plans(F);
 for(int f=0;f<F;f++)plans[f].make(seeds[f]);
 S temp[D*K];
 for(int i=0;i<n;i++,z+=F*W)for(int f=0;f<F;f++,out+=6){
  Graph g;
  g.build(z,f);
  g.sample(plans[f],temp,i<audit);
  if(i<audit){copy_n(temp,D*K,saved);saved+=D*K;}
  sums(z+f*W,temp,D,out);
  if(truth[0]>=0){
   S h[K];for(int a=0;a<K;a++)h[a]=g.freq[a]?truth[a]:-1;
   sums(z+f*W,h,1,out+3);
  }
 }
}
