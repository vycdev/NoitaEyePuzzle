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
