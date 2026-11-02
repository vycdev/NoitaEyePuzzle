#include <algorithm>
#include <cmath>
#include <cstdint>
#include <numeric>
#include <random>
#include <vector>
extern "C" {
void evaluate878(const int*,int,const int*,int,const int*,const int*,int*,int*);
// Proposals contain complete units. No plaintext/ciphertext argument exists.
int optimize881(const int* base,int nb,const int* units,int nu,const int* lens,const int* forks,const int* target,uint64_t seed,int iterations,int* chosen,int* nout,int* output){
 std::mt19937_64 rng(seed);std::vector<int> state(chosen,chosen+*nout),best=state;std::vector<int> sites;int roots[1027],bins[7],bestbins[7];
 auto eval=[&](const std::vector<int>& ss){
  sites.clear();for(int idx:ss){const int* u=units+4*idx;for(int k=0;k<u[3];k++){sites.push_back(u[0]);sites.push_back(u[1]);sites.push_back(u[2]+k);}}
  evaluate878(base,nb,sites.data(),sites.size()/3,lens,forks,roots,bins);
  if(!bins[6])return 1e9;
  double cost=0;for(int b=0;b<4;b++){double d=(bins[b]-target[b])/std::max(3.,target[b]*.2);cost+=d*d;}
  // Fifth bin is descriptive: no target constraint or dose credit on it.
  return cost;
 };
 double cost=eval(state),bcost=cost;std::copy(bins,bins+7,bestbins);
 for(int it=0;it<iterations;it++){
  std::vector<int> trial=state;int op=rng()%100;
  if(trial.empty()||op<44){int idx=rng()%nu;if(std::find(trial.begin(),trial.end(),idx)!=trial.end())continue;trial.push_back(idx);}
  else if(op<66){int k=rng()%trial.size();trial.erase(trial.begin()+k);}
  else{int k=rng()%trial.size(),idx=rng()%nu;if(std::find(trial.begin(),trial.end(),idx)!=trial.end())continue;trial[k]=idx;}
  double nc=eval(trial);double temp=.03+.55*(1.-double(it%1500)/1500.);
  if(nc<cost||std::generate_canonical<double,53>(rng)<std::exp((cost-nc)/temp)){state.swap(trial);cost=nc;}
  if(nc<bcost){best=trial; // trial may now be previous state after accepted swap
   if(cost==nc)best=state;bcost=nc;std::copy(bins,bins+7,bestbins);
   if(bcost<1e-12)break;
  }
  // Restart from best periodically; this permits add/remove/move repairs.
  if(it%1500==1499){state=best;cost=bcost;}
 }
 *nout=best.size();std::copy(best.begin(),best.end(),chosen);std::copy(bestbins,bestbins+7,output);return 0;
}
}
