// Independent finite card-puzzle decoder: lossless depth-first constraint
// search, with iterative discrepancy limits. No beam or state ranking/pruning.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <memory>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Bits=__uint128_t;
constexpr int G=83,Z=27,M=9,C=1100,W=64;
Bits ALL=(Bits(1)<<G)-1;
int pop(Bits x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
int first(Bits x){uint64_t lo=(uint64_t)x;return lo?__builtin_ctzll(lo):64+__builtin_ctzll((uint64_t)(x>>64));}
struct Window{int b,s,c,t,n;};
int nc,len[M],cl[M][150],ct[M][150],site[Z],act[Z][G],ivact[Z][G];
int occ[C],supplied[C],fixedkey[G],roundmode=0;
vector<Window>windows;
double lm[28*28*27];
double capsec;bool stopatfirst=false,enumerateall=false;
chrono::steady_clock::time_point started;
uint64_t nodes=0,conflicts=0,leaves=0,checks=0,matchingcalls=0;
int maxcells=0,maxdiscrepancy=0;bool timedout=false;
double bestscore=-numeric_limits<double>::infinity();double best_found_seconds=-1;

struct State{
 array<Bits,G>dom;
 array<uint8_t,C>val;
 array<int,M>pos;
 array<array<uint8_t,G>,M>p;
 array<array<uint8_t,G>,W*2>entry;
 array<bool,W*2>captured;
 array<array<uint8_t,G>,W>transport;
 array<bool,W>active;
 array<uint8_t,G>bridge;
 bool hasbridge=false;
 int processed=0;
};
unique_ptr<State>best;unique_ptr<State>deepest;int deepest_cells=-1;

bool deadline(){
 ++checks;
 if(chrono::duration<double>(chrono::steady_clock::now()-started).count()>=capsec)timedout=true;
 return timedout;
}
bool augment(int g,const State&s,array<int,G>&owner,array<bool,G>&seen){
 Bits d=s.dom[g];
 while(d){int x=first(d);d&=d-1;if(seen[x])continue;seen[x]=true;
  if(owner[x]<0||augment(owner[x],s,owner,seen)){owner[x]=g;return true;}}
 return false;
}
bool hall(const State&s){
 ++matchingcalls;array<int,G>owner,order;owner.fill(-1);iota(order.begin(),order.end(),0);
 sort(order.begin(),order.end(),[&](int a,int b){return pop(s.dom[a])<pop(s.dom[b]);});
 for(int g:order){array<bool,G>seen{};if(!augment(g,s,owner,seen))return false;}
 return true;
}
Bits image(Bits d,const array<uint8_t,G>&t){
 Bits r=0;while(d){int x=first(d);d&=d-1;r|=Bits(1)<<t[x];}return r;
}
bool capture(State&s,int b,int pos){
 if((b==5&&pos==54)||(b==7&&pos==58)){
  if(s.hasbridge){if(s.bridge!=s.p[b])return false;}
  else{s.bridge=s.p[b];s.hasbridge=true;}
 }
 for(int j=0;j<(int)windows.size();j++){
  auto w=windows[j];
  if(b==w.b&&pos==w.s){s.entry[2*j]=s.p[b];s.captured[2*j]=true;}
  if(b==w.c&&pos==w.t){s.entry[2*j+1]=s.p[b];s.captured[2*j+1]=true;}
  if(!s.active[j]&&s.captured[2*j]&&s.captured[2*j+1]){
   for(int x=0;x<G;x++)s.transport[j][s.entry[2*j][x]]=s.entry[2*j+1][x];
   s.active[j]=true;
  }
 }
 return true;
}
Bits letters(const State&s,int b){
 int k=cl[b][s.pos[b]],g=ct[b][s.pos[b]];Bits r=0;
 if(s.val[k]<Z){int z=s.val[k];if(s.dom[g]&(Bits(1)<<s.p[b][site[z]]))r=Bits(1)<<z;}
 else for(int z=0;z<Z;z++)if(s.dom[g]&(Bits(1)<<s.p[b][site[z]]))r|=Bits(1)<<z;
 // Task1246 one change: exact next-output support for each candidate.
 // The second letter remains existential. Equal source classes reuse z;
 // naming injectivity must hold for the two observed glyphs.
 if(s.pos[b]+1<len[b]){
  int k2=cl[b][s.pos[b]+1],g2=ct[b][s.pos[b]+1];Bits keep=0,d=r;
  while(d){int z=first(d);d&=d-1;int x=s.p[b][site[z]];
   for(int w=0;w<Z;w++){
    if((s.val[k2]<Z&&w!=s.val[k2])||(k2==k&&w!=z))continue;
    int y=s.p[b][act[z][site[w]]];
    if((s.dom[g2]&(Bits(1)<<y))&&((g==g2)==(x==y))){keep|=Bits(1)<<z;break;}
   }
  }r=keep;
 }
 return r;
}
bool advance(State&s,int b,int z){
 int pos=s.pos[b],k=cl[b][pos],g=ct[b][pos];
 int x=s.p[b][site[z]];
 if(!(s.dom[g]&(Bits(1)<<x)))return false;
 if(s.val[k]<Z&&s.val[k]!=z)return false;
 s.val[k]=z;s.dom[g]=Bits(1)<<x;
 auto old=s.p[b];for(int j=0;j<G;j++)s.p[b][j]=old[act[z][j]];
 ++s.pos[b];++s.processed;maxcells=max(maxcells,s.processed);
 return true;
}
bool propagate(State&s,int depth){
 bool changed=true;
 while(changed){
  if(deadline())return false;
  changed=false;Bits singles=0;
  for(int g=0;g<G;g++){
   if(!s.dom[g])return false;
   if(pop(s.dom[g])==1){if(singles&s.dom[g])return false;singles|=s.dom[g];}
  }
  for(int g=0;g<G;g++)if(pop(s.dom[g])>1){Bits n=s.dom[g]&~singles;if(!n)return false;if(n!=s.dom[g]){s.dom[g]=n;changed=true;}}
  // Identical-domain Hall sets are a sound inexpensive all-different filter.
  for(int g=0;g<G;g++)if(pop(s.dom[g])>1&&pop(s.dom[g])<10){
   int count=0;for(int h=0;h<G;h++)count+=s.dom[g]==s.dom[h];int size=pop(s.dom[g]);
   if(count>size)return false;
   if(count==size)for(int h=0;h<G;h++)if(s.dom[h]!=s.dom[g]){Bits n=s.dom[h]&~s.dom[g];if(!n)return false;if(n!=s.dom[h]){s.dom[h]=n;changed=true;}}
  }
  for(int b=0;b<M;b++)if(s.pos[b]<len[b]&&!capture(s,b,s.pos[b]))return false;
  for(int j=0;j<(int)windows.size();j++)if(s.active[j]){
   const auto&w=windows[j];const auto&t=s.transport[j];
   for(int off=0;off<w.n;off++){
    int g=ct[w.b][w.s+off],h=ct[w.c][w.t+off];
    // Bidirectional generalized arc consistency for a permutation relation.
    Bits src=0,tgt=0,d=s.dom[g];
    while(d){int x=first(d);d&=d-1;if(s.dom[h]&(Bits(1)<<t[x])){src|=Bits(1)<<x;tgt|=Bits(1)<<t[x];}}
    if(!src||!tgt)return false;
    // Self-relations must be fixed points, rather than two independent domains.
    if(g==h){Bits both=0,d2=src;while(d2){int x=first(d2);d2&=d2-1;if(t[x]==x)both|=Bits(1)<<x;}src=tgt=both;if(!both)return false;}
    if(src!=s.dom[g]){s.dom[g]=src;changed=true;}
    if(tgt!=s.dom[h]){s.dom[h]=tgt;changed=true;}
   }
  }
  array<Bits,C>allowed;allowed.fill((Bits(1)<<Z)-1);
  for(int b=0;b<M;b++)if(s.pos[b]<len[b]){
   int k=cl[b][s.pos[b]],g=ct[b][s.pos[b]];Bits a=letters(s,b);
   if(!a)return false;allowed[k]&=a;
   Bits positions=0,d=a;while(d){int z=first(d);d&=d-1;positions|=Bits(1)<<s.p[b][site[z]];}
   Bits n=s.dom[g]&positions;if(!n)return false;if(n!=s.dom[g]){s.dom[g]=n;changed=true;}
  }
  for(int b=0;b<M;b++)if(s.pos[b]<len[b]){
   int k=cl[b][s.pos[b]];Bits a=allowed[k];if(!a)return false;
   if(pop(a)==1){if(!advance(s,b,first(a)))return false;changed=true;}
  }
 }
 if(depth%8==0&&!hall(s))return false;
 return true;
}
double scoreletter(const State&s,int b,int z){
 int pos=s.pos[b],a=27,c=27;
 if(pos>=2)a=s.val[cl[b][pos-2]];
 if(pos>=1)c=s.val[cl[b][pos-1]];
 return lm[(a*28+c)*27+z];
}
double totalscore(const State&s){
 double score=0;
 for(int b=0;b<M;b++)for(int t=0;t<len[b];t++){
  int a=t>=2?s.val[cl[b][t-2]]:27,c=t>=1?s.val[cl[b][t-1]]:27,z=s.val[cl[b][t]];
  score+=lm[(a*28+c)*27+z];
 }
 return score;
}
bool fullverify(const State&s){
 // Recheck every chronological cell, every class, all-different naming and
 // the complete bridge; unfinished naming positions are completed by matching.
 if(!hall(s))return false;
 for(int b=0;b<M;b++){
  array<uint8_t,G>p;iota(p.begin(),p.end(),0);
  for(int t=0;t<len[b];t++){
   int z=s.val[cl[b][t]],g=ct[b][t];if(z>=Z||s.dom[g]!=(Bits(1)<<p[site[z]]))return false;
   auto old=p;for(int x=0;x<G;x++)p[x]=old[act[z][x]];
  }
 }
 return true;
}
// Returns whether this subtree was fully explored within this discrepancy
// limit. A limit cut is never reported UNSAT. Every legal branch is retained.
bool dfs(State&s,int depth,int allowance){
 ++nodes;if(!propagate(s,depth)){++conflicts;return !timedout;}
 if(s.processed>deepest_cells){deepest_cells=s.processed;deepest=make_unique<State>(s);}
 int total=0;for(int b=0;b<M;b++)total+=len[b];
 if(s.processed==total){
  if(!fullverify(s)){++conflicts;return true;}
  ++leaves;double score=totalscore(s);
  if(score>bestscore){best_found_seconds=chrono::duration<double>(chrono::steady_clock::now()-started).count();if(best_found_seconds>capsec){timedout=true;return false;}bestscore=score;best=make_unique<State>(s);}
  return true;
 }
 int chosen=-1,bestn=99,bestocc=-1;Bits options=0;
 for(int b=0;b<M;b++)if(s.pos[b]<len[b]){
  Bits a=letters(s,b);int count=pop(a),k=cl[b][s.pos[b]];
  if(count<bestn||(count==bestn&&occ[k]>bestocc)){chosen=b;bestn=count;bestocc=occ[k];options=a;}
 }
 vector<pair<double,int>>order;while(options){int z=first(options);options&=options-1;order.push_back({scoreletter(s,chosen,z),z});}
 sort(order.begin(),order.end(),[](auto a,auto b){if(a.first!=b.first)return a.first>b.first;return a.second<b.second;});
 bool complete=true;
 for(int rank=0;rank<(int)order.size();rank++){
  if(rank>allowance){complete=false;continue;}
  if(deadline())return false;
  auto child=make_unique<State>(s);
  if(advance(*child,chosen,order[rank].second))complete=dfs(*child,depth+1,allowance-rank)&&complete;
  else ++conflicts;
  if((stopatfirst&&best)||timedout)return false;
 }
 return complete;
}
int main(int argc,char**argv){
 started=chrono::steady_clock::now();
 if(argc!=3){cerr<<"input output\n";return 2;}
 ifstream f(argv[1]);int magic,nw,known,mode,firstsat;
 f>>magic>>nc>>capsec>>nw>>known>>mode>>firstsat;
 if(magic!=1242||nc>C||nw>W)return 2;
 roundmode=mode;stopatfirst=firstsat;
 for(int b=0;b<M;b++)f>>len[b];
 for(int z=0;z<Z;z++){f>>site[z];for(int x=0;x<G;x++){f>>act[z][x];ivact[z][act[z][x]]=x;}}
 for(int k=0;k<nc;k++)f>>supplied[k];
 for(int b=0;b<M;b++)for(int t=0;t<len[b];t++){f>>cl[b][t];++occ[cl[b][t]];}
 for(int b=0;b<M;b++)for(int t=0;t<len[b];t++)f>>ct[b][t];
 for(int j=0;j<nw;j++){Window w;f>>w.b>>w.s>>w.c>>w.t>>w.n;windows.push_back(w);}
 if(known)for(int x=0;x<G;x++)f>>fixedkey[x];
 for(double&v:lm)f>>v;
 if(!f){cerr<<"truncated input\n";return 3;}
 auto initial=make_unique<State>();initial->dom.fill(ALL);initial->val.fill(255);initial->pos.fill(0);initial->captured.fill(false);initial->active.fill(false);
 for(int b=0;b<M;b++)iota(initial->p[b].begin(),initial->p[b].end(),0);
 for(int k=0;k<nc;k++)if(supplied[k]>=0)initial->val[k]=supplied[k];
 if(known)for(int x=0;x<G;x++)if(fixedkey[x]>=0)initial->dom[fixedkey[x]]=Bits(1)<<x;
 bool exhausted=false;
 for(int discrepancy=0;discrepancy<=26*nc;discrepancy++){
  maxdiscrepancy=discrepancy;auto s=make_unique<State>(*initial);
  exhausted=dfs(*s,0,discrepancy);
  if(exhausted||timedout||(stopatfirst&&best))break;
 }
 double seconds=chrono::duration<double>(chrono::steady_clock::now()-started).count();
 ofstream o(argv[2]);
 o<<"{\"status\":\""<<(best?"SAT":exhausted?"UNSAT":"CAPPED")<<"\",\"seconds\":"<<seconds<<",\"nodes\":"<<nodes<<",\"conflicts\":"<<conflicts<<",\"leaves\":"<<leaves<<",\"max_cells\":"<<maxcells<<",\"discrepancy\":"<<maxdiscrepancy<<",\"matching_calls\":"<<matchingcalls<<",\"complete_search\":"<<(exhausted?"true":"false");
 if(best){
  o<<",\"best_found_seconds\":"<<best_found_seconds<<",\"score\":"<<bestscore<<",\"class_values\":[";for(int k=0;k<nc;k++){if(k)o<<',';o<<(int)best->val[k];}o<<"],\"key\":[";
  // Exact matching completes unobserved naming sites without changing text.
  array<int,G>owner;owner.fill(-1);for(int g=0;g<G;g++){array<bool,G>seen{};if(!augment(g,*best,owner,seen))return 5;}
  for(int x=0;x<G;x++){if(x)o<<',';o<<owner[x];}o<<']';
 }
 o<<"}\n";
 if(deepest){ofstream p(string(argv[2])+".partial");for(int b=0;b<M;b++)p<<deepest->pos[b]<<' ';p<<'\n';for(int k=0;k<nc;k++)p<<int(deepest->val[k])<<' ';p<<'\n';}
 return 0;
}
