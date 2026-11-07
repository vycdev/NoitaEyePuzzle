// Exact phase-image puzzle propagator. Only complete keys receive SAT status.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <random>
#include <vector>
using namespace std;using U=__uint128_t;using Clock=chrono::steady_clock;
struct Phase{int m;vector<int> glyph,id;vector<U> support;};
int N,P;vector<Phase> phases;Clock::time_point start;double cap;long long nodes=0,checks=0,hallfail=0,filters=0,leaves=0;bool capped=false,enumerate_all=false,mutant=false;vector<pair<vector<int>,vector<int>>> solutions;int maxsol=1;vector<long long> depthnodes;
void tick(){if(chrono::duration<double>(Clock::now()-start).count()>cap){capped=true;throw 1;}}
int bit(U x){uint64_t l=x;return l?__builtin_ctzll(l):64+__builtin_ctzll(uint64_t(x>>64));}
bool matching(const vector<U>& d,vector<int>& q){
 vector<int> owner(N,-1);q.assign(N,-1);
 function<bool(int,vector<bool>&)> aug=[&](int g,vector<bool>& seen){U a=d[g];while(a){int x=bit(a);a&=a-1;if(seen[x])continue;seen[x]=true;if(owner[x]<0||aug(owner[x],seen)){owner[x]=g;return true;}}return false;};
 vector<int> order(N);for(int g=0;g<N;g++)order[g]=g;sort(order.begin(),order.end(),[&](int a,int b){return __builtin_popcountll((uint64_t)d[a])+__builtin_popcountll((uint64_t)(d[a]>>64))<__builtin_popcountll((uint64_t)d[b])+__builtin_popcountll((uint64_t)(d[b]>>64));});
 for(int g:order){vector<bool> seen(N);if(!aug(g,seen)){hallfail++;return false;}}
 for(int x=0;x<N;x++)q[owner[x]]=x;return true;
}
bool propagate(vector<vector<int>>& cand,vector<U>& dom){
 bool changed=true;vector<int> q;
 while(changed){tick();changed=false;
  for(int p=0;p<P;p++){
   auto& ph=phases[p];auto& c=cand[p];vector<int> keep;vector<U> uni(ph.m,0);keep.reserve(c.size());
   for(int r:c){checks++;if((checks&65535)==0)tick();bool ok=true;
    if(!mutant)for(int j=0;j<ph.m;j++)if(!(ph.support[size_t(r)*ph.m+j]&dom[ph.glyph[j]])){ok=false;break;}
    if(ok){keep.push_back(r);for(int j=0;j<ph.m;j++)uni[j]|=ph.support[size_t(r)*ph.m+j];}
   }
   if(keep.empty())return false;
   if(keep.size()!=c.size()){filters+=c.size()-keep.size();c=move(keep);changed=true;}
   if(!mutant)for(int j=0;j<ph.m;j++){int g=ph.glyph[j];U nd=dom[g]&uni[j];if(!nd)return false;if(nd!=dom[g]){dom[g]=nd;changed=true;}}
  }
  if(!mutant){U singles=0;for(U d:dom)if(!(d&(d-1))){if(singles&d)return false;singles|=d;}
   for(U& d:dom)if(d&(d-1)){U nd=d&~singles;if(!nd)return false;if(d!=nd){d=nd;changed=true;}}
   if(!matching(dom,q))return false;
  }
 }
 return true;
}
void emit(const vector<vector<int>>& c,const vector<U>& d){
 leaves++;vector<int> ids;for(int p=0;p<P;p++)ids.push_back(phases[p].id[c[p][0]]);
 if(enumerate_all){vector<int> q(N);function<void(int,U)> rec=[&](int g,U used){if(g==N){solutions.push_back({ids,q});return;}U a=d[g]&~used;while(a){int x=bit(a);a&=a-1;q[g]=x;rec(g+1,used|(U(1)<<x));}};rec(0,0);}
 else{vector<int> q;if(mutant){q.resize(N);for(int g=0;g<N;g++)q[g]=g;}else if(!matching(d,q))return;solutions.push_back({ids,q});}
}
void search(vector<vector<int>> c,vector<U> d,int depth){
 nodes++;if(depthnodes.size()<=size_t(depth))depthnodes.resize(depth+1);depthnodes[depth]++;if(!propagate(c,d))return;
 int p=-1;for(int j=0;j<P;j++)if(c[j].size()>1&&(p<0||c[j].size()<c[p].size()))p=j;
 if(p<0){emit(c,d);return;}
 for(int r:c[p]){auto nc=c;nc[p]={r};search(move(nc),d,depth+1);if(!enumerate_all&&solutions.size()>=size_t(maxsol))return;}
}
int main(int argc,char**argv){
 start=Clock::now();cap=stod(argv[3]);string mode=argc>4?argv[4]:"solve";enumerate_all=mode=="all";mutant=mode=="mutant";ifstream in(argv[1],ios::binary);auto ri=[&](){int x;in.read((char*)&x,4);return x;};N=ri();P=ri();vector<U> dom(N);for(auto& x:dom)in.read((char*)&x,16);vector<vector<int>> cand(P);
 for(int p=0;p<P;p++){int K=ri();auto& ph=phases.emplace_back();ph.m=ri();ph.glyph.resize(ph.m);ph.id.resize(K);for(int&g:ph.glyph)g=ri();for(int&r:ph.id)r=ri();ph.support.resize(size_t(K)*ph.m);in.read((char*)ph.support.data(),ph.support.size()*16);cand[p].resize(K);for(int r=0;r<K;r++)cand[p][r]=r;}
 if(!in){cerr<<"bad binary input";return 2;}vector<double> forecasts;int forecast_seed=1174;
 try{if(mode=="forecast"){
  mt19937 rng(forecast_seed);for(int trial=0;trial<32;trial++){auto c=cand;auto d=dom;double estimate=1,prod=1;while(true){nodes++;if(!propagate(c,d))break;int p=-1;for(int j=0;j<P;j++)if(c[j].size()>1&&(p<0||c[j].size()<c[p].size()))p=j;if(p<0)break;int degree=c[p].size();prod*=degree;estimate+=prod;int r=c[p][uniform_int_distribution<int>(0,degree-1)(rng)];c[p]={r};}forecasts.push_back(estimate);}
 }else search(cand,dom,0);}catch(int){}
 ofstream out(argv[2]);out<<"{\"status\":\""<<(mode=="forecast"?"FORECAST":solutions.size()?"SAT":capped?"CAPPED":"UNSAT")<<"\",\"complete\":"<<(!capped?"true":"false")<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<",\"nodes\":"<<nodes<<",\"candidate_checks\":"<<checks<<",\"filtered\":"<<filters<<",\"hall_failures\":"<<hallfail<<",\"leaves\":"<<leaves<<",\"depth_nodes\":[";
 for(size_t i=0;i<depthnodes.size();i++){if(i)out<<',';out<<depthnodes[i];}out<<"],\"forecasts\":[";for(size_t i=0;i<forecasts.size();i++){if(i)out<<',';out<<forecasts[i];}out<<"],\"solutions\":[";
 for(size_t i=0;i<solutions.size();i++){if(i)out<<',';out<<"{\"ids\":[";for(int p=0;p<P;p++){if(p)out<<',';out<<solutions[i].first[p];}out<<"],\"q\":[";for(int g=0;g<N;g++){if(g)out<<',';out<<solutions[i].second[g];}out<<"]}";}out<<"]}\n";
}
