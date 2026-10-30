// Step463 v5: exact source-support pruning plus349 v4: prior draws of (read,F,S), exact prefix-conditioned action marginal.
// No source score, planted answer, oracle catalogue or other input is read here.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using Vec=vector<int>; using Clock=chrono::steady_clock;
constexpr int MAXN=12;
constexpr long double C=.015673386L;
struct Option { array<uint8_t,MAXN> t{}; Vec pairs; long double mass=0,best=-1; };
#ifdef CONTROL_EXACT
map<string,map<Vec,uint64_t>> exact_terms;
#endif
struct Local {long double mass=0; uint64_t leaves=0; string representative; map<int,uint64_t> coefficients;};
struct Class {long double mass=0,mass2=0; uint64_t hits=0; string representative; map<int,uint64_t> coefficients;};
struct State {array<array<uint8_t,MAXN>,9> d{}; array<int,9> at{}; array<unsigned,9> deps{}; array<string,9> text;};
int n,a,f,m,L; vector<Vec> ct(9); Vec sites,read,F,S; vector<bool> inside;
vector<Option>* domain; vector<Vec> allowed; vector<long double> normal;
Vec chosen; map<string,Local> local; uint64_t nodes=0,leaves=0; int bestprefix=0,bestaggregate=0;
string join(const Vec& v){string s;for(int x:v){if(s.size())s+=',';s+=to_string(x);}return s;}
string base_repr(){return join(S)+"\t"+join(read)+"\t"+join(F);}
string representation(){string s=base_repr();for(int j:chosen)s+="\t"+join((*domain)[j].pairs);return s;}
void progress(const State& st){
 int prefix=0,total=0;bool contiguous=true;
 for(int b=0;b<9;b++){total+=st.at[b];if(contiguous){prefix+=st.at[b];if(st.at[b]!=int(ct[b].size()))contiguous=false;}}
 bestprefix=max(bestprefix,prefix);bestaggregate=max(bestaggregate,total);
}

#include "support463.hpp"
Vec bodyorder;array<Vec,3> bodyorders;
uint64_t backjumps=0,endpoint_tests=0,order_restarts=0;
void prepare_order(int mode){
 if(bodyorders[0].empty()){
  bodyorders[0].resize(9);iota(bodyorders[0].begin(),bodyorders[0].end(),0);
  bodyorders[1]=bodyorders[0];array<int,9> distinct{};
  for(int b=0;b<9;b++)distinct[b]=set<int>(ct[b].begin(),ct[b].end()).size();
  stable_sort(bodyorders[1].begin(),bodyorders[1].end(),[&](int x,int y){
   if(distinct[x]!=distinct[y])return distinct[x]>distinct[y];return ct[x].size()>ct[y].size();});
  bodyorders[2]=bodyorders[1];reverse(bodyorders[2].begin(),bodyorders[2].end());
 }
 bodyorder=bodyorders[mode%3];++order_restarts;
}
bool advance(State& st,int& unknown,unsigned& conflict){
 array<int,MAXN> blocked{};
 for(int b:bodyorder){
  auto& d=st.d[b];
  while(st.at[b]<int(ct[b].size())){
   int letter=0;while(letter<a&&d[read[letter]]!=ct[b][st.at[b]])letter++;
   if(letter==a){progress(st);conflict=st.deps[b]|(1u<<a);return false;}
   if(chosen[letter]<0){blocked[letter]++;break;}
   st.text[b]+=char('0'+letter);auto old=d;const auto& t=(*domain)[chosen[letter]].t;
   for(int j=0;j<n;j++)d[j]=old[S[t[j]]];st.deps[b]|=1u<<letter;++st.at[b];
  }
 }
 progress(st);unknown=-1;
 for(int j=0;j<a;j++)if(blocked[j]&&(unknown<0||blocked[j]>blocked[unknown]))unknown=j;
 return true;
}
bool endpoint(const State& st,int letter,const Option& op,unsigned& conflict){
 ++endpoint_tests;
 for(int b:bodyorder){
  int at=st.at[b];if(at>=int(ct[b].size())-1)continue;
  const auto& d=st.d[b];if(d[read[letter]]!=ct[b][at])continue;
  bool ok=false;for(int r:read)if(d[S[op.t[r]]]==ct[b][at+1]){ok=true;break;}
  if(!ok){conflict=st.deps[b]|(1u<<a);return false;}
 }
 return true;
}
// Return0 if any complete extension exists; otherwise a sufficient nogood
// over action variables. The permanent base bit a is never backtracked here.
unsigned extend(State st,long double weight);
unsigned extend_inner(State st,long double weight){
 ++nodes;int letter;unsigned why=0;const unsigned base=1u<<a;
 if(!advance(st,letter,why))return why;
 if(pruning463&&!support463(st)){
  ++support_rejections463;
  // A conservative dependency: every assigned action and the permanent base.
  // This retains v4 conflict soundness even for cross-body source constraints.
  unsigned reason=base;for(int j=0;j<a;j++)if(chosen[j]>=0)reason|=1u<<j;
  return reason;
 }
 if(letter<0){
  string text;array<int,MAXN> names;names.fill(-1);int used=0;
  for(auto& row:st.text)for(char v:row){int x=v-'0';if(names[x]<0)names[x]=used++;text+=char('0'+names[x]);}
  #ifdef CONTROL_EXACT
  ++exact_terms[text][chosen];
#endif
  auto& c=local[text];c.mass+=weight;++c.leaves;++leaves;
  if(n==7){
   int crossing=0,nf=0,ng=0;for(int r:read){int inv=find(S.begin(),S.end(),r)-S.begin();crossing+=!inside[inv];}
   for(int j=0;j<a;j++){
    int inv=find(S.begin(),S.end(),read[j])-S.begin();if(inside[inv])continue;
    const auto& ps=(*domain)[chosen[j]].pairs;nf+=inside[ps[0]]&&inside[ps[1]];ng+=!inside[ps[0]]&&!inside[ps[1]];
   }
   ++c.coefficients[crossing*100+nf*10+ng];
  }
  if(c.representative.empty()){
   Vec unused;for(int j=0;j<a;j++)if(chosen[j]<0){unused.push_back(j);chosen[j]=allowed[j].front();}
   c.representative=representation();for(int j:unused)chosen[j]=-1;
  }return 0;
 }
 array<int,MAXN> blocked{};
 for(int b:bodyorder)if(st.at[b]<int(ct[b].size()))
  for(int j=0;j<a;j++)if(chosen[j]<0&&st.d[b][read[j]]==ct[b][st.at[b]])blocked[j]++;
 Vec options;int selected=-1;unsigned selected_rejected=base;
 for(int j=0;j<a;j++)if(blocked[j]){
  Vec possible;unsigned rejected=base;
  for(int k:allowed[j]){unsigned fail=0;if(endpoint(st,j,(*domain)[k],fail))possible.push_back(k);else rejected|=fail;}
  if(possible.empty())return rejected;
  if(selected<0||possible.size()<options.size()||(possible.size()==options.size()&&blocked[j]>blocked[selected])){selected=j;options=move(possible);selected_rejected=rejected;}
 }
 letter=selected;bool any=false;unsigned conflicts=selected_rejected;
 for(int k:options){
  chosen[letter]=k;unsigned fail=extend(st,weight*(*domain)[k].mass/normal[letter]);chosen[letter]=-1;
  if(!fail){any=true;continue;}
  // An independent child reason covers every remaining value. Retain the
  // endpoint and earlier-child reasons too, so every exit carries their union.
  if(!(fail&(1u<<letter))&&!any){++backjumps;return ((conflicts|fail)&~(1u<<letter))|base;}
  conflicts|=fail;
 }
 return any?0:((conflicts&~(1u<<letter))|base);
}


#ifdef ASSERT_NOGOOD
uint64_t nogood_checks=0,brute_assignments=0;
set<pair<unsigned,Vec>> checked_nogoods;
bool brute_physical(const Vec& assignments){
 ++brute_assignments;
 for(int b=0;b<9;b++){
  Vec d(n);iota(d.begin(),d.end(),0);
  for(int value:ct[b]){
   int j=0;while(j<a&&d[read[j]]!=value)++j;
   if(j==a)return false;
   Vec old=d;const auto& t=(*domain)[assignments[j]].t;
   for(int x=0;x<n;x++)d[x]=old[S[t[x]]];
  }
 }
 return true;
}
bool brute_completion(Vec& assignments,int j){
 if(j==a)return brute_physical(assignments);
 if(assignments[j]>=0)return brute_completion(assignments,j+1);
 for(int k:allowed[j]){assignments[j]=k;if(brute_completion(assignments,j+1)){assignments[j]=-1;return true;}}
 assignments[j]=-1;return false;
}
void assert_nogood(unsigned why){
 Vec fixed(a,-1);for(int j=0;j<a;j++)if(why&(1u<<j)){
  if(chosen[j]<0)throw runtime_error("nogood cites unassigned action");fixed[j]=chosen[j];
 }
 if(!checked_nogoods.insert({why,fixed}).second)return;
 ++nogood_checks;
 if(brute_completion(fixed,0)){
  cerr<<"UNSOUND NOGOOD mask="<<why<<" chosen="<<join(chosen)<<"\n";
  throw runtime_error("brute-force nogood assertion failed");
 }
}
#endif
unsigned extend(State st,long double weight){
 unsigned why=extend_inner(st,weight);
 #ifdef ASSERT_NOGOOD
 if(why)assert_nogood(why);
 #endif
 return why;
}

vector<Option> make_domain(){
 vector<pair<int,int>> pairs;vector<long double> w;
 for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){
  pairs.push_back({x,y});w.push_back(inside[x]!=inside[y]?C/n*(1.L/f+1.L/(n-f)):(1-C)*2.L/n/(inside[x]?f-1:n-f-1));
 }
 map<string,Option> aggregated;
 for(int i=0;i<int(pairs.size());i++)for(int j=0;j<(m==1?1:int(pairs.size()));j++){
  array<uint8_t,MAXN> t{};for(int x=0;x<n;x++)t[x]=x;
  auto [x,y]=pairs[i];swap(t[x],t[y]);Vec ps{x,y};long double mass=w[i];
  if(m==2){auto [u,v]=pairs[j];swap(t[u],t[v]);ps.push_back(u);ps.push_back(v);mass*=w[j];}
  string code(reinterpret_cast<const char*>(t.data()),n);auto& op=aggregated[code];op.t=t;op.mass+=mass;
  if(mass>op.best){op.best=mass;op.pairs=ps;}
 }
 vector<Option> out;long double z=0;for(auto& [_,op]:aggregated){z+=op.mass;out.push_back(op);}
 if(fabsl(z-1)>1e-14L)throw runtime_error("unconditioned action mass");return out;
}
int main(int argc,char**argv){
 if(argc!=6)return 2;ifstream in(argv[1]);ofstream out(argv[2]);double cap=stod(argv[3]);uint64_t seed=stoull(argv[4]);bool pilot=stoi(argv[5]);
 in>>n>>a>>f>>m;if(n>MAXN||m<1||m>2)return 3;L=0;
 for(auto& row:ct){int l;in>>l;L+=l;row.resize(l);for(int& x:row)in>>x;}
 read_source463(in);
 sites.resize(n);iota(sites.begin(),sites.end(),0);mt19937_64 rng(seed);
 auto uni=[&](){return generate_canonical<long double,64>(rng);};
 map<int,vector<Option>> domains;
 unordered_map<string,map<string,Local>> cache;cache.reserve(200000);map<string,Class> classes;
 uint64_t draws=0,full=0,cache_hits=0,bases=0;set<string> pilotkeys,exact_seen;
 auto start=Clock::now();long double total_mass=0,total_mass2=0;
 prepare_order(seed%3);
 while(chrono::duration<double>(Clock::now()-start).count()<cap){
  if((draws&4095)==0)prepare_order((seed+draws/4096)%3);
  ++draws;Vec rest;for(int x:sites)if(x!=ct[0][0])rest.push_back(x);shuffle(rest.begin(),rest.end(),rng);
  read={ct[0][0]};for(int j=0;j<a-1;j++)read.push_back(rest[j]);sort(read.begin(),read.end());
  F=read;for(int j=a-1;int(F.size())<f;j++)F.push_back(rest[j]);sort(F.begin(),F.end());
  inside.assign(n,false);int mask=0;for(int x:F){inside[x]=true;mask|=1<<x;}Vec G;for(int x:sites)if(!inside[x])G.push_back(x);
  S=sites;for(Vec group:{F,G}){Vec vals=group;shuffle(vals.begin(),vals.end(),rng);for(int j=0;j<int(group.size());j++)S[group[j]]=vals[j];}
  Vec xf=F,xg=G;shuffle(xf.begin(),xf.end(),rng);shuffle(xg.begin(),xg.end(),rng);
  for(int j=0;j<min(f,n-f);j++)if(uni()<C)swap(S[xf[j]],S[xg[j]]);
  string base;for(auto v:{S,read,F})for(int x:v)base+=char(x);
  auto found=cache.find(base);map<string,Local>* result=nullptr;
  if(!pilot&&found!=cache.end()){++cache_hits;result=&found->second;}
  else{
   ++bases;auto it=domains.find(mask);if(it==domains.end())it=domains.emplace(mask,make_domain()).first;domain=&it->second;
   allowed.assign(a,{});normal.assign(a,0);chosen.assign(a,-1);
   for(int j=0;j<a;j++)for(int k=0;k<int(domain->size());k++){
    const auto& op=(*domain)[k];bool ok=true;for(int r:read)if(S[op.t[r]]==read[j]){ok=false;break;}
    if(ok){allowed[j].push_back(k);normal[j]+=op.mass;}
   }
   for(auto z:normal)if(!(z>0))throw runtime_error("zero legal-action normalizer");
   if(pilot){
    for(int j=0;j<a;j++){long double u=uni()*normal[j];for(int k:allowed[j]){u-=(*domain)[k].mass;if(u<=0){chosen[j]=k;break;}}if(chosen[j]<0)chosen[j]=allowed[j].back();}
    pilotkeys.insert(representation());if(pilotkeys.size()>=2){for(auto& s:pilotkeys)out<<s<<'\n';cerr<<"{\"draws\":"<<draws<<",\"distinct_legal_keys\":2,\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<"}\n";return 0;}continue;
   }
   local.clear();State st;for(auto& d:st.d)for(int x=0;x<n;x++)d[x]=x;
   extend(st,1);result=&local;
   if(cache.size()<200000){auto inserted=cache.emplace(base,move(local));result=&inserted.first->second;}
  }
  long double sum=0;bool first_exact=n==7&&!result->empty()&&exact_seen.insert(base).second;
  for(auto& [text,c]:*result){
   auto& target=classes[text];target.mass+=c.mass;target.mass2+=c.mass*c.mass;target.hits+=c.leaves;full+=c.leaves;sum+=c.mass;
   if(target.representative.empty())target.representative=c.representative;
   if(first_exact)for(auto& [state,count]:c.coefficients)target.coefficients[state]+=count;
  }
  total_mass+=sum;total_mass2+=sum*sum;
 }
 out<<setprecision(23);for(auto& [text,c]:classes){
  out<<c.hits<<'\t'<<c.mass<<'\t'<<c.mass2<<'\t';bool first=true;
  for(auto& [state,count]:c.coefficients){if(!first)out<<',';first=false;out<<state<<':'<<count;}
  if(first)out<<'-';out<<'\t'<<text<<'\t'<<c.representative<<'\n';
 }
 cerr<<setprecision(16)<<"{\"draws\":"<<draws<<",\"full_decode_hits\":"<<full<<",\"classes\":"<<classes.size()<<",\"best_decoded_prefix\":"<<bestprefix<<",\"best_aggregate_decoded_cells\":"<<bestaggregate
  <<",\"base_states_evaluated\":"<<bases<<",\"cached_base_replays\":"<<cache_hits<<",\"cache_entries\":"<<cache.size()<<",\"prefix_nodes\":"<<nodes<<",\"uncached_complete_leaves\":"<<leaves
  <<",\"conflict_backjumps\":"<<backjumps<<",\"endpoint_tests\":"<<endpoint_tests<<",\"body_order_restarts\":"<<order_restarts<<",\"conditional_mass_estimate\":"<<total_mass/draws<<",\"conditional_mass_standard_error\":"<<sqrtl(max(0.L,total_mass2/draws-powl(total_mass/draws,2))/draws)
  <<",\"source_support_tests\":"<<support_tests463<<",\"source_support_rejections\":"<<support_rejections463<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<"}\n";
}
