// Step187: task-local finite-domain partial-permutation propagator. One thread.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <queue>
#include <random>
#include <set>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;
using Bits=__uint128_t;
int pop(Bits b){return __builtin_popcountll((uint64_t)b)+__builtin_popcountll((uint64_t)(b>>64));}
int low(Bits b){return (uint64_t)b?__builtin_ctzll((uint64_t)b):64+__builtin_ctzll((uint64_t)(b>>64));}
Bits bit(int x){return Bits(1)<<x;}
bool single(Bits b){return b && !(b&(b-1));}
struct Body{vector<int> pt,ct;};
struct DSU{
 vector<int> p;
 int add(){int v=p.size();p.push_back(v);return v;}
 int root(int x){return p[x]==x?x:p[x]=root(p[x]);}
 void join(int x,int y){x=root(x);y=root(y);if(x!=y)p[y]=x;}
};
struct Constraint{int type;vector<int> v;}; // group, element, distance, cycle, indexed !=
struct Clause{vector<pair<int,int>> lits;int w[2];};
struct Solver{
 int n,A,m,cycle;double cap;bool enumerate;int restartBase;
 vector<Body> bodies;vector<Bits> dom;vector<int> kind;
 vector<vector<int>> arrays,watch,clwatch;
 vector<Constraint> cs;vector<Clause> clauses;
 vector<pair<int,Bits>> trail;vector<pair<int,int>> decisions;
 vector<int> queue;vector<char> queued;size_t head=0;
 vector<int> variableQueue;vector<char> vqueued;size_t vhead=0;
 vector<int> R,S;vector<vector<int>> U,T;
 uint64_t nodes=0,fails=0,restarts=0,solutions=0,props=0,changes=0,hallCalls=0;
 uint64_t learned=0,clausePrunes=0;size_t clauseLiterals=0;
 array<uint64_t,6> failures{},branches{};map<int,uint64_t> depthHist;
 int maxDepth=0;bool timed=false,restartHit=false;
 uint64_t nodeLimit=0;mt19937 rng{187000000};
 chrono::steady_clock::time_point start,lastReceipt;
 string progressPath,solutionsPath;ofstream solutionStream;
 vector<Bits> rootDomains;vector<int> bestSingletons;int bestKeyFixed=0;
 array<uint64_t,4> rootKeyFixed{},rootKeyValues{},keyCounts{};
 uint64_t rootPathFixed=0,rootPathValues=0;
 vector<vector<int>> savedKey;vector<int> savedReaders;
 int trieNodes=0,pathVars=0;string reason="";
 double seconds(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
 bool expired(){if(seconds()>=cap){timed=true;return true;}return false;}
 void enqueue(int c){if(!queued[c]){queued[c]=1;queue.push_back(c);}}
 void varenqueue(int v){if(!vqueued[v]){vqueued[v]=1;variableQueue.push_back(v);}}
 bool restrictTo(int v,Bits d){
  d&=dom[v];if(d==dom[v])return true;
  trail.emplace_back(v,dom[v]);dom[v]=d;++changes;
  if(!d)return false;
  for(int c:watch[v])enqueue(c);varenqueue(v);return true;
 }
 int addVar(Bits d,int k){int v=dom.size();dom.push_back(d);kind.push_back(k);return v;}
 void add(int type,vector<int> args,vector<int> deps){
  int id=cs.size();cs.push_back({type,move(args)});
  sort(deps.begin(),deps.end());deps.erase(unique(deps.begin(),deps.end()),deps.end());
  for(int v:deps)watch[v].push_back(id);
 }
 void group(vector<int> vs){add(0,vs,vs);}
 void element(int arr,int x,int z){vector<int>d=arrays[arr];d.push_back(x);d.push_back(z);add(1,{arr,x,z},d);}
 void notElement(int arr,int x,int z){vector<int>d=arrays[arr];d.push_back(x);d.push_back(z);add(4,{arr,x,z},d);}
 bool matching(const vector<int>&vs){
  ++hallCalls;vector<int> match(n,-1),seen(n,0);int stamp=0;
  auto aug=[&](auto&&self,int j)->bool{
   Bits d=dom[vs[j]];
   while(d){int v=low(d);d&=d-1;if(seen[v]==stamp)continue;seen[v]=stamp;
    if(match[v]<0||self(self,match[v])){match[v]=j;return true;}}
   return false;
  };
  vector<int> order(vs.size());iota(order.begin(),order.end(),0);
  sort(order.begin(),order.end(),[&](int a,int b){return pop(dom[vs[a]])<pop(dom[vs[b]]);});
  for(int j:order){++stamp;if(!aug(aug,j))return false;}return true;
 }
 bool propagateOne(const Constraint&c){
  const auto&v=c.v;
  if(c.type==0){
   Bits fixed=0,all=0;
   for(int x:v){Bits d=dom[x];all|=d;if(single(d)){if(fixed&d)return false;fixed|=d;}}
   if(pop(all)<(int)v.size())return false;
   for(int x:v)if(!single(dom[x])&&!restrictTo(x,dom[x]&~fixed))return false;
   if((int)v.size()==n){
    array<int,128> cnt{},owner{};
    for(int x:v){Bits d=dom[x];while(d){int q=low(d);d&=d-1;++cnt[q];owner[q]=x;}}
    for(int q=0;q<n;q++){if(!cnt[q])return false;if(cnt[q]==1&&!restrictTo(owner[q],bit(q)))return false;}
   }
   return true;
  }
  if(c.type==1){
   const auto&a=arrays[v[0]];int x=v[1],z=v[2];Bits dx=dom[x],dz=dom[z];
   if(single(dx)){int y=a[low(dx)];Bits intersection=dom[y]&dz;
    return restrictTo(y,intersection)&&restrictTo(z,intersection);}
   Bits support=0,values=0,tmp=dx;
   while(tmp){int i=low(tmp);tmp&=tmp-1;Bits d=dom[a[i]]&dz;if(d){support|=bit(i);values|=d;}}
   return restrictTo(x,support)&&restrictTo(z,values);
  }
  if(c.type==2){
   int moved=0,edges=0,closed=0;bool complete=true;vector<int> next(n,-1),seen(n,-1);
   for(int i=0;i<n;i++){
    Bits d=dom[v[i]];moved+=!(d&bit(i));
    if(single(d)){next[i]=low(d);edges+=next[i]!=i;}else complete=false;
   }
   if(moved>2*m)return false;
   for(int i=0;i<n;i++)if(seen[i]<0){int q=i;
    while(q>=0&&seen[q]<0){seen[q]=i;q=next[q];}
    if(q>=0&&seen[q]==i&&next[q]!=q)++closed;
   }
   int bound=max((moved+1)/2,edges-closed);
   if(bound>m)return false;
   if(moved==2*m)for(int i=0;i<n;i++)if(dom[v[i]]&bit(i))if(!restrictTo(v[i],bit(i)))return false;
   if(complete){int d=edges-closed;if(d>m||(m-d)%2)return false;}
   return true;
  }
  if(c.type==3){
   vector<int> seen(n,-1),next(n,-1);for(int i=0;i<n;i++)if(single(dom[v[i]]))next[i]=low(dom[v[i]]);
   for(int i=0;i<n;i++)if(seen[i]<0){int q=i;
    while(q>=0&&seen[q]<0){seen[q]=i;q=next[q];}
    if(q>=0&&seen[q]==i){int len=1;for(int z=next[q];z!=q;z=next[z])++len;if(len<n)return false;}
   }return true;
  }
  if(c.type==4){
   const auto&a=arrays[v[0]];int x=v[1],z=v[2];Bits dx=dom[x],dz=dom[z];
   if(single(dx)){
    int y=a[low(dx)];if(y==z)return false;
    if(single(dom[y])&&!restrictTo(z,dom[z]&~dom[y]))return false;
    if(single(dom[z])&&!restrictTo(y,dom[y]&~dom[z]))return false;
   }else if(single(dz)){
    Bits support=0,tmp=dx;
    while(tmp){int i=low(tmp);tmp&=tmp-1;if(dom[a[i]]&~dz)support|=bit(i);}
    if(!restrictTo(x,support))return false;
   }return true;
  }return false;
 }
 // Clause literal is (variable != forbidden value).
 int litState(pair<int,int> l){Bits d=dom[l.first],b=bit(l.second);return !(d&b)?1:single(d)?-1:0;}
 bool clauseEvent(int v){
  auto&ws=clwatch[v];size_t j=0;
  while(j<ws.size()){
   int cid=ws[j];auto&c=clauses[cid];int wi=-1;
   if(c.lits[c.w[0]].first==v&&litState(c.lits[c.w[0]])<0)wi=0;
   else if(c.lits[c.w[1]].first==v&&litState(c.lits[c.w[1]])<0)wi=1;
   if(wi<0){++j;continue;}
   int other=c.w[1-wi];
   if(litState(c.lits[other])>0){++j;continue;}
   int replacement=-1;
   for(int k=0;k<(int)c.lits.size();k++)if(k!=other&&k!=c.w[wi]&&litState(c.lits[k])>=0){replacement=k;break;}
   if(replacement>=0){
    c.w[wi]=replacement;int nv=c.lits[replacement].first;
    if(nv==v){++j;}else{ws[j]=ws.back();ws.pop_back();clwatch[nv].push_back(cid);}continue;
   }
   int state=litState(c.lits[other]);if(state<0)return false;
   auto [q,value]=c.lits[other];++clausePrunes;
   if(!restrictTo(q,dom[q]&~bit(value)))return false;++j;
  }return true;
 }
 bool propagate(bool hall=false){
  while(head<queue.size()||vhead<variableQueue.size()){
   if(vhead<variableQueue.size()){
    int v=variableQueue[vhead++];vqueued[v]=0;
    if(single(dom[v])&&!clauseEvent(v)){++failures[5];return false;}
   }else{
    int c=queue[head++];queued[c]=0;++props;
    if(!propagateOne(cs[c])){++failures[cs[c].type];return false;}
   }
   if((props&16383)==0&&expired())return false;
  }
  queue.clear();head=0;variableQueue.clear();vhead=0;
  if(hall)for(const auto&c:cs)if(c.type==0){
   if(!matching(c.v)){++failures[0];return false;}
   if(expired())return false;
  }
  return true;
 }
 void clearQueues(){for(int c:queue)queued[c]=0;queue.clear();head=0;for(int v:variableQueue)vqueued[v]=0;variableQueue.clear();vhead=0;}
 void undo(size_t mark){clearQueues();while(trail.size()>mark){auto[v,d]=trail.back();trail.pop_back();dom[v]=d;}}
 void learn(){
  if(decisions.empty()||clauseLiterals+decisions.size()>2000000)return;
  Clause c;c.lits=decisions;c.w[0]=c.lits.size()-1;c.w[1]=max(0,(int)c.lits.size()-2);
  int id=clauses.size();clauses.push_back(move(c));auto&q=clauses.back();
  clwatch[q.lits[q.w[0]].first].push_back(id);
  if(q.w[1]!=q.w[0])clwatch[q.lits[q.w[1]].first].push_back(id);
  clauseLiterals+=q.lits.size();++learned;
 }
 int choose(){
  int best=-1,bsize=129,bscore=-1;
  for(int v=0;v<(int)dom.size();v++)if(kind[v]>=0){
   int size=pop(dom[v]);if(size<=1)continue;
   // Prefer a factor with more dependent constraints among equally small domains.
   int score=min(100000,(int)watch[v].size())*8+(kind[v]==0?4:kind[v]==2?3:kind[v]==3?2:1);
   if(size<bsize||(size==bsize&&score>bscore)){best=v;bsize=size;bscore=score;}
  }return best;
 }
 string signature(){string s;auto put=[&](int v){s+=to_string(low(dom[v]))+",";};
  for(int v:R)put(v);s+="|";for(int v:S)put(v);s+="|";for(auto&row:U){for(int v:row)put(v);s+=";";}return s;
 }
 bool replay(){
  vector<int> readers;for(int v:R)readers.push_back(low(dom[v]));
  for(const auto&b:bodies){vector<int>d(n);iota(d.begin(),d.end(),0);
   for(int j=0;j<(int)b.pt.size();j++){int a=b.pt[j];if(d[readers[a]]!=b.ct[j])return false;
    vector<int>next(n);for(int i=0;i<n;i++)next[i]=d[low(dom[U[a][i]])];d=move(next);}}
  return true;
 }
 void progress(string status){
  if(progressPath.empty())return;ofstream f(progressPath+".tmp");
  f<<"{\"status\":\""<<status<<"\",\"seconds\":"<<seconds()<<",\"nodes\":"<<nodes<<",\"failures\":"<<fails<<",\"depth\":"<<decisions.size()<<",\"max_depth\":"<<maxDepth<<",\"solutions\":"<<solutions<<",\"restarts\":"<<restarts<<",\"best_key_singletons\":"<<bestKeyFixed<<"}\n";
  f.close();rename((progressPath+".tmp").c_str(),progressPath.c_str());
 }
 // return 1 witness (first-only), 0 exhaustive subtree, -1 resource/restart.
 int dfs(){
  if(expired())return -1;
  if(nodes>=nodeLimit){restartHit=true;return -1;}
  ++nodes;int depth=decisions.size();++depthHist[depth/25*25];maxDepth=max(maxDepth,depth);
  if(chrono::duration<double>(chrono::steady_clock::now()-lastReceipt).count()>=30){progress("RUNNING");lastReceipt=chrono::steady_clock::now();}
  if(!propagate(nodes%128==1)){
   if(timed)return -1;++fails;learn();return 0;
  }
  int fixed=0;for(int v=0;v<(int)dom.size();v++)fixed+=kind[v]>=0&&single(dom[v]);bestKeyFixed=max(bestKeyFixed,fixed);
  int v=choose();
  if(v<0){
   if(!replay()){reason="INTERNAL_REPLAY_MISMATCH";timed=true;return -1;}
   ++solutions;if(solutionStream.is_open())solutionStream<<signature()<<"\n";
   if(savedKey.empty()){
    for(int x:R)savedReaders.push_back(low(dom[x]));
    vector<int>s;for(int x:S)s.push_back(low(dom[x]));savedKey.push_back(s);
    for(auto&row:U){vector<int>u;for(int x:row)u.push_back(low(dom[x]));savedKey.push_back(u);}
   }return enumerate?0:1;
  }
  ++branches[kind[v]];vector<int> vals;Bits d=dom[v];while(d){int q=low(d);d&=d-1;vals.push_back(q);}
  if(restarts)shuffle(vals.begin(),vals.end(),rng);
  int preferred=-1;
  if(kind[v]==3){for(auto&row:T){auto it=find(row.begin(),row.end(),v);if(it!=row.end()){preferred=it-row.begin();break;}}}
  if(kind[v]==2){for(int a=0;a<A;a++){auto it=find(U[a].begin(),U[a].end(),v);if(it!=U[a].end()){int i=it-U[a].begin();if(single(dom[S[i]]))preferred=low(dom[S[i]]);break;}}}
  auto it=find(vals.begin(),vals.end(),preferred);if(it!=vals.end())rotate(vals.begin(),it,it+1);
  size_t mark=trail.size();
  for(int value:vals){
   if(!(dom[v]&bit(value)))continue;decisions.emplace_back(v,value);
   int result=restrictTo(v,bit(value))?dfs():0;
   decisions.pop_back();undo(mark);
   if(result==1)return 1;if(result<0)return -1;
  }
  return 0;
 }
 void build(){
  Bits full=bit(n)-1;DSU ds;
  vector<int> rawR(A),rawS(n);vector<vector<int>>rawU(A,vector<int>(n)),rawT=rawU;
  for(int&x:rawR)x=ds.add();for(int&x:rawS)x=ds.add();
  for(auto&row:rawU)for(int&x:row)x=ds.add();for(auto&row:rawT)for(int&x:row)x=ds.add();
  vector<int> constants(n);for(int&x:constants)x=ds.add();
  struct Trie{int parent=-1,letter=-1;map<int,int> child,obs;map<int,int> q;};
  vector<Trie> tr(1);vector<pair<int,int>> links;bool contradiction=false;
  for(const auto&body:bodies){int node=0;
   for(int j=0;j<(int)body.pt.size();j++){
    int a=body.pt[j],c=body.ct[j];auto it=tr[node].obs.find(a);
    if(it!=tr[node].obs.end()&&it->second!=c)contradiction=true;tr[node].obs[a]=c;
    if(!tr[node].child.count(a)){int nd=tr.size();tr[node].child[a]=nd;Trie t;t.parent=node;t.letter=a;tr.push_back(t);}node=tr[node].child[a];
   }
  }
  struct Eq{int a,x,z;};vector<Eq> trace;
  auto position=[&](int node,int card){
   vector<int> stack;while(node&&!tr[node].q.count(card)){stack.push_back(node);node=tr[node].parent;}
   int old=node?tr[node].q[card]:constants[card];
   tr[0].q[card]=constants[card];
   for(auto it=stack.rbegin();it!=stack.rend();++it){int nd=*it,v=ds.add();tr[nd].q[card]=v;trace.push_back({tr[nd].letter,v,old});old=v;}return old;
  };
  // Do not hold a vector reference while the path maps are constructed.
  for(int nd=0;nd<(int)tr.size();nd++)for(auto[a,c]:tr[nd].obs)ds.join(position(nd,c),rawR[a]);
  vector<int> rootMap(ds.p.size(),-1),id(ds.p.size());
  for(int i=0;i<(int)id.size();i++){int q=ds.root(i);if(rootMap[q]<0)rootMap[q]=addVar(full,-1);id[i]=rootMap[q];}
  R=rawR;S=rawS;U=rawU;T=rawT;
  auto maprow=[&](vector<int>&row,int k){for(int&x:row){x=id[x];if(kind[x]<0||k<kind[x])kind[x]=k;}};
  maprow(R,0);maprow(S,1);for(auto&row:U)maprow(row,2);for(auto&row:T)maprow(row,3);
  for(int i=0;i<n;i++)dom[id[constants[i]]]&=bit(i);
  if(contradiction)dom[0]=0;
  watch.resize(dom.size());clwatch.resize(dom.size());vqueued.resize(dom.size());
  arrays.push_back(S);for(auto&row:U)arrays.push_back(row);
  group(R);group(S);for(auto&row:U)group(row);for(auto&row:T)group(row);
  for(int a=0;a<A;a++){
   add(2,T[a],T[a]);for(int i=0;i<n;i++)element(0,T[a][i],U[a][i]);
   for(int b=0;b<A;b++)notElement(1+a,R[b],R[a]);
  }
  if(cycle){add(3,S,S);for(int a=0;a<A;a++)for(int b=0;b<A;b++)notElement(0,R[b],R[a]);}
  for(auto e:trace)element(1+e.a,id[e.x],id[e.z]);
  for(auto&t:tr)if(t.q.size()>1){vector<int> vs;for(auto[c,v]:t.q)vs.push_back(id[v]);group(vs);}
  trieNodes=tr.size();pathVars=trace.size();queued.resize(cs.size());
  for(int c=0;c<(int)cs.size();c++)enqueue(c);for(int v=0;v<(int)dom.size();v++)varenqueue(v);
 }
 string run(){
  build();for(Bits d:dom)if(!d){++failures[0];return "UNSAT";}
  if(!propagate(true))return timed?"UNKNOWN":"UNSAT";
  rootDomains=dom;
  for(int v=0;v<(int)dom.size();v++){
   if(kind[v]>=0){++keyCounts[kind[v]];rootKeyFixed[kind[v]]+=single(dom[v]);rootKeyValues[kind[v]]+=pop(dom[v]);}
   else{rootPathFixed+=single(dom[v]);rootPathValues+=pop(dom[v]);}
  }
  trail.clear();uint64_t nextBudget=restartBase;nodeLimit=enumerate?UINT64_MAX:nextBudget;
  while(true){
   int r=dfs();if(r==1)return "SAT";if(r==0)return enumerate?"ENUMERATED":"UNSAT";
   if(timed)return "UNKNOWN";
   ++restarts;restartHit=false;decisions.clear();undo(0);dom=rootDomains;
   for(int c=0;c<(int)cs.size();c++)enqueue(c);for(int v=0;v<(int)dom.size();v++)varenqueue(v);
   // Geometric node allowance, bounded per restart. Clauses persist.
   nextBudget=min<uint64_t>(nextBudget*2,32768);nodeLimit=nodes+nextBudget;
  }
 }
 void output(const string&path,const string&status){
  ofstream f(path);f<<"{\"status\":\""<<status<<"\",\"seconds\":"<<seconds()<<",\"cap_seconds\":"<<cap
   <<",\"nodes\":"<<nodes<<",\"failed_nodes\":"<<fails<<",\"max_depth\":"<<maxDepth<<",\"solutions\":"<<solutions
   <<",\"restarts\":"<<restarts<<",\"learned_nogoods\":"<<learned<<",\"nogood_literals\":"<<clauseLiterals<<",\"nogood_prunes\":"<<clausePrunes
   <<",\"propagations\":"<<props<<",\"domain_changes\":"<<changes<<",\"hall_checks\":"<<hallCalls
   <<",\"variables\":"<<dom.size()<<",\"constraints\":"<<cs.size()<<",\"trie_nodes\":"<<trieNodes<<",\"path_variables\":"<<pathVars
   <<",\"best_key_singletons\":"<<bestKeyFixed<<",\"root_path_singletons\":"<<rootPathFixed<<",\"root_path_domain_values\":"<<rootPathValues
   <<",\"reason\":\""<<reason<<"\",\"key_counts_R_S_U_T\":[";
  for(int i=0;i<4;i++)f<<(i?",":"")<<keyCounts[i];f<<"],\"root_key_singletons_R_S_U_T\":[";
  for(int i=0;i<4;i++)f<<(i?",":"")<<rootKeyFixed[i];f<<"],\"root_key_domain_values_R_S_U_T\":[";
  for(int i=0;i<4;i++)f<<(i?",":"")<<rootKeyValues[i];f<<"],\"prunes_by_class\":[";
  for(int i=0;i<6;i++)f<<(i?",":"")<<failures[i];f<<"],\"branches_by_class\":[";
  for(int i=0;i<6;i++)f<<(i?",":"")<<branches[i];f<<"],\"depth_histogram_width25\":{";
  bool first=true;for(auto[d,c]:depthHist){f<<(first?"":",")<<"\""<<d<<"\":"<<c;first=false;}f<<"}";
  if(!savedKey.empty()){
   f<<",\"key\":{\"D\":[";for(int i=0;i<n;i++)f<<(i?",":"")<<i;f<<"],\"r\":[";
   for(int i=0;i<A;i++)f<<(i?",":"")<<savedReaders[i];f<<"],\"S\":[";
   for(int i=0;i<n;i++)f<<(i?",":"")<<savedKey[0][i];f<<"],\"U\":[";
   for(int a=0;a<A;a++){f<<(a?",":"")<<"[";for(int i=0;i<n;i++)f<<(i?",":"")<<savedKey[a+1][i];f<<"]";}f<<"]}";
  }f<<"}\n";
 }
};
int main(int argc,char**argv){
 if(argc<3){cerr<<"packet.txt output.json [progress.json] [solutions.txt]\n";return 2;}
 Solver s;s.start=s.lastReceipt=chrono::steady_clock::now();ifstream f(argv[1]);int en,B;
 f>>s.n>>s.A>>s.m>>s.cycle>>s.cap>>en>>s.restartBase>>B;s.enumerate=en;
 if(!f||s.n<2||s.n>83||s.A<1||s.A>s.n||s.cap<=0)return 3;
 for(int j=0;j<B;j++){int len;f>>len;Body b;b.pt.resize(len);b.ct.resize(len);for(int&x:b.pt)f>>x;for(int&x:b.ct)f>>x;s.bodies.push_back(b);}
 if(argc>3)s.progressPath=argv[3];if(argc>4)s.solutionStream.open(argv[4]);
 string status=s.run();s.output(argv[2],status);s.progress(status);return s.reason.empty()?0:5;
}
