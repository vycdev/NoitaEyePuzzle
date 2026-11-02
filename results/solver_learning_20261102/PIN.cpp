// R1 lazy card paths. Exact DFS over partial involutions, no language model.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
#include <cmath>
#include <set>
#include <tuple>
#include <memory>
#include <map>
#include <array>
#include <cstdlib>
using namespace std;
using Mask=__uint128_t;
static Mask bit(int p){return Mask(1)<<p;}
static int first(Mask x){return (uint64_t)x?__builtin_ctzll((uint64_t)x):64+__builtin_ctzll((uint64_t)(x>>64));}
static bool one(Mask x){return x && !(x&(x-1));}
struct Query {int a=-1,p=-1,b=-1,step=0,target=0;vector<int> values;};
struct Event {int b,c,oldtime,oldpos;};
struct Context { vector<Mask> edge,wild; vector<vector<int>> acts; vector<vector<Mask>> obs; };
struct Cache { vector<Mask> f,v; shared_ptr<Context> ctx; };
using Lit=array<int,3>;
using Reason=vector<Lit>;
struct CutReason {int index; shared_ptr<const Reason> decisions;};
struct Solver {
 bool import_enabled=true; uint64_t packet_namespace=0;string inputname;vector<Reason> nogoods;Reason decisions,failed;bool failvalid=false,jump_inflight=false;
 vector<CutReason> cutreasons;shared_ptr<const Reason> reason_snapshot;
 map<int,uint64_t> nogood_lengths,backjump_lengths,cut_lengths;
 uint64_t replay_checks=0,nogood_hits=0,nogood_cuts=0,backjumps=0;
 bool clausepass(bool &changed){
  for(auto &ng:nogoods){int unknown=0;Lit last{};bool satisfied=false;
   for(auto lit:ng){int a=lit[0],p=lit[1],q=lit[2];if(!(dom[a*N+p]&bit(q))||(T[a*N+p]>=0&&T[a*N+p]!=q)){satisfied=true;break;}
    if(T[a*N+p]!=q){unknown++;last=lit;}}
   if(satisfied)continue;if(!unknown){nogood_hits++;return false;}
   if(unknown==1){size_t mark=domtrail.size();if(!cut(last[0],last[1],~bit(last[2])))return false;if(domtrail.size()>mark){nogood_cuts++;changed=true;}}
  }return true;
 }
 bool replay_conflict(const Reason &r){
  replay_checks++;Solver z;z.import_enabled=false;z.readinput(inputname);z.start=start;z.cap=cap;z.nogoods=nogoods;
  for(auto lit:r)if(!z.assign(lit[0],lit[1],lit[2]))return true;
  Query q;return z.propagate(q)<0;
 }
 void explain_conflict(){
  jump_inflight=false;Reason r=decisions;
  // Every initial explanation is the complete active decision conjunction.
  // Deletion replay replaces it only by a separately re-propagated conflict.
  for(size_t j=r.size();j>0;j--){if(elapsed()>=cap){timedout=true;break;}Reason test=r;test.erase(test.begin()+j-1);if(replay_conflict(test))r=std::move(test);}
  if(!timedout){nogoods.push_back(r);nogood_lengths[r.size()]++;}failed=r;failvalid=true;
 }

 vector<shared_ptr<Cache>> caches;
 vector<pair<int,shared_ptr<Cache>>> cachetrail;
 uint64_t forward_updates=0,backward_updates=0,skipped_updates=0;
 void undocache(size_t mark){while(cachetrail.size()>mark){auto x=cachetrail.back();cachetrail.pop_back();caches[x.first]=x.second;}}

 int N,A,B;double cap;uint64_t seed;string progresspath;double lastprogress=0;
 vector<int> bank,deck,bankindex,poolid,T,initialT;
 vector<vector<int>> pools,cipher,plain,lasttime,lastpos;
 vector<pair<int,int>> trail;vector<Event> events;
 vector<vector<int>> bestplain;vector<int> solutionT;
 vector<Mask> dom;vector<pair<int,Mask>> domtrail;Mask allmask,bankmask,pmask[2];
 vector<int> offsets,classes;vector<vector<int>> inferred;
 vector<double> lm;vector<tuple<int,int,int,int>> eq;
 bool hard=false,enumerate=false,second=false,haslm=false;uint64_t pathpasses=0,domaincuts=0,eqconflicts=0;
 double firstwitness=-1,secondwitness=-1;
 vector<vector<int>> allT;vector<vector<vector<int>>> allplain;
 uint64_t nodes=0,queries=0,pathsteps=0,conflicts=0,branches=0,solutions=0;
 int maxprefix=0,maxassigned=0,maxdepth=0;bool timedout=false;
 chrono::steady_clock::time_point start;
 double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
 int assigned(){int z=0;for(int a=0;a<A;a++)for(auto &pool:pools)for(int p:pool)z+=T[a*N+p]>=0;return z;}
 int paircount(int a,int side){int z=0;for(int p:pools[side])z+=T[a*N+p]>p;return z;}
 void setvalue(int a,int p,int q){int k=a*N+p;trail.push_back({k,T[k]});T[k]=q;}
 bool assign(int a,int p,int q){
  if(!(dom[a*N+p]&bit(q)))return false;
  if(T[a*N+p]>=0)return T[a*N+p]==q;
  int side=poolid[p];if(side<0||poolid[q]!=side)return false;
  if(q!=p&&T[a*N+q]>=0)return false;
  setvalue(a,p,q);if(q!=p)setvalue(a,q,p);
  int pairs=paircount(a,side),free=0;
  for(int x:pools[side])free+=T[a*N+x]<0;
  if(pairs>3||free<2*(3-pairs))return false;
  if(pairs==3)for(int x:pools[side])if(T[a*N+x]<0)setvalue(a,x,x);
  return true;
 }
 vector<int> domain(int a,int p){
  int side=poolid[p],pairs=paircount(a,side),free=0;
  vector<int> out;
  for(int q:pools[side])if(T[a*N+q]<0)free++;
  if(free-1>=2*(3-pairs) && (dom[a*N+p]&bit(p)))out.push_back(p);
  if(pairs<3)for(int q:pools[side])if(q!=p&&T[a*N+q]<0&&(dom[a*N+p]&bit(q))&&(dom[a*N+q]&bit(p)))out.push_back(q);
  return out;
 }
 // Returns -1 conflict, 0 blocked, 1 completely propagated.
 int baseprop(Query &choice){
  bool changed=true;
  while(changed){
   changed=false;choice=Query{};
   for(int b=0;b<B;b++){
    int t=plain[b].size();if(t==(int)cipher[b].size())continue;
    queries++;int c=cipher[b][t],p=lastpos[b][c],j=lasttime[b][c];
    for(;j<t;j++){
     pathsteps++;p=(p+N-1)%N;
     if(j>=3){int a=plain[b][j-3],q=T[a*N+p];
      if(q<0){
       Query z;z.a=a;z.p=p;z.b=b;z.step=j;z.target=t;z.values=domain(a,p);
       if(z.values.empty()){conflicts++;return -1;}
       if(choice.a<0||z.values.size()<choice.values.size()||
         (z.values.size()==choice.values.size()&&t-j<choice.target-choice.step))choice=z;
       break;
      }
      p=q;
     }
    }
    if(j<t)continue;
    int ri=bankindex[p];if(ri<0){conflicts++;return -1;}
    int shift=0;for(int k=max(0,t-3);k<t;k++)shift+=plain[b][k]+1;
    int a=(ri-shift)%A;if(a<0)a+=A;
    events.push_back({b,c,lasttime[b][c],lastpos[b][c]});
    plain[b].push_back(a);lasttime[b][c]=t;lastpos[b][c]=p;changed=true;
   }
  }
  int prefix=0;for(auto &s:plain)prefix+=s.size();
  if(prefix>maxprefix){maxprefix=prefix;bestplain=plain;}
  return choice.a<0?1:0;
 }
 Mask image(int a,int p){
  if(T[a*N+p]>=0)return bit(T[a*N+p]);
  Mask m=0;for(int q:domain(a,p))m|=bit(q);return m;
 }
 bool cut(int a,int p,Mask m){
  int k=a*N+p;Mask v=dom[k]&m;
  if(T[k]>=0 && !(v&bit(T[k])))return false;
  if(!v)return false;
  if(v!=dom[k]){domaincuts+=__builtin_popcountll((uint64_t)(dom[k]^v))+__builtin_popcountll((uint64_t)((dom[k]^v)>>64));domtrail.push_back({k,dom[k]});dom[k]=v;
   if(!reason_snapshot)reason_snapshot=make_shared<const Reason>(decisions);
   cutreasons.push_back({k,reason_snapshot});cut_lengths[decisions.size()]++;}
  return true;
 }
 bool infer(){
  inferred.assign(B,{});vector<int> vals(classes.size(),-1);
  for(int b=0;b<B;b++)for(int t=0;t<(int)plain[b].size();t++){
   int c=classes[offsets[b]+t];int a=plain[b][t];
   if(hard&&vals[c]>=0&&vals[c]!=a){eqconflicts++;return false;}vals[c]=a;
  }
  for(int b=0;b<B;b++){inferred[b].resize(cipher[b].size(),-1);for(int t=0;t<(int)cipher[b].size();t++)
   inferred[b][t]=t<(int)plain[b].size()?plain[b][t]:hard?vals[classes[offsets[b]+t]]:-1;
  }return true;
 }
 bool paths(){
  pathpasses++;if(!infer())return false;
  auto ctx=make_shared<Context>();ctx->edge.resize(A*N);ctx->wild.assign(N,0);
  auto &edge=ctx->edge;auto &wild=ctx->wild;
  for(int a=0;a<A;a++)for(int p=0;p<N;p++){edge[a*N+p]=image(a,p);if(!edge[a*N+p])return false;wild[p]|=edge[a*N+p];}
  auto advance=[&](Mask m,int a){
   m=(m>>1)|((m&1)<<(N-1));if(a==-2)return m;
   Mask special=pmask[0]|pmask[1],out=m&~special;m&=special;
   while(m){int p=first(m);m&=m-1;out|=a<0?wild[p]:edge[a*N+p];}return out;
  };
  auto back=[&](Mask m,int a){
   Mask out=0;if(a==-2)out=m;else{Mask special=pmask[0]|pmask[1];out=m&~special;m&=special;
   while(m){int q=first(m);m&=m-1;out|=a<0?wild[q]:edge[a*N+q];}}
   return ((out<<1)&allmask)|(out>>(N-1));
  };
  ctx->acts.resize(B);ctx->obs.resize(B);
  for(int b=0;b<B;b++){
   int len=cipher[b].size();auto &acts=ctx->acts[b];acts.assign(len,-2);for(int t=3;t<len;t++)acts[t]=inferred[b][t-3];
   auto &obs=ctx->obs[b];obs.assign(len,bankmask);for(int t=0;t<len;t++){
    int shift=0;bool known=inferred[b][t]>=0;for(int j=max(0,t-3);j<t;j++){known&=inferred[b][j]>=0;shift+=inferred[b][j]+1;}
    if(known)obs[t]=bit(bank[(inferred[b][t]+shift)%A]);
   }
  }
  if(caches.empty())caches.resize(B*N);
  map<Context*,vector<Mask>> changes;
  for(int b=0;b<B;b++){
   int len=cipher[b].size();auto &acts=ctx->acts[b];auto &obs=ctx->obs[b];
   vector<vector<int>> seen(N);for(int t=0;t<len;t++)seen[cipher[b][t]].push_back(t);
   for(int c=0;c<N;c++)if(!seen[c].empty()){
    int id=b*N+c;auto old=caches[id];auto cur=make_shared<Cache>();cur->ctx=ctx;
    cur->f=old?old->f:vector<Mask>(len);cur->v=old?old->v:vector<Mask>(len);
    auto &f=cur->f;auto &v=cur->v;vector<Mask> *dirty=nullptr;
    if(old){auto key=old->ctx.get();if(!changes.count(key)){
     vector<Mask> z(A+1,0);for(int a=0;a<A;a++)for(int p=0;p<N;p++)if(edge[a*N+p]!=key->edge[a*N+p])z[a]|=bit(p);
     for(int p=0;p<N;p++)if(wild[p]!=key->wild[p])z[A]|=bit(p);changes[key]=move(z);
    }dirty=&changes[key];}
    auto edgechanged=[&](int t,Mask pre,bool reverse){
     if(!old)return true;int a=acts[t],oa=old->ctx->acts[b][t];if(a!=oa)return true;if(a==-2)return false;
     Mask m=reverse?pre:((pre>>1)|((pre&1)<<(N-1)));return bool(m&(*dirty)[a<0?A:a]);
    };
    int init=find(deck.begin(),deck.end(),c)-deck.begin();Mask m=bit(init);size_t oi=0;
    for(int t=0;t<len;t++){
     if(t){Mask prev=f[t-1];if(!old||prev!=old->f[t-1]||edgechanged(t-1,prev,false)){m=advance(prev,acts[t-1]);forward_updates++;}else{m=old->f[t];skipped_updates++;}}
     bool observed=oi<seen[c].size()&&seen[c][oi]==t;
     // A changed observation can expand a cached filtered mask: regenerate incoming.
     if(observed&&old&&obs[t]!=old->ctx->obs[b][t])m=t?advance(f[t-1],acts[t-1]):bit(init);
     if(observed){m&=obs[t];oi++;}
     if(!m){conflicts++;return false;}f[t]=m;
    }
    v[len-1]=f[len-1];for(int t=len-2;t>=0;t--){
     if(!old||f[t]!=old->f[t]||v[t+1]!=old->v[t+1]||edgechanged(t,v[t+1],true)){v[t]=f[t]&back(v[t+1],acts[t]);backward_updates++;}else{v[t]=old->v[t];skipped_updates++;}
     if(!v[t]){conflicts++;return false;}
    }
    for(int t=0;t+1<len;t++)if(acts[t]>=0){
     int a=acts[t];Mask rotated=((v[t]>>1)|((v[t]&1)<<(N-1)));
     if(one(rotated)){int p=first(rotated);if(!cut(a,p,v[t+1]))return false;}
     if(one(v[t+1])){int q=first(v[t+1]);if(!cut(a,q,rotated))return false;}
    }
    cachetrail.push_back({id,old});caches[id]=cur;
   }
  }
  // Reciprocal domains, assigned-image restrictions and singleton assignment.
  for(int a=0;a<A;a++)for(int p=0;p<N;p++){
   Mask m=dom[a*N+p],keep=0;while(m){int q=first(m);m&=m-1;if((dom[a*N+q]&bit(p))&&(T[a*N+q]<0||T[a*N+q]==p))keep|=bit(q);}
   if(!cut(a,p,keep))return false;
   if(T[a*N+p]<0){Mask v=0;for(int q:domain(a,p))v|=bit(q);if(!v)return false;if(one(v)&&!assign(a,p,first(v)))return false;}
  }
  return true;
 }
 int propagate(Query &choice){
  while(true){int state=baseprop(choice);if(state<0)return state;size_t d=domtrail.size(),t=trail.size();bool ngchanged=false;if(!clausepass(ngchanged))return -1;if(!paths())return -1;
   if(domtrail.size()==d&&trail.size()==t)return state;
  }
 }
 double rank(){
  double z=0;if(haslm)for(auto &b:plain)for(int t=3;t<(int)b.size();t++)z+=lm[((b[t-3]*A+b[t-2])*A+b[t-1])*A+b[t]]+log(double(A));
  if(!hard)for(auto [b,t,c,u]:eq)if(t<(int)plain[b].size()&&u<(int)plain[c].size())z+=plain[b][t]==plain[c][u]?4:-4;
  return z;
 }
 void undo(size_t mark,size_t eventmark){
  while(events.size()>eventmark){auto e=events.back();events.pop_back();
   plain[e.b].pop_back();lasttime[e.b][e.c]=e.oldtime;lastpos[e.b][e.c]=e.oldpos;
  }
  while(trail.size()>mark){auto x=trail.back();trail.pop_back();T[x.first]=x.second;}
 }
 bool complete(){
  // Domain-aware completion; arbitrary pairing would ignore propagated cuts.
  for(int a=0;a<A;a++)for(auto &pool:pools)for(int p:pool)if(T[a*N+p]<0){
   for(int q:domain(a,p)){size_t mark=trail.size();if(assign(a,p,q)&&complete())return true;while(trail.size()>mark){auto x=trail.back();trail.pop_back();T[x.first]=x.second;}}
   return false;
  }
  solutionT=T;
  if(enumerate){if(firstwitness<0)firstwitness=elapsed();solutions++;allT.push_back(T);allplain.push_back(plain);if(solutions==1)bestplain=plain;return false;}
  return true;
 }
 bool dfs(int depth=0){
  nodes++;maxdepth=max(maxdepth,depth);failvalid=false;uint64_t solutions_before=solutions;reason_snapshot.reset();
  if((nodes&15)==1){
   double now=elapsed();
   if(now-lastprogress>=30){ofstream f(progresspath);f<<"{\"seconds\":"<<now<<",\"nodes\":"<<nodes<<",\"max_prefix\":"<<maxprefix<<",\"max_assigned\":"<<maxassigned<<",\"conflicts\":"<<conflicts<<"}\n";lastprogress=now;}
   if(now>=cap){timedout=true;return false;}
  }
  Query q;int state=propagate(q);
  if(state<0){explain_conflict();return false;}
  maxassigned=max(maxassigned,assigned());
  if(state==1){size_t mark=trail.size();if(!complete()){failed=decisions;failvalid=(solutions==solutions_before);return false;}
   bool distinct=allplain.empty()||find(allplain.begin(),allplain.end(),plain)==allplain.end();
   if(enumerate||distinct){if(firstwitness<0)firstwitness=elapsed();else if(secondwitness<0)secondwitness=elapsed();solutions++;allT.push_back(solutionT);allplain.push_back(plain);if(allplain.size()==1)bestplain=plain;}
   while(trail.size()>mark){auto x=trail.back();trail.pop_back();T[x.first]=x.second;}
   if(enumerate)return false;
   if(!second||allplain.size()>=2){bestplain=allplain[0];solutionT=allT[0];return true;}return false;
  }
  // Fixed value order: identity first; mates in a seed-dependent cyclic order.
  // It depends on the packet namespace, never the hidden key or plaintext.
  if(q.values.size()>2){size_t skip=q.values[0]==q.p?1:0;
   uint64_t v=seed+uint64_t(q.a*131+q.p*17);
   rotate(q.values.begin()+skip,q.values.begin()+skip+v%(q.values.size()-skip),q.values.end());
  }
  if(haslm||(!hard&&!eq.empty())){
   vector<pair<double,int>> scores;
   for(int v:q.values){size_t mark=trail.size(),eventmark=events.size();double score=-1e100;
    if(assign(q.a,q.p,v)){Query tmp;if(baseprop(tmp)>=0)score=rank();}undo(mark,eventmark);scores.push_back({score,v});
   }
   stable_sort(scores.begin(),scores.end(),[](auto x,auto y){return x.first>y.first;});q.values.clear();for(auto x:scores)q.values.push_back(x.second);
  }
  branches+=q.values.size();
  for(int v:q.values){
   size_t mark=trail.size(),eventmark=events.size(),dm=domtrail.size(),cm=cachetrail.size(),rm=cutreasons.size();
   Lit lit={q.a,q.p,v};decisions.push_back(lit);reason_snapshot.reset();
   bool ok=assign(q.a,q.p,v);if(ok&&dfs(depth+1))return true;
   if(!ok){explain_conflict();}
   bool jump=failvalid&&find(failed.begin(),failed.end(),lit)==failed.end();
   if(jump){int target=0;for(auto x:failed){auto pos=find(decisions.begin(),decisions.end(),x);if(pos!=decisions.end())target=max(target,int(pos-decisions.begin())+1);}
    int checked_target=target;if(getenv("FAULT_JUMP"))checked_target=max(-1,target-1);
    if(checked_target!=target)throw runtime_error("backjump target below explanation level");
    if(!jump_inflight){backjumps++;backjump_lengths[int(decisions.size())-target]++;jump_inflight=true;}
   }
   if(!jump)jump_inflight=false;decisions.pop_back();reason_snapshot.reset();cutreasons.resize(rm);
   undo(mark,eventmark);undocache(cm);while(domtrail.size()>dm){auto x=domtrail.back();domtrail.pop_back();dom[x.first]=x.second;}if(timedout)return false;if(jump)return false;
  }
  failed=decisions;failvalid=(solutions==solutions_before);return false;
 }
 void readinput(const string &name){
  inputname=name;{ifstream raw(name,ios::binary);packet_namespace=1469598103934665603ULL;char c;while(raw.get(c)){packet_namespace^=(unsigned char)c;packet_namespace*=1099511628211ULL;}}ifstream f(name);f>>N>>A>>B>>cap>>seed;
  bank.resize(A);deck.resize(N);for(int &v:bank)f>>v;for(int &v:deck)f>>v;
  pools.resize(2);poolid.assign(N,-1);bankindex.assign(N,-1);
  for(int j=0;j<A;j++)bankindex[bank[j]]=j;
  auto sortedbank=bank;sort(sortedbank.begin(),sortedbank.end());
  for(int j=0;j<min(14,A);j++)pools[0].push_back(sortedbank[j]);
  for(int p=0;p<N&&(int)pools[1].size()<min(13,N-A);p++)if(bankindex[p]<0)pools[1].push_back(p);
  for(int side=0;side<2;side++)for(int p:pools[side])poolid[p]=side;
  T.resize(A*N);for(int &v:T)f>>v;initialT=T;
  cipher.resize(B);plain.resize(B);lasttime.assign(B,vector<int>(N,0));lastpos.assign(B,vector<int>(N,0));
  for(int b=0;b<B;b++){
   int len;f>>len;cipher[b].resize(len);for(int &v:cipher[b])f>>v;
   for(int p=0;p<N;p++)lastpos[b][deck[p]]=p;
  }
  if(!f)throw runtime_error("bad input");
  for(int a=0;a<A;a++){
   for(int p=0;p<N;p++)if(T[a*N+p]>=0){int q=T[a*N+p];if(q<0||q>=N||T[a*N+q]!=p)throw runtime_error("illegal supplied involution");if(q!=p&&(poolid[p]<0||poolid[p]!=poolid[q]))throw runtime_error("illegal supplied support");}
   for(int s=0;s<2;s++)if(paircount(a,s)>3)throw runtime_error("illegal supplied cardinality");
  }
  allmask=(Mask(1)<<N)-1;bankmask=0;for(int x:bank)bankmask|=bit(x);pmask[0]=pmask[1]=0;
  for(int s=0;s<2;s++)for(int p:pools[s])pmask[s]|=bit(p);
  dom.resize(A*N);for(int a=0;a<A;a++)for(int p=0;p<N;p++)dom[a*N+p]=T[a*N+p]>=0?bit(T[a*N+p]):pmask[poolid[p]];
  offsets={0};for(auto &b:cipher)offsets.push_back(offsets.back()+b.size());classes.resize(offsets.back());iota(classes.begin(),classes.end(),0);
  int h,e,l,en,se;f>>h>>e>>l>>en>>se;if(!f)throw runtime_error("missing options");hard=h;haslm=l;enumerate=en;second=se;
  for(int j=0;j<e;j++){int b,t,c,u;f>>b>>t>>c>>u;eq.push_back({b,t,c,u});int x=classes[offsets[b]+t],y=classes[offsets[c]+u];for(int &v:classes)if(v==y)v=x;}
  if(haslm){string path;f>>path;ifstream g(path,ios::binary);lm.resize(A*A*A*A);g.read((char*)lm.data(),lm.size()*sizeof(double));if(!g)throw runtime_error("bad model");}
  if(import_enabled&&getenv("LEARNED_CLAUSES")){
   ifstream ng(getenv("LEARNED_CLAUSES"));uint64_t stamp;int count;ng>>stamp>>count;
   if(!ng||stamp!=packet_namespace)throw runtime_error("nogood packet namespace mismatch");
   for(int j=0;j<count;j++){int len;ng>>len;Reason r;for(int h=0;h<len;h++){Lit lit;ng>>lit[0]>>lit[1]>>lit[2];r.push_back(lit);}if(!ng)throw runtime_error("bad imported nogood");
    // Initial cuts carry all decisions; imported explanations must independently
    // reproduce a propagation conflict before entering the production database.
    start=chrono::steady_clock::now();if(!replay_conflict(r))throw runtime_error("imported nogood not certified; can delete legal key");nogoods.push_back(r);
   }
  }
 }
 void emit(const string &path,bool sat){
  ofstream stats(path+".learning.json");stats<<"{\"nogood_lengths\":{";bool comma=false;for(auto [n,c]:nogood_lengths){if(comma)stats<<",";comma=true;stats<<"\""<<n<<"\":"<<c;}stats<<"},\"backjump_lengths\":{";comma=false;for(auto [n,c]:backjump_lengths){if(comma)stats<<",";comma=true;stats<<"\""<<n<<"\":"<<c;}
  stats<<"},\"cut_reason_lengths\":{";comma=false;for(auto [n,c]:cut_lengths){if(comma)stats<<",";comma=true;stats<<"\""<<n<<"\":"<<c;}stats<<"},\"replay_checks\":"<<replay_checks<<",\"nogood_hits\":"<<nogood_hits<<",\"nogood_cuts\":"<<nogood_cuts<<",\"backjumps\":"<<backjumps<<"}\n";

  set<vector<vector<int>>> uniqueplain(allplain.begin(),allplain.end());
  ofstream o(path);o<<"{\"status\":\""<<(sat?"SAT":timedout?"UNKNOWN":"UNSAT")<<"\",\"seconds\":"<<elapsed()
   <<",\"nodes\":"<<nodes<<",\"queries\":"<<queries<<",\"path_steps\":"<<pathsteps
   <<",\"first_witness_seconds\":"<<firstwitness<<",\"second_plaintext_seconds\":"<<secondwitness<<",\"forward_updates\":"<<forward_updates<<",\"backward_updates\":"<<backward_updates<<",\"skipped_updates\":"<<skipped_updates<<",\"path_passes\":"<<pathpasses<<",\"domain_cuts\":"<<domaincuts<<",\"eq_conflicts\":"<<eqconflicts<<",\"solutions\":"<<solutions<<",\"distinct_plaintexts\":"<<uniqueplain.size()<<",\"conflicts\":"<<conflicts<<",\"branches\":"<<branches<<",\"max_prefix\":"<<maxprefix
   <<",\"max_assigned\":"<<maxassigned<<",\"max_depth\":"<<maxdepth<<",\"plaintext\":[";
  for(size_t b=0;b<bestplain.size();b++){if(b)o<<",";o<<"[";for(size_t j=0;j<bestplain[b].size();j++){if(j)o<<",";o<<bestplain[b][j];}o<<"]";}
  if(!allT.empty()){solutionT=allT[0];bestplain=allplain[0];}
  o<<"],\"T\":[";for(size_t j=0;j<solutionT.size();j++){if(j)o<<",";o<<solutionT[j];}o<<"],\"all_T\":[";
  if(enumerate)for(size_t j=0;j<allT.size();j++){if(j)o<<",";o<<"[";for(size_t k=0;k<allT[j].size();k++){if(k)o<<",";o<<allT[j][k];}o<<"]";}o<<"]}\n";
 }
};
int main(int argc,char**argv){try{if(argc!=3)return 2;Solver s;s.readinput(argv[1]);s.progresspath=string(argv[2])+".progress.json";s.start=chrono::steady_clock::now();bool sat=s.dfs();s.emit(argv[2],sat||s.solutions);return 0;}catch(const exception &e){cerr<<e.what()<<"\n";return 3;}}
