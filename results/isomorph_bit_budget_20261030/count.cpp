// Step 362. One-thread exhaustive N5/A2/exact-m1 physical count.
// No input files, inherited code, solver, corpus, or Eye data.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <functional>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>
using P=std::array<int,5>;
using R=std::array<int,2>;
using W=std::array<std::vector<int>,2>;
const P ID={0,1,2,3,4};
struct Mech {R r; P s; std::array<P,2> u;};
struct Key {P d; Mech k;};
struct Counts {uint64_t c0=0,ce=0;};
const int I=2,L=5,T=8;
bool cycle(const P&s){int j=0;for(int i=0;i<5;i++){j=s[j];if(j==0)return i==4;}return false;}
bool iso(const W&c){
 for(int s=0;s<L;s++)for(int t=0;t<L;t++)
  if((c[0][I+s]==c[0][I+t])!=(c[1][I+s]==c[1][I+t]))return false;
 return true;
}
bool equal(const W&p){for(int t=0;t<L;t++)if(p[0][I+t]!=p[1][I+t])return false;return true;}
std::vector<P> perms(){std::vector<P>v;P p=ID;do{v.push_back(p);}while(std::next_permutation(p.begin(),p.end()));return v;}
std::vector<Mech> mechanics(const std::vector<P>&pv){
 std::vector<P>ts;for(int i=0;i<5;i++)for(int j=i+1;j<5;j++){P p=ID;std::swap(p[i],p[j]);ts.push_back(p);}
 std::vector<Mech>out;
 for(int x=0;x<5;x++)for(int y=0;y<5;y++)if(x!=y){R r={x,y};
  for(const auto&s:pv)if(cycle(s)&&s[x]!=x&&s[x]!=y&&s[y]!=x&&s[y]!=y){
   std::array<std::vector<P>,2>legal;
   for(int a=0;a<2;a++)for(const auto&t:ts){P u;for(int j=0;j<5;j++)u[j]=s[t[j]];
    if(u[x]!=r[a]&&u[y]!=r[a])legal[a].push_back(u);
   }
   for(const auto&u0:legal[0])for(const auto&u1:legal[1])out.push_back({r,s,{u0,u1}});
  }
 }
 return out;
}
// Gather encoder, including the ephemeral LF4 guard. Used only to make fixtures.
W encrypt(const Key&k,const W&pt,bool lf){
 W out;
 int spare=0;while(spare==k.k.r[0]||spare==k.k.r[1])spare++;
 for(int b=0;b<2;b++){P d=k.d;int prev=-1;
  for(int t=0;t<T;t++){
   P effective=d;
   if(lf&&prev>=0){int at=std::find(d.begin(),d.end(),prev)-d.begin();
    if(at==k.k.r[0]||at==k.k.r[1])std::swap(effective[at],effective[spare]);}
   int sum=0;for(int q=std::max(0,t-3);q<t;q++)sum+=pt[b][q];
   int a=pt[b][t],h=lf?(sum-a+4)%2:a,c=effective[k.k.r[h]];
   out[b].push_back(c);P next;for(int j=0;j<5;j++)next[j]=d[k.k.u[a][j]];d=next;prev=c;
  }
 }
 return out;
}
// Oracle: enumerate every D; track card positions by SCATTER, inverse U.
// Independent of the forward prediction's partial-label assignments/gather chart.
bool decode(const Key&k,const W&c,bool lf,W&p){
 int spare=0;while(spare==k.k.r[0]||spare==k.k.r[1])spare++;
 std::array<P,2>inv;
 for(int a=0;a<2;a++)for(int s=0;s<5;s++)inv[a][k.k.u[a][s]]=s;
 for(int b=0;b<2;b++){
  p[b].clear();P pos;for(int s=0;s<5;s++)pos[k.d[s]]=s;
  int previous=-1;
  for(int t=0;t<T;t++){
   int target=pos[c[b][t]],guard=-1;
   if(lf&&previous>=0){int s=pos[previous];if(s==k.k.r[0]||s==k.k.r[1])guard=s;}
   int h=-1;
   for(int q=0;q<2;q++){
    int physical=k.k.r[q];if(physical==guard)physical=spare;
    if(physical==target)h=q;
   }
   if(h<0)return false;
   int sum=0;for(int q=std::max(0,t-3);q<t;q++)sum+=p[b][q];
   int a=lf?(sum-h+4)%2:h;p[b].push_back(a);
   for(int card=0;card<5;card++)pos[card]=inv[a][pos[card]];
   previous=c[b][t];
  }
 }
 return true;
}
Counts brute(const std::vector<Mech>&ms,const std::vector<P>&pv,const W&c,bool lf){
 Counts out;W p;
 for(const auto&k:ms)for(const auto&d:pv)if(decode({d,k},c,lf,p)){
  out.c0++;out.ce+=equal(p);
 }
 return out;
}
// Exact finite forward sum, without enumerating D or using planted plaintext.
// Partial injection initial-site -> observed-face; factorial leaf completions.
struct Predictor{
 const Mech&k;const W&c;bool lf;P binding={-1,-1,-1,-1,-1};W p;Counts out;
 int spare;
 Predictor(const Mech&kk,const W&cc,bool ll):k(kk),c(cc),lf(ll){
  spare=0;while(spare==k.r[0]||spare==k.r[1])spare++;
  for(auto&w:p)w.resize(T,-1);
 }
 void walk(int b,int t,const P&chart,int previous){
  if(t==T){if(b==0){walk(1,0,ID,-1);return;}
   int unbound=std::count(binding.begin(),binding.end(),-1);uint64_t f=1;
   for(int i=2;i<=unbound;i++)f*=i;out.c0+=f;if(equal(p))out.ce+=f;return;
  }
  P transient=chart;
  if(lf&&previous>=0){
   int init=std::find(binding.begin(),binding.end(),previous)-binding.begin();
   if(init==5)throw std::runtime_error("previous face not bound");
   int site=std::find(chart.begin(),chart.end(),init)-chart.begin();
   if(site==k.r[0]||site==k.r[1])std::swap(transient[site],transient[spare]);
  }
  int sum=0;for(int q=std::max(0,t-3);q<t;q++)sum+=p[b][q];
  int obs=c[b][t];
  for(int a=0;a<2;a++){
   int h=lf?(sum-a+4)%2:a,init=transient[k.r[h]],old=binding[init];
   if(old>=0&&old!=obs)continue;
   if(old<0&&std::find(binding.begin(),binding.end(),obs)!=binding.end())continue;
   binding[init]=obs;p[b][t]=a;
   P next;for(int s=0;s<5;s++)next[s]=chart[k.u[a][s]];
   walk(b,t+1,next,obs);binding[init]=old;p[b][t]=-1;
  }
 }
};
Counts predict(const std::vector<Mech>&ms,const W&c,bool lf){
 Counts out;for(const auto&k:ms){Predictor z(k,c,lf);z.walk(0,0,ID,-1);out.c0+=z.out.c0;out.ce+=z.out.ce;}return out;
}
template<size_t N>void arr(const std::array<int,N>&v){std::cout<<'[';for(size_t i=0;i<N;i++){if(i)std::cout<<',';std::cout<<v[i];}std::cout<<']';}
void word(const std::vector<int>&v){std::cout<<'[';for(size_t i=0;i<v.size();i++){if(i)std::cout<<',';std::cout<<v[i];}std::cout<<']';}
void words(const W&w){std::cout<<'[';word(w[0]);std::cout<<',';word(w[1]);std::cout<<']';}
void counts(const Counts&v){std::cout<<"{\"C0\":"<<v.c0<<",\"CE\":"<<v.ce<<'}';}
int main(){
 auto begin=std::chrono::steady_clock::now();auto pv=perms();auto ms=mechanics(pv);
 uint64_t exhaustiveK=0;for(const auto&k:ms)for(const auto&d:pv){(void)k;(void)d;exhaustiveK++;}
 if(exhaustiveK!=1843200)throw std::runtime_error("key-cardinality mismatch");
 std::mt19937 rng(362000000);
 std::cout<<"{\"N\":5,\"A\":2,\"m\":1,\"body_lengths\":[8,8],\"edge\":[0,2,1,2,5],\"seed\":362000000,\"mechanics\":"<<ms.size()<<",\"exhaustive_K\":"<<exhaustiveK<<",\"predicted_K\":1843200,\"families\":[";
 for(int fam=0;fam<2;fam++){
  if(fam)std::cout<<',';bool lf=fam==1;Key key;W p,c,np,nc;int tries=0;
  do{
   if(++tries>10000)throw std::runtime_error("plant cap");
   key={pv[rng()%pv.size()],ms[rng()%ms.size()]};
   for(int b=0;b<2;b++){p[b].resize(T);for(int&t:p[b])t=rng()%2;}
   if(p[0][0]==p[1][0]&&p[0][1]==p[1][1])continue;
   for(int t=0;t<L;t++)p[1][I+t]=p[0][I+t];c=encrypt(key,p,lf);
   if(iso(c))break;
  }while(true);
  if(!equal(p)||!iso(c))throw std::runtime_error("bad plant");
  int nulltries=0;
  do{if(++nulltries>10000)throw std::runtime_error("null cap");np=p;
   for(int t=0;t<L;t++)np[1][I+t]=rng()%2;nc=encrypt(key,np,lf);
  }while(equal(np)||iso(nc));
  W verify;if(!decode(key,c,lf,verify)||verify!=p||!decode(key,nc,lf,verify)||verify!=np)throw std::runtime_error("physical replay mismatch");
  auto a=predict(ms,c,lf),b=brute(ms,pv,c,lf),n=predict(ms,nc,lf),o=brute(ms,pv,nc,lf);
  // Wrong full permutation: extend the observed partial injection, then exchange
  // two of its images so that at least the first observed arrow is false.
  P sigma={-1,-1,-1,-1,-1};bool used[5]={};
  for(int t=0;t<L;t++){sigma[c[0][I+t]]=c[1][I+t];used[c[1][I+t]]=true;}
  for(int s=0;s<5;s++)if(sigma[s]<0){int v=0;while(used[v])v++;sigma[s]=v;used[v]=true;}
  P wrong=sigma;int domain=c[0][I];std::swap(wrong[domain],wrong[(domain+1)%5]);
  bool wrong_ok=true;for(int t=0;t<L;t++)wrong_ok&=wrong[c[0][I+t]]==c[1][I+t];
  std::cout<<"{\"reader\":\""<<(lf?"LF4":"TC1")<<"\",\"plant_draws\":"<<tries<<",\"null_draws\":"<<nulltries<<",\"key\":{\"D\":";arr(key.d);std::cout<<",\"R\":";arr(key.k.r);std::cout<<",\"S\":";arr(key.k.s);std::cout<<",\"U\":[";arr(key.k.u[0]);std::cout<<',';arr(key.k.u[1]);std::cout<<"]},\"plant_text\":";words(p);std::cout<<",\"plant_cipher\":";words(c);std::cout<<",\"null_text\":";words(np);std::cout<<",\"null_cipher\":";words(nc);
  std::cout<<",\"plant_prediction\":";counts(a);std::cout<<",\"plant_brute\":";counts(b);std::cout<<",\"null_prediction_E_only\":";counts(n);std::cout<<",\"null_brute_E_only\":";counts(o);
  std::cout<<",\"plant_isomorph\":"<<(iso(c)?"true":"false")<<",\"null_isomorph\":"<<(iso(nc)?"true":"false")<<",\"sigma\":";arr(sigma);std::cout<<",\"wrong_sigma\":";arr(wrong);
  std::cout<<",\"wrong_sigma_accepted\":"<<(wrong_ok?"true":"false")<<",\"null_CEI\":0,\"wrong_sigma_CEI\":0}";
  if(a.c0!=b.c0||a.ce!=b.ce||n.c0!=o.c0||n.ce!=o.ce||wrong_ok)throw std::runtime_error("THEORY_MISMATCH in exact counters");
 }
 double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count();
 std::cout<<"],\"seconds\":"<<seconds<<",\"oracle_count_comparisons\":8,\"counter_mismatches\":0,\"task_null_direction\":\"MISMATCH_INFINITY_IS_NOT_SMALLER\"}\n";
}
