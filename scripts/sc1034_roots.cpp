// Step1026 blank-field relation-form puzzle consumer, copied from pinned1024 S/J. Exact puzzle search.
// Forks and transported readers are constraints; -1 means an unspecified letter.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
constexpr int NN=83,BB=9,LL=150;
// Step1034 no-language root census. No speculative S/J forest or DFS is called.
vector<int> root_survivors;
vector<array<int,4>> root_deaths; // keyword pair ID, body, zero-based position, reason
uint64_t root_completed=0;

struct State {int16_t q[NN],iq[NN]; uint8_t d[BB][NN],text[BB][LL];int t[BB];};
int N,A,B,base,mode,fault,limit,skip,relation_t;double cap;
int fork_at[BB][BB];uint64_t relation_checks=0,relation_rejects=0;
vector<uint8_t> supplied_actions;
int readsite[30],readletter[NN];
vector<int> dom[4],ct[BB],crib[BB];int fixedq[NN],w[4];
uint8_t pull[30][30][NN];
uint64_t nodes=0,words=0,hits=0,branches=0,prefixreject=0;bool stopped=false,limited=false;
chrono::steady_clock::time_point started;set<array<int,4>> legalwords;
double seconds(){return chrono::duration<double>(chrono::steady_clock::now()-started).count();}
bool timeout(){if(seconds()>=cap){stopped=true;return true;}return false;}
bool bind(State &s,int y,int p){
 if(s.q[y]>=0)return s.q[y]==p;
 if(s.iq[p]>=0)return false;
 s.q[y]=p;s.iq[p]=y;return true;
}
void advance(State &s,int b,int a){
 s.text[b][s.t[b]++]=a;uint8_t next[NN];auto P=pull[a][w[a%4]];
 for(int p=0;p<N;p++)next[p]=s.d[b][P[p]];
 copy(next,next+N,s.d[b]);
}
set<vector<int>> emitted;
void emit(State s){
 vector<int> labels,sites;for(int y=0;y<N;y++)if(s.q[y]<0)labels.push_back(y);
 for(int p=0;p<N;p++)if(s.iq[p]<0)sites.push_back(p);
 if(labels.size()!=sites.size())abort();
 do{
  for(int i=0;i<(int)labels.size();i++)s.q[labels[i]]=sites[i];
  vector<int> signature(w,w+4);for(int y=0;y<N;y++)signature.push_back(s.q[y]);if(!emitted.insert(signature).second)continue;
  hits++;legalwords.insert({w[0],w[1],w[2],w[3]});
  cout<<"{\"seconds_at_emit\":"<<seconds()<<",\"nodes_at_emit\":"<<nodes<<",\"w\":[";for(int k=0;k<4;k++)cout<<(k?",":"")<<w[k];cout<<"],\"q\":[";
  for(int y=0;y<N;y++)cout<<(y?",":"")<<s.q[y];cout<<"],\"unseen\":"<<labels.size()<<",\"text\":[";
  for(int b=0;b<B;b++){cout<<(b?",":"")<<"[";for(int t=0;t<s.t[b];t++)cout<<(t?",":"")<<(int)s.text[b][t];cout<<"]";}cout<<"]}\n";
  if(hits>=(uint64_t)limit){limited=true;return;}
 }while(mode==1&&next_permutation(sites.begin(),sites.end()));
}
// d_b = F_b^{-1}; equality of d_x r(x) and d_y r(y) is exactly
// r(y)=F_y F_x^{-1}r(x), without assigning the unknown initial naming.
struct FieldRelation{int b,t,c,u,n;};
vector<FieldRelation> ties,unequal_fields;
uint64_t field_checks=0,field_rejects=0;uint64_t named_nodes[NN+1]{};
bool fields_ok(const State&s){
 field_checks++;
 if(fault!=7)for(auto e:ties)for(int k=0;k<e.n;k++)
  if(s.t[e.b]>e.t+k&&s.t[e.c]>e.u+k&&s.text[e.b][e.t+k]!=s.text[e.c][e.u+k]){field_rejects++;return false;}
 if(fault!=8)for(auto e:unequal_fields){
  bool different=false,full=s.t[e.b]>=e.t+e.n&&s.t[e.c]>=e.u+e.n;
  for(int k=0;k<e.n;k++)if(s.t[e.b]>e.t+k&&s.t[e.c]>e.u+k&&s.text[e.b][e.t+k]!=s.text[e.c][e.u+k])different=true;
  if(full&&!different){field_rejects++;return false;}
 }
 return true;
}
bool relations(const State&s){
 if(!fields_ok(s))return false;
 for(int b=0;b<B;b++)for(int c=b+1;c<B;c++){
  int f=fork_at[b][c];
  for(int t=0;t<min(f,min(s.t[b],s.t[c]));t++)if(s.text[b][t]!=s.text[c][t])return false;
  if(f<(int)ct[b].size()&&f<(int)ct[c].size()&&s.t[b]>f&&s.t[c]>f&&s.text[b][f]==s.text[c][f])return false;
 }
 int t=relation_t;if(t<0||B<2||s.t[0]<=t||s.t[1]<=t)return true;
 relation_checks++;int d[2][NN];for(int b=0;b<2;b++){
  iota(d[b],d[b]+N,0);
  for(int u=0;u<t;u++){
   int a=s.text[b][u];auto P=pull[a][w[a%4]];int next[NN];
   for(int p=0;p<N;p++)next[p]=fault==3?P[d[b][p]]:d[b][P[p]];
   copy(next,next+N,d[b]);
  }
 }
 bool equal_sites=d[0][readsite[s.text[0][t]]]==d[1][readsite[s.text[1][t]]];
 if(fault==2)equal_sites=s.text[0][t]==s.text[1][t];
 bool ok=equal_sites==(ct[0][t]==ct[1][t]);if(!ok)relation_rejects++;return ok;
}
// Sound necessary-condition probes. Abandoning a probe returns MAYBE, never NO.
#ifndef PRUNE_R
#define PRUNE_R 0
#endif
#ifndef PRUNE_J
#define PRUNE_J 0
#endif
uint64_t rchecks=0,rprunes=0,jchecks=0,jprunes=0,jstates=0,junknown=0,jreuses=0,jstored=0;
int upto(int b){return min((int)ct[b].size(),max((int)crib[b].size(),b<2?relation_t+1:0));}
// R: force literal readers in a temporary partial naming, decoding already bound
// free readers. This is unit propagation, not a guessed free letter. The original
// path state is untouched; any completion must extend every temporary binding.
bool reader_bound(const State&root){
 rchecks++;State s=root;bool changed=true;
 while(changed){changed=false;
  for(int b=0;b<B;b++)while(s.t[b]<upto(b)){
   int t=s.t[b],y=ct[b][t],a=t<(int)crib[b].size()?crib[b][t]:-1;
   if(a<0){if(s.q[y]<0)break;int p=0;while(p<N&&s.d[b][p]!=s.q[y])p++;if(p==N||readletter[p]<0){rprunes++;return false;}a=readletter[p];}
   if(!bind(s,y,int(s.d[b][readsite[a]]))){rprunes++;return false;}
   advance(s,b,a);if(!relations(s)){rprunes++;return false;}changed=true;
  }
 }
 // Frontier reader domains also enforce a fork or transported return as soon as
 // the opposite path is decoded there, before this card is bound in the DFS.
 for(int b=0;b<B;b++)if(s.t[b]<upto(b)){
  int t=s.t[b],y=ct[b][t];bool any=false;
  for(int a=0;a<A&&!any;a++){
   if(t<(int)crib[b].size()&&crib[b][t]>=0&&crib[b][t]!=a)continue;
   int p=s.d[b][readsite[a]];if(s.q[y]>=0?s.q[y]!=p:s.iq[p]>=0)continue;
   bool ok=true;
   for(int c=0;c<B&&ok;c++)if(c!=b&&s.t[c]>t){int f=fork_at[b][c];if(t<f&&a!=s.text[c][t])ok=false;if(t==f&&a==s.text[c][t])ok=false;}
   if(ok&&b<2&&t==relation_t&&s.t[1-b]>t){
    int d[NN];iota(d,d+N,0);for(int u=0;u<t;u++){int aa=s.text[1-b][u];auto P=pull[aa][w[aa%4]];int next[NN];for(int v=0;v<N;v++)next[v]=fault==3?P[d[v]]:d[P[v]];copy(next,next+N,d);}
    bool eq=p==d[readsite[s.text[1-b][t]]];if(fault==2)eq=a==s.text[1-b][t];ok=eq==(ct[b][t]==ct[1-b][t]);
   }
   any=ok;
  }
  if(!any){rprunes++;return false;}
 }
 return true;
}
#include <bitset>
// J is the 1008 exact joint free-class crib forest, conditioned on the current
// naming. All unspecified coordinates range over the full alphabet; errors=0.
// Its failure is a necessary refutation; success is only MAYBE for the suffix.
struct JCore {bitset<NN> used;int16_t values[NN];};
vector<JCore> jcache;const State*jroot;bitset<NN> jtrace;
int jsteps;bool jgaveup;
void consult(const State&s,int y,int p){
 if(jroot->q[y]>=0)jtrace.set(y);
 if(jroot->iq[p]>=0)jtrace.set(jroot->iq[p]);
}
bool forest(State s,int b){
 jstates++;if(++jsteps>4096){jgaveup=true;return true;}
 if(s.t[b]>=upto(b)){if(++b==B)return true;return forest(s,b);}
 int t=s.t[b],y=ct[b][t];
 for(int a=0;a<A;a++){
  if(t<(int)crib[b].size()&&crib[b][t]>=0&&crib[b][t]!=a)continue;
  int p=s.d[b][readsite[a]];consult(s,y,p);
  State c=s;if(!bind(c,y,p))continue;advance(c,b,a);
  if(PRUNE_R&&!relations(c))continue;
  if(forest(c,b))return true;
 }
 return false;
}
bool joint_bound(const State&root){
 jchecks++;
 for(const auto&c:jcache){bool match=true;for(int y=0;y<N&&match;y++)if(c.used[y]&&root.q[y]!=c.values[y])match=false;if(match){jreuses++;jprunes++;return false;}}
 // Reset decks to the current exact body frontiers; shared naming persists
 // across the forest. The scopes include process input and exact keyword;
 // keyword() clears the cache before installing each action table.
 jroot=&root;jtrace.reset();
 // The already-decoded paths depend on these root assignments too.
 for(int b=0;b<B;b++)for(int t=0;t<root.t[b];t++)jtrace.set(ct[b][t]);
 jsteps=0;jgaveup=false;
 bool maybe=forest(root,0);if(jgaveup)junknown++;
 if(!maybe){JCore c{};c.used=jtrace;for(int y=0;y<N;y++)c.values[y]=root.q[y];if(jcache.size()<256){jcache.push_back(c);jstored++;}jprunes++;return false;}
 return true;
}

// Pinned 1019 P1 ordering: 1/5 serial annealing, then 4/5 exact LDS.
// Language changes visiting order only. The original consumer alone emits keys.
#include <cmath>
#include <random>
#include <map>
#ifndef LANG_L
#define LANG_L 0
#endif
#ifndef SUFFIX_S
#define SUFFIX_S 0
#endif
vector<float> language;uint64_t offsets[6]{},powers[6]{};
mt19937_64 rng(1024100000);uint64_t evaluations=0,accepted=0,restarts=0;
int phase=1,discrepancy=0,completed_discrepancy=-1;
bool budget_cut=false,phase_expired=false;double anneal_end=0;
int trace_mode=0;int16_t truthq[NN];
uint64_t suffix_checks=0,suffix_prunes=0,suffix_steps=0,suffix_unknown=0;
// See SOUNDNESS1024: each slot holds a superset of reachable origin cards.
bool suffix_bound(const State&root){
 suffix_checks++;int work=0;
 bitset<NN> all,free;for(int p=0;p<N;p++){all.set(p);if(root.iq[p]<0)free.set(p);}
 bitset<NN> names[NN];for(int y=0;y<N;y++){if(root.q[y]>=0)names[y].set(root.q[y]);else names[y]=free;}
 for(int b=0;b<B;b++){
  bitset<NN> deck[NN];for(int p=0;p<N;p++)deck[p].set(root.d[b][p]);
  for(int t=root.t[b];t<(int)ct[b].size();t++){
   suffix_steps++;int y=ct[b][t];vector<int> letters;bitset<NN> origins;
   for(int a=0;a<A;a++){
    if(t<(int)crib[b].size()&&crib[b][t]>=0&&a!=crib[b][t])continue;
    bool ok=true;for(int c=0;c<B&&ok;c++)if(c!=b&&root.t[c]>t){int f=fork_at[b][c];if(t<f&&a!=root.text[c][t])ok=false;if(t==f&&a==root.text[c][t])ok=false;}
    if(ok&&(deck[readsite[a]]&names[y]).any()){letters.push_back(a);origins|=deck[readsite[a]]&names[y];}
   }
   names[y]&=origins;if(letters.empty()||names[y].none()){suffix_prunes++;return false;}
   // Relax correlations between slots, letters, repetitions and body paths.
   bitset<NN> next[NN];
   for(int a:letters){auto P=pull[a][w[a%4]];for(int p=0;p<N;p++){
    next[p]|=P[p]==readsite[a]?(deck[P[p]]&names[y]):deck[P[p]];
    if(++work>32768){suffix_unknown++;return true;}
   }}
   for(int p=0;p<N;p++)deck[p]=next[p];
   // Once all slots include all origins, no later transition can refute this
   // body without stronger correlations. Continuing other bodies is sound.
   bool saturated=true;for(int p=0;p<N;p++)if(deck[p]!=all){saturated=false;break;}
   if(saturated)break;
  }
 }
 return true;
}
double letter_logp(const State&s,int b,int t,int a){
 if(language.empty())return -log((double)A);int h=min(t,4),ctx=0;for(int u=t-h;u<t;u++)ctx=ctx*A+s.text[b][u];
 return language[offsets[h+1]+(uint64_t)ctx*A+a];
}
// Score each candidate and subsequent forced letters in every simultaneous
// body frontier for this label. Contradictions rank last but stay in the tree.
vector<int> language_order(const State&s,int y,const vector<int>&sites){
 vector<pair<double,int>> scores;
 for(int p:sites){State c=s;bind(c,y,p);double score=0;bool bad=false;
  for(int b=0;b<B;b++)if(c.t[b]<(int)ct[b].size()&&ct[b][c.t[b]]==y){
   while(c.t[b]<(int)ct[b].size()){
    int t=c.t[b],label=ct[b][t],origin=c.q[label];if(origin<0)break;
    int pos=0;while(pos<N&&c.d[b][pos]!=origin)pos++;
    if(pos>=N||readletter[pos]<0){bad=true;break;}int a=readletter[pos];
    if(t<(int)crib[b].size()&&crib[b][t]>=0&&crib[b][t]!=a){bad=true;break;}
    score+=letter_logp(c,b,t,a);advance(c,b,a);
   }
  }
  scores.push_back({bad?-1e90:score,p});
 }
 stable_sort(scores.begin(),scores.end(),[](auto u,auto v){return u.first>v.first||(u.first==v.first&&u.second<v.second);});
 vector<int> out;for(auto z:scores)out.push_back(z.second);if(fault==5)reverse(out.begin(),out.end());return out;
}
bool force_root(State&s){
 bool change=true;while(change){change=false;
  for(int b=0;b<B;b++)while(s.t[b]<(int)ct[b].size()){
   int t=s.t[b],y=ct[b][t],a=t<(int)crib[b].size()?crib[b][t]:-1;
   if(a<0){if(s.q[y]<0)break;int p=0;while(p<N&&s.d[b][p]!=s.q[y])p++;if(p==N||readletter[p]<0)return false;a=readletter[p];}
   if(!bind(s,y,int(s.d[b][readsite[a]])))return false;advance(s,b,a);if(!relations(s))return false;change=true;
  }
 }return true;
}
void dfs(State s,int used=0);
struct Evaluation{double lp=0,fitness=0;int depth=0;bool full=true;};
Evaluation evaluate(State s,const vector<int>&q){
 evaluations++;Evaluation v;
 for(int b=0;b<B;b++){
  for(;s.t[b]<(int)ct[b].size();){
   int t=s.t[b],origin=q[ct[b][t]],pos=0;while(pos<N&&s.d[b][pos]!=origin)pos++;
   if(pos==N||readletter[pos]<0){v.full=false;break;}int a=readletter[pos];
   if(t<(int)crib[b].size()&&crib[b][t]>=0&&crib[b][t]!=a){v.full=false;break;}
   v.lp+=letter_logp(s,b,t,a);advance(s,b,a);
  }v.depth+=s.t[b];
 }v.fitness=6*v.depth+v.lp;return v;
}
void anneal(State root){
 if(!force_root(root))return;
 vector<int> labels,sites,q(root.q,root.q+N);for(int y=0;y<N;y++)if(q[y]<0)labels.push_back(y);for(int p=0;p<N;p++)if(root.iq[p]<0)sites.push_back(p);
 if(labels.empty()){dfs(root);return;}
 shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];
 auto current=evaluate(root,q),best=current;auto bestq=q;uniform_real_distribution<double> unit(0,1);
 while(seconds()<anneal_end){
  if(current.full){State final=root;copy(q.begin(),q.end(),final.q);fill(final.iq,final.iq+N,-1);for(int y=0;y<N;y++)final.iq[q[y]]=y;dfs(final);if(limited||stopped)return;}
  if(labels.size()<2)break;int x=labels[rng()%labels.size()],y=labels[rng()%labels.size()];if(x==y)continue;
  swap(q[x],q[y]);auto proposed=evaluate(root,q);double temperature=8*pow(.05,(evaluations%20000)/20000.0);
  if(proposed.fitness>=current.fitness||unit(rng)<exp((proposed.fitness-current.fitness)/temperature)){current=proposed;accepted++;}else swap(q[x],q[y]);
  if(current.fitness>best.fitness){best=current;bestq=q;}
  if(evaluations%100000==0){shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];current=evaluate(root,q);restarts++;}
 }
 cout<<"{\"anneal_best\":true,\"w\":["<<w[0]<<","<<w[1]<<",0,0],\"depth\":"<<best.depth<<",\"logp\":"<<best.lp<<",\"naming\":[";for(int y=0;y<N;y++)cout<<(y?",":"")<<bestq[y];cout<<"]}\n";
 // No heuristic output is a key. Only exact consumer verification can emit it.
 State final=root;copy(bestq.begin(),bestq.end(),final.q);fill(final.iq,final.iq+N,-1);for(int y=0;y<N;y++)final.iq[bestq[y]]=y;dfs(final);
}

void dfs(State s,int used){
 if(stopped||limited)return;
 nodes++;named_nodes[count_if(s.q,s.q+N,[](int p){return p>=0;})]++;if((nodes&1023)==0&&timeout())return;
 if(!relations(s))return;
 bool change=true;
 while(change){change=false;
  for(int b=0;b<B;b++)while(s.t[b]<(int)ct[b].size()){
   int y=ct[b][s.t[b]],p=s.q[y];if(p<0)break;
   int pos=0;while(pos<N&&s.d[b][pos]!=p)pos++;
   if(readletter[pos]<0)return;int a=readletter[pos];
   if(s.t[b]<(int)crib[b].size()&&crib[b][s.t[b]]>=0&&crib[b][s.t[b]]!=a)return;
   advance(s,b,a);if(!relations(s))return;change=true;
  }
 }
 if(fault==4)return; // injected unsound prune, finite controls only
 if(PRUNE_R&&!reader_bound(s))return;
 if(PRUNE_J&&!joint_bound(s))return;
 if(SUFFIX_S&&!suffix_bound(s))return;
 bool done=true;for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size())done=false;
 if(done){if(!LANG_L||phase==0||used==discrepancy||trace_mode)emit(s);return;}
 // Intersect every simultaneous frontier for each new label; choose MRV.
 bool seen[NN]={};int besty=-1,bestcount=N+1,bestocc=0;vector<int> bestsites;
 for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size()){
  int y=ct[b][s.t[b]];if(seen[y])continue;seen[y]=true;
  bool allowed[NN];fill(allowed,allowed+N,true);int occ=0;
  for(int c=0;c<B;c++)if(s.t[c]<(int)ct[c].size()&&ct[c][s.t[c]]==y){
   occ++;bool here[NN]={};
   for(int a=0;a<A;a++)if(s.t[c]>=(int)crib[c].size()||crib[c][s.t[c]]<0||crib[c][s.t[c]]==a){int p=s.d[c][readsite[a]];if(s.iq[p]<0)here[p]=true;}
   for(int p=0;p<N;p++)allowed[p]=allowed[p]&&here[p];
  }
  vector<int> sites;for(int p=0;p<N;p++)if(allowed[p])sites.push_back(p);
  if(sites.empty())return;
  if((int)sites.size()<bestcount||((int)sites.size()==bestcount&&occ>bestocc)){besty=y;bestcount=sites.size();bestocc=occ;bestsites=sites;}
 }
 if(LANG_L)bestsites=language_order(s,besty,bestsites);
 if(trace_mode){int r=0;while(r<(int)bestsites.size()&&bestsites[r]!=truthq[besty])r++;if(r==(int)bestsites.size())exit(31);
 cout<<"{\"trace\":true,\"named\":"<<count_if(s.q,s.q+N,[](int p){return p>=0;})<<",\"label\":"<<besty<<",\"rank\":"<<r+1<<",\"choices\":"<<bestsites.size()<<",\"positions\":[";for(int b=0;b<B;b++)cout<<(b?",":"")<<s.t[b];cout<<"]}\n";
 State child=s;bind(child,besty,bestsites[r]);dfs(child,used+(r>0));return;}
 for(int i=0;i<(int)bestsites.size();i++){int cost=LANG_L&&phase==1&&i>0;
 if(LANG_L&&phase==1&&used+cost>discrepancy){budget_cut=true;continue;}
 int p=bestsites[i];State child=s;if(bind(child,besty,p)){branches++;dfs(child,used+cost);}if(stopped||limited)return;}
}

void census_root(State s){
 int id=w[0]*base+w[1];
 auto dead=[&](int b,int t,int reason){root_deaths.push_back({id,b,t,reason});};
 if(fault==4){dead(0,0,7);return;}
 bool change=true;
 while(change){change=false;
  for(int b=0;b<B;b++)while(s.t[b]<(int)ct[b].size()){
   int t=s.t[b],y=ct[b][t],a=t<(int)crib[b].size()?crib[b][t]:-1;
   if(a<0){
    if(s.q[y]<0)break;
    int p=0;while(p<N&&s.d[b][p]!=s.q[y])p++;
    if(p==N||readletter[p]<0){dead(b,t,1);return;}a=readletter[p];
   }
   if(!bind(s,y,int(s.d[b][readsite[a]]))){dead(b,t,2);return;}
   advance(s,b,a);
   if(!relations(s)){dead(b,t,3);return;}change=true;
  }
 }
 // The original numeric MRV domain intersection is a necessary condition.
 // It is checked without assigning any frontier or entering a search branch.
 bool seen[NN]={};bool done=true;
 for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size()){
  done=false;int y=ct[b][s.t[b]];if(seen[y])continue;seen[y]=true;
  bool allowed[NN];fill(allowed,allowed+N,true);
  for(int c=0;c<B;c++)if(s.t[c]<(int)ct[c].size()&&ct[c][s.t[c]]==y){
   bool here[NN]={};for(int a=0;a<A;a++)if(s.t[c]>=(int)crib[c].size()||crib[c][s.t[c]]<0||crib[c][s.t[c]]==a){int p=s.d[c][readsite[a]];if(s.iq[p]<0)here[p]=true;}
   for(int p=0;p<N;p++)allowed[p]=allowed[p]&&here[p];
  }
  if(none_of(allowed,allowed+N,[](bool v){return v;})){dead(b,s.t[b],4);return;}
 }
 root_survivors.push_back(id);if(done)root_completed++;
}
void keyword(int k){
 if(stopped||limited||phase_expired)return;
 if(LANG_L&&phase==0&&seconds()>=anneal_end){phase_expired=true;return;}
 if(k<4){for(int v:dom[k]){w[k]=v;keyword(k+1);if(stopped||limited)return;}return;}
 int index=((w[0]*base+w[1])*base+w[2])*base+w[3];if(index==skip)return;
 if(timeout())return;words++;
 if(!supplied_actions.empty())for(int a=0;a<A;a++)for(int p=0;p<N;p++)pull[a][w[a%4]][p]=supplied_actions[((w[0]*base+w[1])*A+a)*N+p];
 jcache.clear();
 State s{};fill(s.q,s.q+N,-1);fill(s.iq,s.iq+N,-1);
 for(int y=0;y<N;y++)if(fixedq[y]>=0&&!bind(s,y,fixedq[y]))return;
 for(int b=0;b<B;b++)iota(s.d[b],s.d[b]+N,0);
 // All literal and unspecified form positions use the exact lazy consumer.
 // Injected reset fault exists only in the finite development fault controls.
 if(fault==1&&B>1)for(int p=0;p<N;p++)s.d[1][p]=pull[0][w[0]][p];
 #if ROOT_CENSUS1034
 census_root(s);return;
 #endif
 if(trace_mode){discrepancy=N;dfs(s);}
 else if(LANG_L&&phase==0)anneal(s);
 else if(LANG_L){for(int d=0;d<=N;d++){discrepancy=d;budget_cut=false;dfs(s);if(stopped||limited)break;completed_discrepancy=d;if(!budget_cut)break;}}
 else dfs(s);
}
int main(int argc,char**argv){
 if(argc>3)return 4;if(argc>=2){ifstream f(argv[1],ios::binary);supplied_actions=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(supplied_actions.empty())return 5;}
 cin>>N>>A>>B>>base>>cap>>limit>>mode>>fault>>skip>>relation_t;
 if(N>NN||B>BB||A>30||A<1)return 2;
 fill(readletter,readletter+N,-1);for(int a=0;a<A;a++){readsite[a]=A<=27?3*a:N*a/A;if(readsite[a]>=N)return 2;readletter[readsite[a]]=a;}
 for(int k=0;k<4;k++){int n;cin>>n;while(n--){int x;cin>>x;dom[k].push_back(x);}}
 for(int y=0;y<N;y++)cin>>fixedq[y];
 for(int b=0;b<B;b++){int n,c;cin>>n>>c;if(n>LL||c>n)return 3;while(n--){int x;cin>>x;ct[b].push_back(x);}while(c--){int x;cin>>x;crib[b].push_back(x);}}
 for(int b=0;b<B;b++)for(int c=b+1;c<B;c++){
  int n=min(ct[b].size(),ct[c].size()),t=0;while(t<n&&ct[b][t]==ct[c][t])t++;fork_at[b][c]=t;
 }
 if(supplied_actions.size()!=(size_t)A*A*A*N)return 5;
 powers[0]=1;for(int n=1;n<=5;n++){powers[n]=powers[n-1]*A;offsets[n]=n==1?0:offsets[n-1]+powers[n-1];}
 if(argc==3&&string(argv[2])!="-"){ifstream f(argv[2],ios::binary);float x;while(f.read((char*)&x,4))language.push_back(x);if(language.size()!=offsets[5]+powers[5])return 10;}
 int ne=0,nd=0;if(cin>>ne){for(int i=0;i<ne;i++){FieldRelation e;cin>>e.b>>e.t>>e.c>>e.u>>e.n;ties.push_back(e);}cin>>nd;for(int i=0;i<nd;i++){FieldRelation e;cin>>e.b>>e.t>>e.c>>e.u>>e.n;unequal_fields.push_back(e);}}
 if(fault==6){trace_mode=1;for(int y=0;y<N;y++)cin>>truthq[y];fault=0;}
 started=chrono::steady_clock::now();
 if(LANG_L&&!trace_mode){phase=0;anneal_end=cap/5;keyword(0);phase=1;phase_expired=false;}
 if(!limited&&!stopped)keyword(0);
 cout<<"{\"root_census\":true,\"language_evaluations\":0,\"root_completed\":"<<root_completed<<",\"survivor_ids\":[";
 for(int i=0;i<(int)root_survivors.size();i++)cout<<(i?",":"")<<root_survivors[i];
 cout<<"],\"first_contradictions\":[";
 for(int i=0;i<(int)root_deaths.size();i++){cout<<(i?",":"")<<"[";for(int j=0;j<4;j++)cout<<(j?",":"")<<root_deaths[i][j];cout<<"]";}
 cout<<"],\"summary\":true,\"words\":"<<words<<",\"nodes\":"<<nodes<<",\"branches\":"<<branches<<",\"prefix_rejected\":"<<prefixreject<<",\"hits\":"<<hits<<",\"legal_keywords\":"<<legalwords.size()<<",\"exhaustive\":"<<(!stopped&&!limited?"true":"false")<<",\"status\":\""<<(stopped?"UNKNOWN":limited?"WITNESS_LIMIT":hits?"EXHAUSTIVE":"EMPTY")<<"\",\"seconds\":"<<seconds()<<",\"relation_checks\":"<<relation_checks<<",\"relation_rejects\":"<<relation_rejects<<",\"reader_checks\":"<<rchecks<<",\"reader_prunes\":"<<rprunes<<",\"joint_checks\":"<<jchecks<<",\"joint_prunes\":"<<jprunes<<",\"joint_states\":"<<jstates<<",\"joint_unknown\":"<<junknown<<",\"joint_reuses\":"<<jreuses<<",\"joint_stored\":"<<jstored<<",\"suffix_checks\":"<<suffix_checks<<",\"suffix_prunes\":"<<suffix_prunes<<",\"suffix_steps\":"<<suffix_steps<<",\"suffix_unknown\":"<<suffix_unknown<<",\"evaluations\":"<<evaluations<<",\"completed_discrepancy\":"<<completed_discrepancy<<",\"active_discrepancy\":"<<discrepancy<<",\"field_checks\":"<<field_checks<<",\"field_rejects\":"<<field_rejects<<",\"nodes_by_named\":[";for(int i=0;i<=N;i++)cout<<(i?",":"")<<named_nodes[i];cout<<"]}\n";
}
