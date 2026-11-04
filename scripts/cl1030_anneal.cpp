// Exact lazy card naming for the Noita puzzle's short CL action-key prior.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
#include <fstream>
#include <cmath>
#include <string>
#include <random>
using namespace std;
constexpr int NN=83,BB=9,LL=150;
struct State {int16_t q[NN],iq[NN]; uint8_t d[BB][NN],text[BB][LL];int t[BB];};
int N,A,B,base,mode,fault,limit,skip;double cap;
vector<int> dom[4],ct[BB],crib[BB];int fixedq[NN],w[4];
uint8_t pull[27][27][NN];
uint64_t nodes=0,words=0,hits=0,branches=0,prefixreject=0;bool stopped=false,limited=false;
chrono::steady_clock::time_point started;set<array<int,4>> legalwords;

set<vector<int>> emitted;mt19937_64 rng; double anneal_stop=0,anneal_seconds=0,lds_seconds=0;
uint64_t anneal_evaluations=0,anneal_accepted=0,anneal_restarts=0;
int preferred[NN];bool have_preferred=false;double best_fitness=-1e100,best_logp=0;int best_depth=0;
int arm=0,discrepancy_budget=0;bool budget_cut=false,keyword_named=false;
uint64_t language_evaluations=0,naming_keywords=0,roots_after_prefix=0,roots_after_propagation=0,physical_finishes=0;
vector<float> language;uint64_t powers[6]{},offsets[6]{};
uint64_t stream_hash=1469598103934665603ULL;bool tracing=false;
void trace_state(const State&s){if(!tracing)return;auto add=[](uint64_t x){stream_hash^=x;stream_hash*=1099511628211ULL;};for(int k=0;k<4;k++)add(w[k]);for(int y=0;y<N;y++)add(s.q[y]+1);for(int b=0;b<B;b++){add(s.t[b]);for(int p=0;p<N;p++)add(s.d[b][p]);}}
double seconds(){return chrono::duration<double>(chrono::steady_clock::now()-started).count();}
bool timeout(){if(seconds()>=cap){stopped=true;return true;}return false;}
bool bind(State &s,int y,int p){
 if(s.q[y]>=0)return s.q[y]==p;
 if(fault!=1&&s.iq[p]>=0)return false;
 s.q[y]=p;s.iq[p]=y;return true;
}
void advance(State &s,int b,int a){
 s.text[b][s.t[b]++]=a;uint8_t next[NN];auto P=pull[a][w[a%4]];
 for(int p=0;p<N;p++)next[p]=s.d[b][P[p]];
 copy(next,next+N,s.d[b]);
}
// Independent exact full physical finish using complete card positions.
bool physical_finish(const State&s){
 physical_finishes++;
 for(int b=0;b<B;b++){
  int pos[NN];for(int y=0;y<N;y++)pos[y]=s.q[y];
  for(int t=0;t<(int)ct[b].size();t++){
   int a=s.text[b][t];if(a<0||a>=A||pos[ct[b][t]]!=3*a)return false;
   if(t<(int)crib[b].size()&&a!=crib[b][t])return false;
   int dest[NN];for(int p=0;p<N;p++)dest[pull[a][w[a%4]][p]]=p;
   for(int y=0;y<N;y++)pos[y]=dest[pos[y]];
  }
 }return true;
}
void emit(State s){
 vector<int> labels,sites;for(int y=0;y<N;y++)if(s.q[y]<0)labels.push_back(y);
 for(int p=0;p<N;p++)if(s.iq[p]<0)sites.push_back(p);
 if(labels.size()!=sites.size()&&fault!=1)abort();
 do{
  for(int i=0;i<(int)labels.size();i++)s.q[labels[i]]=sites[i];
  if(!physical_finish(s))continue;
  // Injected fault: a language score must never become an acceptance gate.
  if(fault==5 && !language.empty() && language[0]<0)continue;
  vector<int> signature(w,w+4);for(int y=0;y<N;y++)signature.push_back(s.q[y]);if(!emitted.insert(signature).second)continue;
  hits++;legalwords.insert({w[0],w[1],w[2],w[3]});
  cout<<"{\"w\":[";for(int k=0;k<4;k++)cout<<(k?",":"")<<w[k];cout<<"],\"q\":[";
  for(int y=0;y<N;y++)cout<<(y?",":"")<<s.q[y];cout<<"],\"unseen\":"<<labels.size()<<",\"text\":[";
  for(int b=0;b<B;b++){cout<<(b?",":"")<<"[";for(int t=0;t<s.t[b];t++)cout<<(t?",":"")<<(int)s.text[b][t];cout<<"]";}cout<<"]}\n";
  if(hits>=(uint64_t)limit){limited=true;return;}
 }while(mode==1&&next_permutation(sites.begin(),sites.end()));
}
double branch_score(const State&s,int y,int p){
 language_evaluations++;int b=0;while(b<B&&(s.t[b]>=(int)ct[b].size()||ct[b][s.t[b]]!=y))b++;
 if(b==B)return -1e90;State z=s;if(!bind(z,y,p))return -1e90;
 uint64_t ctx=0;int h=0;double score=0;
 for(int t=0;t<z.t[b];t++){ctx=(ctx*A+z.text[b][t])%powers[4];h=min(4,h+1);}
 while(z.t[b]<(int)ct[b].size()){
  int origin=z.q[ct[b][z.t[b]]];if(origin<0)break;
  int pos=0;while(pos<N&&z.d[b][pos]!=origin)pos++;
  if(pos>=3*A||pos%3)return -1e90;int a=pos/3;
  if(z.t[b]<(int)crib[b].size()&&crib[b][z.t[b]]!=a)return -1e90;
  int n=min(h+1,5);score+=language.empty()?-log((double)A):language[offsets[n]+ctx*A+a];
  ctx=(ctx*A+a)%powers[4];h=min(4,h+1);advance(z,b,a);
 }return score;
}

struct Evaluation {double fitness=0,lp=0;int depth=0;bool full=true;};
Evaluation evaluate(const State&root,const int*q){
 anneal_evaluations++;Evaluation v;State z=root;
 for(int y=0;y<N;y++){z.q[y]=q[y];z.iq[q[y]]=y;}
 for(int b=0;b<B;b++){
  uint64_t ctx=0;int h=0;
  auto observe=[&](int a){int n=min(h+1,5);v.lp+=language.empty()?-log((double)A):language[offsets[n]+ctx*A+a];ctx=(ctx*A+a)%powers[4];h=min(4,h+1);};
  for(int t=0;t<z.t[b];t++)observe(z.text[b][t]);
  while(z.t[b]<(int)ct[b].size()){
   int y=ct[b][z.t[b]],pos=0;while(pos<N&&z.d[b][pos]!=q[y])pos++;
   if(pos>=3*A||pos%3){v.full=false;break;}int a=pos/3;
   if(z.t[b]<(int)crib[b].size()&&crib[b][z.t[b]]!=a){v.full=false;break;}
   observe(a);advance(z,b,a);
  }v.depth+=z.t[b];
 }
 v.fitness=6*v.depth+v.lp;
 // All proposed q are complete physical permutations. Only full physical
 // decodes can be emitted, with a separate destination replay inside emit.
 if(v.full)emit(z);
 return v;
}
void anneal(const State&root){
 double began=seconds();vector<int>labels,sites;
 for(int y=0;y<N;y++)if(root.q[y]<0)labels.push_back(y);
 for(int p=0;p<N;p++)if(root.iq[p]<0)sites.push_back(p);
 int q[NN],bestq[NN];copy(root.q,root.q+N,q);shuffle(sites.begin(),sites.end(),rng);
 for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];
 auto current=evaluate(root,q),best=current;copy(q,q+N,bestq);uniform_real_distribution<double>unit(0,1);
 while(seconds()<anneal_stop&&!limited){
  if(labels.size()<2)break;
  int x=labels[rng()%labels.size()],y=labels[rng()%labels.size()];if(x==y)continue;
  swap(q[x],q[y]);auto proposal=evaluate(root,q);
  double phase=(anneal_evaluations%20000)/20000.0,temp=8*pow(.05,phase);
  if(proposal.fitness>=current.fitness||unit(rng)<exp((proposal.fitness-current.fitness)/temp)){current=proposal;anneal_accepted++;}else swap(q[x],q[y]);
  if(current.fitness>best.fitness){best=current;copy(q,q+N,bestq);}
  if(anneal_evaluations%100000==0){shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];current=evaluate(root,q);anneal_restarts++;}
 }
 copy(bestq,bestq+N,preferred);have_preferred=true;best_fitness=best.fitness;best_logp=best.lp;best_depth=best.depth;anneal_seconds+=seconds()-began;
}
void dfs(State s,int used=0){
 if(stopped||limited)return;
 trace_state(s);nodes++;if((nodes&1023)==0&&timeout())return;
 bool change=true;
 while(change){change=false;
  for(int b=0;b<B;b++)while(s.t[b]<(int)ct[b].size()){
   int y=ct[b][s.t[b]],p=s.q[y];if(p<0)break;
   int pos=0;while(pos<N&&s.d[b][pos]!=p)pos++;
   if(pos>=3*A||pos%3)return;int a=pos/3;
   if(s.t[b]<(int)crib[b].size()&&crib[b][s.t[b]]!=a)return;
   advance(s,b,a);change=true;
  }
 }
 bool done=true;for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size())done=false;
 if(done){if(arm!=1||used==discrepancy_budget)emit(s);return;}
 roots_after_propagation++;
 // Intersect every simultaneous frontier for each new label; choose MRV.
 bool seen[NN]={};int besty=-1,bestcount=N+1,bestocc=0;vector<int> bestsites;
 for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size()){
  int y=ct[b][s.t[b]];if(seen[y])continue;seen[y]=true;
  bool allowed[NN];fill(allowed,allowed+N,true);int occ=0;
  for(int c=0;c<B;c++)if(s.t[c]<(int)ct[c].size()&&ct[c][s.t[c]]==y){
   occ++;bool here[NN]={};
   for(int a=0;a<A;a++)if(s.t[c]>=(int)crib[c].size()||crib[c][s.t[c]]==a){int p=s.d[c][3*a];if(s.iq[p]<0)here[p]=true;}
   for(int p=0;p<N;p++)allowed[p]=allowed[p]&&here[p];
  }
  vector<int> sites;for(int p=0;p<N;p++)if(allowed[p])sites.push_back(p);
  if(sites.empty())return;
  if((int)sites.size()<bestcount||((int)sites.size()==bestcount&&occ>bestocc)){besty=y;bestcount=sites.size();bestocc=occ;bestsites=sites;}
 }
 if(!keyword_named){naming_keywords++;keyword_named=true;}
 if(arm==2){anneal(s);return;}
 if(arm==1){vector<pair<int,double>> ranked;for(int p:bestsites)ranked.push_back({p,branch_score(s,besty,p)});
 stable_sort(ranked.begin(),ranked.end(),[](auto x,auto y){return x.second>y.second||(x.second==y.second&&x.first<y.first);});bestsites.clear();for(auto x:ranked)bestsites.push_back(x.first);
 if(have_preferred){auto it=find(bestsites.begin(),bestsites.end(),preferred[besty]);if(it!=bestsites.end())rotate(bestsites.begin(),it,it+1);}}
 for(int i=0;i<(int)bestsites.size();i++){int cost=arm==1&&i>0;
  if(arm==1&&used+cost>discrepancy_budget){budget_cut=true;continue;}
  int p=bestsites[i];State child=s;if(bind(child,besty,p)){branches++;dfs(child,used+cost);}if(stopped||limited)return;
 }
}
void keyword(int k){
 if(stopped||limited)return;
 if(k<4){for(int v:dom[k]){w[k]=v;keyword(k+1);if(stopped||limited)return;}return;}
 int index=((w[0]*base+w[1])*base+w[2])*base+w[3];if(fault==2&&index==skip)return;
 if((words&255)==0&&timeout())return;words++;
 State s{};fill(s.q,s.q+N,-1);fill(s.iq,s.iq+N,-1);
 for(int y=0;y<N;y++)if(fixedq[y]>=0&&!bind(s,y,fixedq[y]))return;
 for(int b=0;b<B;b++)iota(s.d[b],s.d[b]+N,0);
 // Every supplied path is checked before latent-letter search.
 for(int b=0;b<B;b++)for(int a:crib[b]){
  int y=ct[b][s.t[b]],p=s.d[b][3*a];if(fault!=4&&!bind(s,y,p)){prefixreject++;return;}advance(s,b,a);
 }
 roots_after_prefix++;keyword_named=false;have_preferred=false;
 if(arm==2||arm==3){int saved=arm;arm=2;anneal_stop=saved==3?min(cap,seconds()+max(0.0,cap*.5-anneal_seconds)):cap;dfs(s);arm=saved;if(saved==2){if(seconds()>=cap)stopped=true;return;}if(limited)return;arm=1;double began=seconds();for(int d=0;d<=N;d++){discrepancy_budget=d;budget_cut=false;dfs(s);if(stopped||limited||!budget_cut)break;}lds_seconds+=seconds()-began;arm=saved;return;}
 if(arm==1){for(int d=0;d<=N;d++){discrepancy_budget=d;budget_cut=false;dfs(s);if(stopped||limited||!budget_cut)break;}}
 else dfs(s);
}
int main(int argc,char**argv){
 if(argc<3)return 7;arm=stoi(argv[1]);rng.seed(argc>3?stoull(argv[3]):1030300000ULL);tracing=false;
 if(string(argv[2])!="-"){ifstream f(argv[2],ios::binary);float x;while(f.read((char*)&x,4))language.push_back(x);if(language.empty())return 8;}
 cin>>N>>A>>B>>base>>cap>>limit>>mode>>fault>>skip;
 if(N>NN||B>BB||3*A>N||A>27)return 2;
 powers[0]=1;for(int i=1;i<=5;i++){powers[i]=powers[i-1]*A;offsets[i]=i==1?0:offsets[i-1]+powers[i-1];}
 if(!language.empty()&&language.size()!=offsets[5]+powers[5])return 9;
 for(int k=0;k<4;k++){int n;cin>>n;while(n--){int x;cin>>x;dom[k].push_back(x);}}
 for(int y=0;y<N;y++)cin>>fixedq[y];
 for(int b=0;b<B;b++){int n,c;cin>>n>>c;if(n>LL||c>n)return 3;while(n--){int x;cin>>x;ct[b].push_back(x);}while(c--){int x;cin>>x;crib[b].push_back(x);}}
 for(int a=0;a<A;a++)for(int v=0;v<base;v++){
  vector<int>T(N);iota(T.begin(),T.end(),0);vector<int> bank,other;
  for(int p=0;p<N;p++)if(p<3*A&&p%3==0)bank.push_back(p);else other.push_back(p);
  for(auto group:{bank,other}){int n=group.size();vector<int>route(n);iota(route.begin(),route.end(),0);
   sort(route.begin(),route.end(),[&](int r,int t){return pair<int,int>{(r+a+3*v)%5,(r+2*v+a/3)%n}<pair<int,int>{(t+a+3*v)%5,(t+2*v+a/3)%n};});
   for(int i=0;i<n;i++)T[group[route[i]]]=group[route[(i+1+a%3)%n]];
  }
  for(int p=0;p<N;p++)pull[a][v][p]=T[(p+1)%N];
 }
 if(fault==3)for(int a=0;a<A;a++)for(int v=0;v<base;v++)swap(pull[a][v][0],pull[a][v][1]);
 started=chrono::steady_clock::now();keyword(0);
 cout<<"{\"summary\":true,\"words\":"<<words<<",\"nodes\":"<<nodes<<",\"branches\":"<<branches<<",\"prefix_rejected\":"<<prefixreject<<",\"hits\":"<<hits<<",\"legal_keywords\":"<<legalwords.size()<<",\"exhaustive\":"<<(!stopped&&!limited?"true":"false")<<",\"status\":\""<<(stopped?"UNKNOWN":limited?"WITNESS_LIMIT":hits?"EXHAUSTIVE":"EMPTY")<<"\",\"seconds\":"<<seconds()<<",\"stream_hash\":"<<stream_hash<<",\"language_evaluations\":"<<language_evaluations<<",\"naming_keywords\":"<<naming_keywords<<",\"roots_after_prefix\":"<<roots_after_prefix<<",\"propagated_branch_nodes\":"<<roots_after_propagation<<",\"physical_finishes\":"<<physical_finishes<<",\"discrepancy_budget\":"<<discrepancy_budget<<",\"anneal_evaluations\":"<<anneal_evaluations<<",\"anneal_accepted\":"<<anneal_accepted<<",\"anneal_restarts\":"<<anneal_restarts<<",\"anneal_seconds\":"<<anneal_seconds<<",\"lds_seconds\":"<<lds_seconds<<",\"best_fitness\":"<<best_fitness<<",\"best_depth\":"<<best_depth<<",\"best_logp\":"<<best_logp<<",\"best_q\":[";for(int y=0;y<N;y++)cout<<(y?",":"")<<preferred[y];cout<<"]}\n";
}
