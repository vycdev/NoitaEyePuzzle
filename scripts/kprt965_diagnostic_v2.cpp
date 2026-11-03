// Independent known-plaintext I_ARC solver. No historical solver code/imports.
// Arc consistency on card-position paths, reciprocal action domains, an exact
// cycle-bank dynamic program, and a perfect-matching label feasibility test.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <numeric>
#include <queue>
#include <random>
#include <set>
#include <vector>
using namespace std;
using Mask=__uint128_t;
const int N=83,A=27;
const Mask ALL=(Mask(1)<<83)-1;
Mask bit(int p){return Mask(1)<<p;}
int pop(Mask v){return __builtin_popcountll((uint64_t)v)+__builtin_popcountll((uint64_t)(v>>64));}
int first(Mask v){return (uint64_t)v?__builtin_ctzll((uint64_t)v):64+__builtin_ctzll((uint64_t)(v>>64));}
Mask down(Mask v){return (v>>1)|((v&1)<<82);}
Mask up(Mask v){return ((v<<1)&ALL)|(v>>82);}
struct DSU{vector<int> p;int add(){int x=p.size();p.push_back(x);return x;}
 int root(int x){return p[x]==x?x:p[x]=root(p[x]);}
 void join(int a,int b){a=root(a);b=root(b);if(a!=b)p[max(a,b)]=min(a,b);}};
struct Edge{int u,v,a;};
struct Change{int id;Mask old;};
struct Solver{
 double cap;uint32_t seed;chrono::steady_clock::time_point start;
 vector<vector<int>> pt,ct;vector<int> fixedI,fixedB,fixedM;
 vector<Edge> edges;vector<vector<int>> adj;array<vector<int>,27> byletter;
 vector<Mask> dom;vector<Change> trail;vector<int> q;vector<char> queued;
 int head=0,V,MO,RX,RY,bankTask,matchTask,origin=0;
 array<int,27>B;array<int,83>I;array<int,83> labelAt;array<array<int,83>,27> answerM;
 array<int,27> answerB;array<int,83> answerD;Mask xp=ALL,yp=ALL;
 uint64_t nodes=0,edgeCalls=0,bankCalls=0,actionCalls=0,matchCalls=0,cuts=0,conflicts=0,leaves=0;
 int cubes=0,cubesCapped=0;bool timedout=false,solved=false,cubeTimedout=false,hardStop=false;
 double nextProgress=30,cubeDeadline=1e100,nextStopCheck=0;string stopfile;
 double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
 bool clockok(){
   double t=elapsed();
   if(t>=nextStopCheck){nextStopCheck=t+1;ifstream stop(stopfile);if(stop.good())hardStop=true;}
   if(t>=cap||hardStop){hardStop=true;timedout=cubeTimedout=true;return false;}
   if(t>=cubeDeadline){timedout=cubeTimedout=true;return false;}return true;
 }
 int mid(int a,int p){return MO+a*83+p;}
 void enqueue(int x){if(!queued[x]){queued[x]=1;q.push_back(x);}}
 bool narrow(int id,Mask mask){
   Mask v=dom[id]&mask;if(!v)return false;if(v==dom[id])return true;
   trail.push_back({id,dom[id]});cuts+=pop(dom[id])-pop(v);dom[id]=v;
   if(id<V){for(int e:adj[id])enqueue(e);
     for(int j=0;j<27;j++)if(B[j]==id){enqueue(bankTask);break;}
     for(int c=0;c<83;c++)if(I[c]==id){enqueue(matchTask);break;}
   }else if(id<MO+27*83){int a=(id-MO)/83;enqueue(edges.size()+a);enqueue(bankTask);
     for(int e:byletter[a])enqueue(e);
   }else enqueue(bankTask);
   return true;
 }
 void undo(size_t n){while(trail.size()>n){auto t=trail.back();trail.pop_back();dom[t.id]=t.old;}
   q.clear();head=0;fill(queued.begin(),queued.end(),0);xp=yp=ALL;
   // Role masks are recomputed before any subsequent action propagation.
   enqueue(bankTask);
 }
 Mask image(int a,Mask s){if(a<0)return s;
   Mask out=0;while(s){int p=first(s);s&=s-1;out|=dom[mid(a,p)];if(out==ALL)break;}return out;
 }
 bool edge(int e){
   edgeCalls++;auto z=edges[e];Mask src=down(dom[z.u]),dst=dom[z.v];
   if(!narrow(z.v,image(z.a,src)))return false;
   if(!narrow(z.u,up(image(z.a,dom[z.v]))))return false;
   if(z.a>=0){src=down(dom[z.u]);dst=dom[z.v];
     if(pop(src)==1&&!narrow(mid(z.a,first(src)),dst))return false;
     if(pop(dst)==1&&!narrow(mid(z.a,first(dst)),src))return false;
   }
   return true;
 }
 // Exactly enumerate independent cyclic banks compatible with current sorted
 // reader domains and forced X/Y roles. Forward/backward DP retains every
 // supported reader value; it also exports possible X and Y sites.
 bool bank(){
   bankCalls++;array<Mask,27> bd,support{};
   for(int k=0;k<27;k++)bd[k]=dom[B[(k-origin+27)%27]];
   Mask rx=dom[RX],ry=dom[RY],xx=0,yy=0;bool any=false;
   for(int fst=0;fst<2;fst++){
     bool f[84][28][2]={},g[84][28][2]={};f[0][0][0]=1;
     auto skip=[&](int p,int k){return !(rx&bit(p))&&(!(ry&bit(p))||p-k<13);};
     auto take=[&](int p,int k,int prev){return k<27&&!prev&&(bd[k]&bit(p))&&!(ry&bit(p))&&(!(rx&bit(p))||k<14);};
     for(int p=0;p<83;p++)for(int k=0;k<=27;k++)for(int pr=0;pr<2;pr++)if(f[p][k][pr]){
       if((p||!fst)&&skip(p,k))f[p+1][k][0]=1;
       if((p||fst)&&take(p,k,pr))f[p+1][k+1][1]=1;
     }
     for(int pr=0;pr<2;pr++)g[83][27][pr]=!(pr&&fst);
     for(int p=82;p>=0;p--)for(int k=0;k<=27;k++)for(int pr=0;pr<2;pr++){
       g[p][k][pr]=((p||!fst)&&skip(p,k)&&g[p+1][k][0])||
         ((p||fst)&&take(p,k,pr)&&g[p+1][k+1][1]);
     }
     if(!g[0][0][0])continue;any=true;
     for(int p=0;p<83;p++)for(int k=0;k<=27;k++)for(int pr=0;pr<2;pr++)if(f[p][k][pr]){
       if((p||!fst)&&skip(p,k)&&g[p+1][k][0]&&p-k<13)yy|=bit(p);
       if((p||fst)&&take(p,k,pr)&&g[p+1][k+1][1]){support[k]|=bit(p);if(k<14)xx|=bit(p);}
     }
   }
   if(!any)return false;
   for(int k=0;k<27;k++)if(!narrow(B[(k-origin+27)%27],support[k]))return false;
   bool changed=xx!=xp||yy!=yp;xp=xx;yp=yy;
   if(changed)for(int a=0;a<27;a++)enqueue(edges.size()+a);
   Mask needX=rx,needY=ry;
   for(int a=0;a<27;a++)for(int p=0;p<83;p++){
     Mask d=dom[mid(a,p)];if(pop(d)!=1||d==bit(p))continue;int r=first(d);
     bool x=(xp&bit(p))&&(xp&bit(r)),y=(yp&bit(p))&&(yp&bit(r));
     if(!x&&!y)return false;
     if(x&&!y)needX|=bit(p)|bit(r);if(y&&!x)needY|=bit(p)|bit(r);
   }
   if(needX&needY)return false;
   // These two domains store monotonically growing required-role masks as
   // complements, so every modification uses the same trailed intersection.
   if(needX!=rx){trail.push_back({RX,dom[RX]});dom[RX]=needX;enqueue(bankTask);}
   if(needY!=ry){trail.push_back({RY,dom[RY]});dom[RY]=needY;enqueue(bankTask);}
   return true;
 }
 bool countside(int a,Mask side,int required){
   int forced=0,possible=0;Mask s=side;
   while(s){int p=first(s);s&=s-1;Mask d=dom[mid(a,p)];forced+=!(d&bit(p));possible+=bool(d&~bit(p));}
   if(forced>required||possible<required)return false;
   s=side;while(s){int p=first(s);s&=s-1;Mask d=dom[mid(a,p)];
     if(forced==required&&(d&bit(p))&&!narrow(mid(a,p),bit(p)))return false;
     if(possible==required&&(d&~bit(p))&&!narrow(mid(a,p),~bit(p)))return false;
   }return true;
 }
 bool action(int a){
   actionCalls++;
   for(int p=0;p<83;p++){
     Mask permitted=bit(p);if(xp&bit(p))permitted|=xp;if(yp&bit(p))permitted|=yp;
     Mask d=dom[mid(a,p)]&permitted,keep=0;
     while(d){int r=first(d);d&=d-1;if(dom[mid(a,r)]&bit(p))keep|=bit(r);}
     if(!narrow(mid(a,p),keep))return false;
     if(pop(dom[mid(a,p)])==1){int r=first(dom[mid(a,p)]);if(!narrow(mid(a,r),bit(p)))return false;}
   }
   if(!countside(a,ALL,12))return false;
   if(pop(xp)==14&&pop(yp)==13){if(!countside(a,xp,6)||!countside(a,yp,6))return false;}
   return true;
 }
 bool labelmatching(bool save=false){
   matchCalls++;array<int,83> at;at.fill(-1);
   function<bool(int,Mask&)> aug=[&](int c,Mask&seen){Mask s=dom[I[c]]&~seen;
     while(s){int p=first(s);s&=s-1;seen|=bit(p);if(at[p]<0||aug(at[p],seen)){at[p]=c;return true;}}return false;};
   for(int c=0;c<83;c++){Mask seen=0;if(!aug(c,seen))return false;}
   if(save)labelAt=at;
   // Singleton reservation is cheap and sound; the matching above detects
   // every Hall infeasibility, without claiming full Hall edge filtering.
   Mask singles=0;
   for(int c=0;c<83;c++)if(pop(dom[I[c]])==1){if(singles&dom[I[c]])return false;singles|=dom[I[c]];}
   for(int c=0;c<83;c++)if(pop(dom[I[c]])>1&&!narrow(I[c],~singles))return false;
   return true;
 }
 bool propagate(){
   while(head<(int)q.size()){
     if((head&255)==0&&!clockok())return false;
     int task=q[head++];queued[task]=0;bool ok;
     if(task<(int)edges.size())ok=edge(task);
     else if(task<bankTask)ok=action(task-edges.size());
     else if(task==bankTask)ok=bank();else ok=labelmatching();
     if(!ok){conflicts++;return false;}
   }q.clear();head=0;return true;
 }
 bool completeaction(int a,Mask side,int pairs,array<int,83>&out){
   if(!side)return pairs==0;
   if(pop(side)<2*pairs||pairs<0)return false;
   int p=first(side);Mask rest=side&~bit(p);
   if(dom[mid(a,p)]&bit(p)){out[p]=p;if(completeaction(a,rest,pairs,out))return true;}
   Mask options=rest&dom[mid(a,p)];while(options){int r=first(options);options&=options-1;
     if(!(dom[mid(a,r)]&bit(p)))continue;out[p]=r;out[r]=p;
     if(completeaction(a,rest&~bit(r),pairs-1,out))return true;
   }return false;
 }
 bool witness(){
   leaves++;if(!labelmatching(true))return false;
   for(int j=0;j<27;j++)answerB[j]=first(dom[B[j]]);
   for(int p=0;p<83;p++)answerD[p]=labelAt[p];
   for(int a=0;a<27;a++){
     iota(answerM[a].begin(),answerM[a].end(),0);
     if(!completeaction(a,xp,3,answerM[a])||!completeaction(a,yp,3,answerM[a]))return false;
   }
   // Fresh physical permutation replay, not domain feasibility alone.
   for(int b=0;b<(int)pt.size();b++){
     auto deck=answerD;
     for(int t=0;t<(int)pt[b].size();t++){
       int j=pt[b][t];for(int u=max(0,t-3);u<t;u++)j+=pt[b][u]+1;j%=27;
       if(deck[answerB[j]]!=ct[b][t])return false;
       array<int,83> next;for(int p=0;p<83;p++)next[p]=deck[(p+1)%83];
       if(t>=3){auto old=next;for(int p=0;p<83;p++)next[p]=old[answerM[pt[b][t-3]][p]];}
       deck=next;
     }
   }return true;
 }
 bool dfs(int depth=0){
   nodes++;if(!clockok())return false;
   if(elapsed()>nextProgress){cerr<<"progress seconds="<<elapsed()<<" nodes="<<nodes<<" cuts="<<cuts<<" cubes="<<cubes<<" depth="<<depth<<"\n";nextProgress+=30;}
   if(!propagate())return false;
   int choice=-1,best=1000000;
   // Prefer mappings actually queried by a constrained card path. A branch
   // assigns a shared action image, immediately affecting every occurrence.
   vector<int> uses(27*83,0);
   for(auto e:edges)if(e.a>=0){
     Mask s=down(dom[e.u]),d=dom[e.v];
     if(pop(s)==1)uses[e.a*83+first(s)]++;
     if(pop(d)==1)uses[e.a*83+first(d)]++;
   }
   for(int a=0;a<27;a++)for(int p=0;p<83;p++)if(uses[a*83+p]){
     int n=pop(dom[mid(a,p)]);if(n>1){int score=n*100-min(uses[a*83+p],99);
       if(score<best){best=score;choice=mid(a,p);}}
   }
   for(int j=0;j<27;j++){int n=pop(dom[B[j]]);int score=n*100;
     if(n>1&&score<best){best=score;choice=B[j];}}
   // Unobserved labels need no arbitrary guesses: matching completion below.
   if(choice<0)return witness();
   Mask options=dom[choice];vector<int> order;
   if(choice>=MO&&choice<MO+27*83){int p=(choice-MO)%83;if(options&bit(p)){order.push_back(p);options&=~bit(p);}}
   while(options){int p=first(options);options&=options-1;order.push_back(p);}
   for(int p:order){size_t mark=trail.size();if(narrow(choice,bit(p))&&dfs(depth+1))return true;undo(mark);if(cubeTimedout)return false;}
   return false;
 }
 void build(){
   DSU ds;for(int i=0;i<110;i++)ds.add();vector<Edge> raw;
   for(int b=0;b<(int)pt.size();b++){
     array<int,83> last;last.fill(-1);for(int t=0;t<(int)ct[b].size();t++)last[ct[b][t]]=t;
     for(int c=0;c<83;c++)if(last[c]>=0){
       int prev=27+c;
       for(int t=0;t<=last[c];t++){
         int cur=t?ds.add():prev;
         if(t)raw.push_back({prev,cur,t-1>=3?pt[b][t-4]:-1});
         if(ct[b][t]==c){int j=pt[b][t];for(int u=max(0,t-3);u<t;u++)j+=pt[b][u]+1;ds.join(cur,j%27);}
         prev=cur;
       }
     }
   }
   vector<int> idx(ds.p.size(),-1);V=0;
   for(int i=0;i<(int)idx.size();i++)if(ds.root(i)==i)idx[i]=V++;
   for(int i=0;i<(int)idx.size();i++)idx[i]=idx[ds.root(i)];
   for(int j=0;j<27;j++)B[j]=idx[j];for(int c=0;c<83;c++)I[c]=idx[27+c];
   set<array<int,3>> seen;
   for(auto e:raw)if(seen.insert({idx[e.u],idx[e.v],e.a}).second)edges.push_back({idx[e.u],idx[e.v],e.a});
   adj.resize(V);for(int e=0;e<(int)edges.size();e++){auto z=edges[e];adj[z.u].push_back(e);adj[z.v].push_back(e);if(z.a>=0)byletter[z.a].push_back(e);}
   MO=V;RX=MO+27*83;RY=RX+1;bankTask=edges.size()+27;matchTask=bankTask+1;
   queued.resize(matchTask+1);
 }
 void run(){
   start=chrono::steady_clock::now();build();
   vector<int> origins(27);iota(origins.begin(),origins.end(),0);mt19937 rng(seed);shuffle(origins.begin(),origins.end(),rng);
   for(int o:origins){
     cubeTimedout=false;cubeDeadline=cap;if(!clockok())break;
     // Equal share of the remaining call budget for every remaining disjoint
     // origin cube. Fast refutations donate their unused time to later cubes.
     cubeDeadline=min(cap,elapsed()+(cap-elapsed())/(27-cubes));origin=o;cubes++;
     dom.assign(RY+1,ALL);dom[RX]=dom[RY]=0;trail.clear();q.clear();head=0;fill(queued.begin(),queued.end(),0);xp=yp=ALL;
     bool ok=true;
     for(int rank=0;rank<27;rank++){
       Mask d=0;for(int p=2*rank;p<=82-2*(26-rank);p++)d|=bit(p);
       int j=(rank-origin+27)%27;if(fixedB[j]>=0)d&=bit(fixedB[j]);ok=ok&&narrow(B[j],d);
     }
     for(int c=0;c<83;c++)if(fixedI[c]>=0)ok=ok&&narrow(I[c],bit(fixedI[c]));
     for(int a=0;a<27;a++)for(int p=0;p<83;p++){
       Mask d=bit(p);if(p<=56)for(int r=0;r<=56;r++)d|=bit(r);
       if(fixedM[a*83+p]>=0)d&=bit(fixedM[a*83+p]);ok=ok&&narrow(mid(a,p),d);
     }
     enqueue(bankTask);enqueue(matchTask);for(int a=0;a<27;a++)enqueue(edges.size()+a);for(int e=0;e<(int)edges.size();e++)enqueue(e);
     if(ok&&dfs()){solved=true;break;}
     if(cubeTimedout)cubesCapped++;if(hardStop)break;
   }
 }
 void output(string path){ofstream f(path);f<<"{\"status\":\""<<(solved?"SOLVED":timedout?"UNKNOWN_CAP":"UNSAT")<<"\",\"seconds\":"<<elapsed()
   <<",\"nodes\":"<<nodes<<",\"edge_calls\":"<<edgeCalls<<",\"bank_calls\":"<<bankCalls<<",\"action_calls\":"<<actionCalls
   <<",\"matching_calls\":"<<matchCalls<<",\"cuts\":"<<cuts<<",\"conflicts\":"<<conflicts<<",\"leaves\":"<<leaves
   <<",\"origin_cubes_started\":"<<cubes<<",\"origin_cubes_capped\":"<<cubesCapped<<",\"graph_nodes\":"<<V<<",\"graph_edges\":"<<edges.size();
   if(solved){f<<",\"key\":{\"read\":[";for(int j=0;j<27;j++)f<<(j?",":"")<<answerB[j];
     f<<"],\"D\":[";for(int p=0;p<83;p++)f<<(p?",":"")<<answerD[p];f<<"],\"swaps\":[";
     vector<int> sortedB(answerB.begin(),answerB.end());sort(sortedB.begin(),sortedB.end());Mask x=0,y=0;
     for(int i=0;i<14;i++)x|=bit(sortedB[i]);for(int p=0;pop(y)<13;p++)if(!binary_search(sortedB.begin(),sortedB.end(),p))y|=bit(p);
     for(int a=0;a<27;a++){f<<(a?",[":"[");int pairs=0;for(Mask side:{x,y})for(int p=0;p<83;p++)if((side&bit(p))&&answerM[a][p]>p){f<<(pairs++?",":"")<<"["<<p<<","<<answerM[a][p]<<"]";}f<<"]";}f<<"]}";
   }f<<"}\n";
 }
};
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);Solver s;int nb;in>>s.cap>>s.seed>>nb;
 s.pt.resize(nb);s.ct.resize(nb);s.fixedI.resize(83);s.fixedB.resize(27);s.fixedM.resize(27*83);
 for(int&v:s.fixedI)in>>v;for(int&v:s.fixedB)in>>v;for(int&v:s.fixedM)in>>v;
 for(int b=0;b<nb;b++){int n;in>>n;s.pt[b].resize(n);s.ct[b].resize(n);for(int&v:s.pt[b])in>>v;for(int&v:s.ct[b])in>>v;}
 if(!in)return 3;s.stopfile=string(argv[1])+".STOP";s.run();s.output(argv[2]);cerr<<"done seconds="<<s.elapsed()<<" nodes="<<s.nodes<<"\n";return 0;
}
