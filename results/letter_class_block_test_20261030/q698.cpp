// Single-thread deterministic bounded MI search. No truth or source input.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
struct RNG{uint64_t s; uint64_t next(){s^=s<<13;s^=s>>7;s^=s<<17;return s;} int below(int n){return next()%n;} double unit(){return (next()>>11)*0x1.0p-53;}};
double mi(const array<array<long long,4>,4>&t){
 array<long long,4> r{},c{};double N=0,z=0;
 for(int i=0;i<4;i++)for(int j=0;j<4;j++){r[i]+=t[i][j];c[j]+=t[i][j];N+=t[i][j];}
 if(!N)return 0;
 for(int i=0;i<4;i++)for(int j=0;j<4;j++)if(t[i][j])z+=t[i][j]*log2(t[i][j]*N/(double(r[i])*c[j]));
 return z/N;
}
int main(){
 int cases;cin>>cases;cout<<setprecision(17);
 while(cases--){
  int n,budget;uint64_t seed;cin>>n>>budget>>seed;RNG rng{seed?seed:1};
  vector<int>w(n),a(n);for(auto&x:w)cin>>x;for(auto&x:a)cin>>x;
  vector<vector<long long>>W(n,vector<long long>(n));for(auto&r:W)for(auto&x:r)cin>>x;
  vector<array<long long,4>>out(n),in(n);array<array<long long,4>,4>t{};
  auto rebuild=[&](){t={};for(int g=0;g<n;g++){out[g]={};in[g]={};for(int h=0;h<n;h++){out[g][a[h]]+=W[g][h];in[g][a[h]]+=W[h][g];t[a[g]][a[h]]+=W[g][h];}}};
  rebuild();double current=mi(t),best=current,initial=current;vector<int>ba=a;int evaluated=0,accepted=0;
  for(int it=0;it<budget;it++){
   if(it && it%(budget/4)==0){a=ba;rebuild();current=best;}
   int g=rng.below(n),h=rng.below(n);if(a[g]==a[h])continue;int left=a[g],right=a[h];
   vector<int>L{g},R{h};
   if(rng.below(4)==0){int x=rng.below(n);if(x!=g&&a[x]==left)L.push_back(x);}
   if(rng.below(4)==0){int x=rng.below(n);if(x!=h&&a[x]==right)R.push_back(x);}
   int wl=0,wr=0;for(int x:L)wl+=w[x];for(int x:R)wr+=w[x];if(wl!=wr)continue;
   vector<int>m=L;m.insert(m.end(),R.begin(),R.end());vector<int>old,newc;
   for(int x:m){old.push_back(a[x]);newc.push_back(a[x]==left?right:left);}
   auto nt=t;
   for(int i=0;i<(int)m.size();i++){int x=m[i],o=old[i],v=newc[i];for(int c=0;c<4;c++){nt[o][c]-=out[x][c];nt[v][c]+=out[x][c];nt[c][o]-=in[x][c];nt[c][v]+=in[x][c];}}
   for(int i=0;i<(int)m.size();i++)for(int j=0;j<(int)m.size();j++){
    auto z=W[m[i]][m[j]];nt[newc[i]][newc[j]]+=z;nt[newc[i]][old[j]]-=z;nt[old[i]][newc[j]]-=z;nt[old[i]][old[j]]+=z;
   }
   double value=mi(nt);evaluated++;double phase=double(it%(budget/4))/(budget/4),T=.012*pow(.0005,phase);
   if(value>=current || rng.unit()<exp((value-current)/T)){
    for(int i=0;i<(int)m.size();i++){int x=m[i];for(int z=0;z<n;z++){out[z][old[i]]-=W[z][x];out[z][newc[i]]+=W[z][x];in[z][old[i]]-=W[x][z];in[z][newc[i]]+=W[x][z];}a[x]=newc[i];}
    t=nt;current=value;accepted++;if(value>best+1e-14){best=value;ba=a;}
   }
  }
  cout<<best<<' '<<initial<<' '<<evaluated<<' '<<accepted;for(int x:ba)cout<<' '<<x;cout<<'\n';
 }
}
