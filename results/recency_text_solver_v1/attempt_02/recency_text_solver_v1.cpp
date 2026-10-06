#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <set>
#include <sstream>
#include <string>
#include <vector>

// Constrained natural-text recovery search. Input contains only dense language
// weights and training ciphertext bodies. No target map or holdout is accepted.
namespace {
constexpr int N=83;
using Map=std::array<int,N>;
struct Rng { uint64_t s; uint64_t next(){uint64_t z=(s+=0x9e3779b97f4a7c15ULL);z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);} unsigned bounded(unsigned n){return unsigned(next()%n);} };
using Bodies=std::vector<std::vector<int>>;
struct DpllResult {int status=0; uint64_t nodes=0; std::vector<int> value;}; // 1 SAT, -1 UNSAT, 0 UNKNOWN
struct Solver {
 const std::vector<std::vector<int>>& clauses; uint64_t cap,nodes=0; int n; const std::vector<int>& order;
 bool rec(std::vector<int>& a) {
  if(nodes>=cap) return false; ++nodes;
  for(;;){ bool changed=false;
   for(const auto& c:clauses){bool sat=false;int unit=0,un=0;
    for(int l:c){int v=std::abs(l)-1;if(a[v]<0){unit=l;++un;}else if((a[v]==1)==(l>0)){sat=true;break;}}
    if(sat)continue;if(!un)return false;if(un==1){int v=std::abs(unit)-1,val=unit>0;if(a[v]>=0&&a[v]!=val)return false;a[v]=val;changed=true;break;}
   }
   if(!changed)break;
  }
  int pick=-1,shortest=1000000;
  for(const auto& c:clauses){bool sat=false;int u=0,vv=-1;for(int l:c){int v=std::abs(l)-1;if(a[v]<0){++u;if(vv<0||order[v]<order[vv])vv=v;}else if((a[v]==1)==(l>0)){sat=true;break;}}if(!sat&&u&&(u<shortest||(u==shortest&&(pick<0||order[vv]<order[pick])))){shortest=u;pick=vv;}}
  if(pick<0){for(int i=0;i<n;++i)if(a[i]<0&&(pick<0||order[i]<order[pick]))pick=i;}
  if(pick<0)return true;
  for(int val:{0,1}){auto b=a;b[pick]=val;if(rec(b)){a.swap(b);return true;}if(nodes>=cap)return false;}
  return false;
 }
 DpllResult run(std::vector<int> fixed){DpllResult r;r.value=fixed;bool sat=rec(r.value);r.nodes=nodes;r.status=sat?1:(nodes>=cap?0:-1);return r;}
};
std::vector<std::vector<int>> clauses_for(const Bodies& bodies,const std::vector<int>& pool){
 std::array<int,N> ix;ix.fill(-1);for(size_t i=0;i<pool.size();++i)ix[pool[i]]=int(i);
 std::vector<std::vector<int>> cs;
 for(const auto& b:bodies){std::vector<int> seq;for(int x:b)if(ix[x]>=0)seq.push_back(x);
  std::array<int,N> last;last.fill(-1);
  for(int k=0;k<(int)seq.size();++k){int a=seq[k];if(last[a]>=0){std::vector<int> in;for(int j=last[a]+1;j<k;++j)in.push_back(ix[seq[j]]);std::sort(in.begin(),in.end());in.erase(std::unique(in.begin(),in.end()),in.end());std::vector<int> c1{-ix[a]-1},c2{ix[a]+1};for(int x:in){c1.push_back(x+1);c2.push_back(-x-1);}cs.push_back(c1);cs.push_back(c2);}last[a]=k;}
 }
 return cs;
}
bool legal(const Bodies& bodies,const Map& m){for(const auto& b:bodies){std::array<std::vector<int>,64> seq;for(int x:b)seq[m[x]].push_back(x);for(const auto& s:seq)for(size_t i=1;i<s.size();++i)if(s[i]==s[i-1])return false;}return true;}
double score(const Bodies& bodies,const Map& m,int A,const std::vector<double>& w,double* qs=nullptr,double* ent=nullptr){std::array<uint64_t,64> cnt{};uint64_t pos=0;double q=0;for(const auto& b:bodies){pos+=b.size();for(int x:b)++cnt[m[x]];for(size_t i=0;i+3<b.size();++i){size_t z=m[b[i]];z=z*A+m[b[i+1]];z=z*A+m[b[i+2]];z=z*A+m[b[i+3]];q+=w[z];}}double h=0;for(int i=0;i<A;++i)if(cnt[i]){double f=double(cnt[i])/pos;h-=f*std::log(f);}h/=std::log(double(A));if(qs)*qs=q;if(ent)*ent=h;return q*h;}
}
int main(){try{std::ios::sync_with_stdio(false);std::cin.tie(nullptr);std::string magic;std::cin>>magic;if(magic!="RECENCY_TEXT_SOLVER_V1")throw std::runtime_error("bad magic");int A;uint64_t seed,budget,cap;std::cin>>A>>seed>>budget>>cap;if(A<2||A>64||!budget||budget>50000||cap>500000)throw std::runtime_error("header limits");std::vector<double>w(size_t(A)*A*A*A);for(double&x:w){std::cin>>x;if(!std::isfinite(x)||x<0)throw std::runtime_error("bad weight");}int nb;std::cin>>nb;if(nb<1||nb>64)throw std::runtime_error("body count");Bodies bodies;uint64_t positions=0;for(int i=0;i<nb;++i){size_t n;std::cin>>n;positions+=n;if(positions>1000000)throw std::runtime_error("position cap");std::vector<int>b(n);for(int&x:b){std::cin>>x;if(x<0||x>=N)throw std::runtime_error("label range");}bodies.push_back(std::move(b));}std::string extra;if(std::cin>>extra)throw std::runtime_error("trailing input");
 // Construct a legal two-way partition by DPLL. Anchors and variable order
 // are seed-shuffled; every anchor trial draws from one global node cap.
 Rng rng{seed};std::vector<int> pool;for(int i=0;i<N;++i)pool.push_back(i);auto cs=clauses_for(bodies,pool);std::vector<int> perm(N);std::iota(perm.begin(),perm.end(),0);for(int i=N-1;i>0;--i)std::swap(perm[i],perm[rng.bounded(i+1)]);std::vector<int> anchors=perm;uint64_t dnodes=0;Map best{};bool found=false;uint64_t satcount=0,unsatcount=0,unknowncount=0;
 std::vector<int> rank(N);for(int i=0;i<N;++i)rank[perm[i]]=i;
 bool initial_cap_exhausted=false;
 for(int ai=0;ai<N&&!found&&!initial_cap_exhausted;++ai)for(int aj=ai+1;aj<N&&!found;++aj){if(dnodes>=cap){++unknowncount;initial_cap_exhausted=true;break;}std::vector<int>a(N,-1);a[anchors[ai]]=0;a[anchors[aj]]=1;Solver d{cs,cap-dnodes,0,N,rank};auto r=d.run(a);dnodes+=r.nodes;if(r.status==1){++satcount;for(int i=0;i<N;++i)best[i]=r.value[i];found=true;}else if(r.status==0){++unknowncount;initial_cap_exhausted=true;break;}else ++unsatcount;}
 if(!found){std::cerr<<"no SAT split found; status="<<(dnodes>=cap?"UNKNOWN":"UNSAT")<<" nodes="<<dnodes<<"\n";return 3;}
 if(!legal(bodies,best))throw std::runtime_error("DPLL split failed literal legality");double bestscore=score(bodies,best,A,w);uint64_t accepted=0,merge_attempts=0,split_attempts=0,swap_attempts=0,legal_reject=0,dpll_skipped=0;
 // Proposals are full recomputations to keep this bounded implementation auditable.
 for(uint64_t t=0;t<budget;++t){Map cand=best;unsigned kind=rng.bounded(3);if(kind==0){++swap_attempts;int a=rng.bounded(A),b=rng.bounded(A-1);if(b>=a)++b;for(int&x:cand){if(x==a)x=b;else if(x==b)x=a;}}
  else if(kind==1){++merge_attempts;int a=rng.bounded(A),b=rng.bounded(A-1);if(b>=a)++b;for(int&x:cand)if(x==b)x=a;}
  else {++split_attempts;if(dnodes>=cap){++dpll_skipped;continue;}int cls=rng.bounded(A);std::vector<int> sub;for(int i=0;i<N;++i)if(best[i]==int(cls))sub.push_back(i);if(sub.size()<2)continue;auto cc=clauses_for(bodies,sub);std::vector<int>aa(sub.size(),-1),order(sub.size());std::iota(order.begin(),order.end(),0);for(int x=int(order.size())-1;x>0;--x)std::swap(order[x],order[rng.bounded(x+1)]);std::vector<int>srank(sub.size());for(size_t x=0;x<order.size();++x)srank[order[x]]=int(x);unsigned i=rng.bounded(sub.size()),j=rng.bounded(sub.size()-1);if(j>=i)++j;aa[i]=0;aa[j]=1;Solver d{cc,cap-dnodes,0,int(sub.size()),srank};auto rr=d.run(aa);dnodes+=rr.nodes;if(rr.status!=1){if(rr.status==0)++unknowncount;else ++unsatcount;continue;}++satcount;int newcls=-1;for(int k=0;k<A;++k)if(k!=cls){bool used=false;for(int x:best)if(x==k)used=true;if(!used){newcls=k;break;}}if(newcls<0)newcls=rng.bounded(A-1),newcls+=newcls>=cls;for(size_t k=0;k<sub.size();++k)if(rr.value[k]==1)cand[sub[k]]=newcls;}
  if(!legal(bodies,cand)){++legal_reject;continue;}double s=score(bodies,cand,A,w);if(s>bestscore){best=cand;bestscore=s;++accepted;}
 }
 double q,h;bestscore=score(bodies,best,A,w,&q,&h);std::cout<<std::setprecision(17)<<"{\"schema\":\"recency-text-solver-v1\",\"scope\":\"training-only natural text trial\",\"alphabet_size\":"<<A<<",\"seed\":"<<seed<<",\"map\":[";for(int i=0;i<N;++i)std::cout<<(i?",":"")<<best[i];std::cout<<"],\"quad_sum\":"<<q<<",\"normalized_entropy\":"<<h<<",\"score\":"<<bestscore<<",\"proposals_requested\":"<<budget<<",\"proposals_completed\":"<<budget<<",\"accepted_improvements\":"<<accepted<<",\"dpll_nodes\":"<<dnodes<<",\"dpll_node_cap\":"<<cap<<",\"dpll_sat\":"<<satcount<<",\"dpll_unsat\":"<<unsatcount<<",\"dpll_unknown\":"<<unknowncount<<",\"dpll_skipped_after_cap\":"<<dpll_skipped<<",\"merge_attempts\":"<<merge_attempts<<",\"split_attempts\":"<<split_attempts<<",\"class_label_swaps\":"<<swap_attempts<<",\"illegal_rejections\":"<<legal_reject<<",\"terminated_reason\":\"proposal_budget_completed; "<<(dnodes>=cap?"global DPLL node cap exhausted":"DPLL node cap not exhausted")<<"\",\"legal\":true}\n";return 0;
 }catch(const std::exception&e){std::cerr<<"recency_text_solver: "<<e.what()<<"\n";return 2;}}
