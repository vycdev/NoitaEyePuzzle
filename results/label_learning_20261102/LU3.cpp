// LU3: root-certified label nogoods, backjumping/restarts over LU2; supplied actions, ordered independent bank and origin; unknown initial labels.
// Mechanical letter/site/occurrence domains only. No language/source/encoder inputs.
#include <algorithm>
#include <sys/resource.h>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <numeric>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using Mask=__uint128_t;using Letters=uint32_t;
Mask bit(int p){return Mask(1)<<p;}
int first(Mask x){return (uint64_t)x?__builtin_ctzll((uint64_t)x):64+__builtin_ctzll((uint64_t)(x>>64));}
int size(Mask x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
bool one(Mask x){return x&&!(x&(x-1));}
struct State{
 vector<Mask>dom;vector<vector<int>>plain,perm;
 vector<vector<Letters>>q;vector<vector<Mask>>obs;
};
struct Solver{
 struct Lit{int c,p;};
 vector<vector<Lit>> learned; State root;
 vector<Lit> decisions; vector<int> phase;
 uint64_t replaycalls=0,learnedlits=0,restarts=0,jumps=0,jumpsum=0,maxjump=0,proofuses=0;
 uint64_t restartlimit=128,sincerestart=0;double replayseconds=0;
 vector<uint64_t> clausehist,jumphist;
 int N,A,B;double cap;bool enumerate=false,timeout=false;Mask all,bankmask,support=0;Letters letters;
 vector<int>bank,bi,T,frequency;vector<vector<int>>cipher,occ;
 vector<vector<vector<int>>>positions;
 vector<vector<pair<int,int>>>pairs;
 vector<vector<int>>forward,backward;
 struct Images{vector<Mask>f,b;};
 unordered_map<Letters,Images>cache;
 uint64_t nodes=0,cuts=0,conflicts=0,witnesses=0,pathpasses=0,branches=0;
 uint64_t hallcuts=0,lettercuts=0,actioncuts=0,prefixskips=0,pathsteps=0;
 int deepest=0,decisiondepth=0;
 vector<int>selectedD;vector<vector<int>>selected,best,allD;
 chrono::steady_clock::time_point start;
 double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
 bool expired(){struct rusage r;getrusage(RUSAGE_SELF,&r);if(elapsed()>=cap||r.ru_maxrss>uint64_t(2500)*1024*1024)timeout=true;return timeout;}
 bool narrow(State&s,int c,Mask m){m&=s.dom[c];if(!m)return false;cuts+=size(s.dom[c])-size(m);s.dom[c]=m;return true;}
 bool nq(State&s,int b,int t,Letters q){q&=s.q[b][t];if(!q)return false;int n=__builtin_popcount(s.q[b][t])-__builtin_popcount(q);cuts+=n;lettercuts+=n;s.q[b][t]=q;return true;}
 bool no(State&s,int b,int t,Mask m){m&=s.obs[b][t];if(!m)return false;cuts+=size(s.obs[b][t])-size(m);s.obs[b][t]=m;return true;}
 bool augment(int c,State&s,vector<int>&at,vector<char>&seen){
  Mask m=s.dom[c];while(m){int p=first(m);m&=m-1;if(seen[p])continue;seen[p]=1;
   if(at[p]<0||augment(at[p],s,at,seen)){at[p]=c;return true;}}
  return false;
 }
 bool alldiff(State&s){
  bool changed=true;while(changed){
   changed=false;Mask used=0;
   for(auto m:s.dom)if(one(m)){if(used&m)return false;used|=m;}
   for(int c=0;c<N;c++)if(!one(s.dom[c])){Mask m=s.dom[c]&~used;if(!m)return false;if(m!=s.dom[c]){if(!narrow(s,c,m))return false;changed=true;}}
  }
  vector<int>at(N,-1),order(N);iota(order.begin(),order.end(),0);
  sort(order.begin(),order.end(),[&](int c,int d){return size(s.dom[c])<size(s.dom[d]);});
  for(int c:order){vector<char>seen(N);if(!augment(c,s,at,seen))return false;}
  // Compress matched site->face arcs. All edges in an alternating cycle survive.
  vector<vector<int>>adj(N);for(int c=0;c<N;c++){Mask m=s.dom[c];while(m){int p=first(m);m&=m-1;adj[c].push_back(at[p]);}}
  vector<int>idx(N,-1),low(N),component(N,-1),stack;vector<char>on(N);int tick=0,ncomp=0;
  function<void(int)>visit=[&](int v){idx[v]=low[v]=tick++;stack.push_back(v);on[v]=1;
   for(int w:adj[v])if(idx[w]<0){visit(w);low[v]=min(low[v],low[w]);}else if(on[w])low[v]=min(low[v],idx[w]);
   if(low[v]==idx[v]){while(true){int w=stack.back();stack.pop_back();on[w]=0;component[w]=ncomp;if(w==v)break;}ncomp++;}
  };
  for(int c=0;c<N;c++)if(idx[c]<0)visit(c);
  for(int c=0;c<N;c++){Mask m=s.dom[c],keep=0;while(m){int p=first(m);m&=m-1;if(at[p]==c||component[c]==component[at[p]])keep|=bit(p);}hallcuts+=size(s.dom[c])-size(keep);if(!narrow(s,c,keep))return false;}
  return true;
 }
 Letters rotate(Letters q,int k){k%=A;return k?((q<<k)&letters)|(q>>(A-k)):q;}
 Letters add(Letters x,Letters y){Letters out=0;while(y){int k=__builtin_ctz(y);y&=y-1;out|=rotate(x,k);}return out;}
 bool naming(State&s){
  for(int b=0;b<B;b++)for(int t=0;t<(int)cipher[b].size();t++){
   int lo=max(0,t-3),n=t-lo+1;
   if(s.obs[b][t]==bankmask){bool full=false;for(int j=lo;j<=t;j++)if(s.q[b][j]==letters)full=true;if(full)continue;}
   Letters index=0;for(int a=0;a<A;a++)if(s.obs[b][t]&bit(bank[a]))index|=Letters(1)<<a;
   vector<Letters>pre(n+1,1),suf(n+1,1);
   for(int i=0;i<n;i++)pre[i+1]=add(pre[i],s.q[b][lo+i]);
   for(int i=n-1;i>=0;i--)suf[i]=add(s.q[b][lo+i],suf[i+1]);
   Letters possible=rotate(pre[n],min(t,3))&index;if(!possible)return false;Mask sites=0;
   for(int a=0;a<A;a++)if(possible&(Letters(1)<<a))sites|=bit(bank[a]);
   if(!no(s,b,t,sites))return false;
   for(int i=0;i<n;i++){Letters other=add(pre[i],suf[i+1]),q=s.q[b][lo+i],keep=0;
    while(q){int a=__builtin_ctz(q);q&=q-1;if(rotate(other,a+min(t,3))&possible)keep|=Letters(1)<<a;}
    if(!nq(s,b,lo+i,keep))return false;
   }
  }return true;
 }
 Mask rotleft(Mask m){return ((m<<1)&all)|(m>>(N-1));}
 Mask rotright(Mask m){return (m>>1)|((m&1)<<(N-1));}
 Mask swapmask(Mask m,int a){
  for(auto [x,y]:pairs[a])if(bool(m&bit(x))!=bool(m&bit(y)))m^=bit(x)|bit(y);
  return m;
 }
 Mask fexact(Mask m,int a){return swapmask(rotright(m),a);}
 Images& images(Letters q){
  auto it=cache.find(q);if(it!=cache.end())return it->second;
  if(cache.size()>4096)cache.clear();
  Images v;v.f.assign(N,0);v.b.assign(N,0);
  Letters rem=q;while(rem){int a=__builtin_ctz(rem);rem&=rem-1;for(int p=0;p<N;p++){v.f[p]|=bit(forward[a][p]);v.b[p]|=bit(backward[a][p]);}}
  return cache.emplace(q,std::move(v)).first->second;
 }
 Mask image(Mask m,Letters q,bool back){
  if(!(q&(q-1))){int a=__builtin_ctz(q);return back?rotleft(swapmask(m,a)):fexact(m,a);}
  auto&tab=images(q);auto&row=back?tab.b:tab.f;Mask out=0;
  while(m){int p=first(m);m&=m-1;out|=row[p];}return out;
 }
 bool paths(State&s){
  pathpasses++;
  for(int b=0;b<B;b++){
   if(expired())return false;
   int k=s.plain[b].size(),len=cipher[b].size();if(k==len)continue;
   vector<int>inv(N);for(int p=0;p<N;p++)inv[s.perm[b][p]]=p;
   for(int c=0;c<N;c++){
    auto&where=positions[b][c];if(where.empty()||where.back()<k)continue;
    int end=where.back();prefixskips+=k;vector<Mask>f(end-k+1);
    Mask m=s.dom[c],reach=0;while(m){int p=first(m);m&=m-1;reach|=bit(inv[p]);}
    if(cipher[b][k]==c)reach&=s.obs[b][k];if(!reach)return false;f[0]=reach;
    for(int t=k;t<end;t++){
     reach=t<3?rotright(reach):image(reach,s.q[b][t-3],false);
     if(cipher[b][t+1]==c)reach&=s.obs[b][t+1];if(!reach)return false;f[t+1-k]=reach;pathsteps++;
    }
    Mask back=f.back();if(!no(s,b,end,back))return false;
    for(int t=end-1;t>=k;t--){
     Mask after=back;Letters q=t<3?0:s.q[b][t-3];
     if(t>=3&&(q&(q-1))){
      // A site outside all swap supports preserves its rotated location for every action.
      Mask r=rotright(f[t-k]);
      if(!(r&after&~support)){
       Letters keep=0,rem=q;while(rem){int a=__builtin_ctz(rem);rem&=rem-1;if(fexact(f[t-k],a)&after)keep|=Letters(1)<<a;}
       int before=__builtin_popcount(q);if(!nq(s,b,t-3,keep))return false;actioncuts+=before-__builtin_popcount(s.q[b][t-3]);q=s.q[b][t-3];
      }
     }
     back=(t<3?rotleft(after):image(after,q,true))&f[t-k];if(!back)return false;
     if(cipher[b][t]==c&&!no(s,b,t,back))return false;pathsteps++;
    }
    Mask initial=0;while(back){int p=first(back);back&=back-1;initial|=bit(s.perm[b][p]);}
    if(!narrow(s,c,initial))return false;
   }
  }return true;
 }
 int propagate(State&s,int&choice){
  do{
   if(expired())return -1;
   uint64_t before=cuts;int oldlen=0;for(auto&v:s.plain)oldlen+=v.size();
   if(!nogoods(s)||!alldiff(s)||!naming(s))return -1;
   bool changed=true;while(changed){changed=false;
    for(int b=0;b<B;b++){
     int t=s.plain[b].size();if(t==(int)cipher[b].size())continue;int c=cipher[b][t],shift=0;
     for(int j=max(0,t-3);j<t;j++)shift+=s.plain[b][j]+1;
     Mask possible=0;Letters q=s.q[b][t];while(q){int a=__builtin_ctz(q);q&=q-1;int site=bank[(a+shift)%A];if(s.obs[b][t]&bit(site))possible|=bit(s.perm[b][site]);}
     if(!narrow(s,c,possible))return -1;
     if(one(s.dom[c])){
      int original=first(s.dom[c]),site=invfind(s.perm[b],original);if(bi[site]<0)return -1;int a=(bi[site]-shift)%A;if(a<0)a+=A;
      if(!nq(s,b,t,Letters(1)<<a)||!no(s,b,t,bit(site)))return -1;
      s.plain[b].push_back(a);vector<int>next(N);
      for(int p=0;p<N;p++)next[p]=s.perm[b][((t>=3?T[s.plain[b][t-3]*N+p]:p)+1)%N];
      s.perm[b]=std::move(next);changed=true;
     }
    }
   }
   int traced=0;for(auto&v:s.plain)traced+=v.size();if(traced>deepest){deepest=traced;best=s.plain;}
   if(!paths(s)||!naming(s))return -1;
   if(cuts==before&&traced==oldlen)break;
  }while(true);
  choice=-1;int bestsize=N+1,bestscore=-1;
  vector<int>front(N);for(int b=0;b<B;b++){int t=s.plain[b].size();if(t<(int)cipher[b].size())front[cipher[b][t]]++;}
  for(int c=0;c<N;c++)if(front[c]){
   int sz=size(s.dom[c]),score=1000*front[c]+frequency[c];if(sz<bestsize||(sz==bestsize&&score>bestscore)){bestsize=sz;bestscore=score;choice=c;}
  }
  if(choice<0)for(int c=0;c<N;c++)if(!one(s.dom[c])&&size(s.dom[c])<bestsize){choice=c;bestsize=size(s.dom[c]);}
  return choice<0?1:0;
 }
 int invfind(const vector<int>&p,int c){return find(p.begin(),p.end(),c)-p.begin();}
 bool nogoods(State&s){
  for(const auto&cl:learned){
   int unassigned=0;Lit unit{-1,-1};bool satisfied=false;
   for(auto l:cl){if(!(s.dom[l.c]&bit(l.p))){satisfied=true;break;}
    if(!one(s.dom[l.c])){unassigned++;unit=l;}}
   if(satisfied)continue;if(!unassigned)return false;
   if(unassigned==1&&!narrow(s,unit.c,s.dom[unit.c]&~bit(unit.p)))return false;
  }return true;
 }
 bool replay(const vector<Lit>&core){
  replaycalls++;auto tic=chrono::steady_clock::now();
  State s=root;bool immediate=false;
  for(auto l:core){if(!(s.dom[l.c]&bit(l.p))){immediate=true;break;}s.dom[l.c]=bit(l.p);}
  int olddeep=deepest,c=-1;auto oldbest=best;
  bool bad=immediate||propagate(s,c)<0;
  deepest=olddeep;best=std::move(oldbest);
  replayseconds+=chrono::duration<double>(chrono::steady_clock::now()-tic).count();
  return bad&&!timeout;
 }
 bool analyse(vector<Lit>&core){
  core=decisions;
  // All earlier clauses are already root-certified. No current branch state is used.
  if(!replay(core)){if(timeout)return false;throw runtime_error("conflict root replay failed");}
  for(size_t i=0;i<core.size();){
   auto trial=core;trial.erase(trial.begin()+i);
   if(replay(trial))core=std::move(trial);else i++;
   if(timeout)return false;
  }
  // Explicit final proof of the exact clause that will be retained.
  if(!replay(core)){if(timeout)return false;throw runtime_error("learned clause certification failed");}
  proofuses+=learned.size();return true;
 }
 bool search(State s){
  vector<State>saved;phase.assign(N,-1);clausehist.assign(N+1,0);jumphist.assign(N+1,0);
  while(!expired()){
   nodes++;int depth=decisions.size();decisiondepth=max(decisiondepth,depth);
   int c=-1,status=propagate(s,c);if(timeout)return false;
   if(status<0){
    conflicts++;vector<Lit>core;if(!analyse(core))return false;
    learned.push_back(core);learnedlits+=core.size();clausehist[core.size()]++;
    if(core.empty())return false;
    vector<int>levels;for(auto l:core)for(int i=0;i<depth;i++)if(decisions[i].c==l.c&&decisions[i].p==l.p)levels.push_back(i+1);
    sort(levels.begin(),levels.end());int target=levels.size()>1?levels[levels.size()-2]:0;
    if(target>=depth)throw runtime_error("nonasserting learned clause");
    uint64_t dist=depth-target;jumps++;jumpsum+=dist;maxjump=max(maxjump,dist);jumphist[dist]++;
    s=saved[target];decisions.resize(target);saved.resize(target+1);
    if(++sincerestart>=restartlimit){s=root;decisions.clear();saved.clear();restarts++;sincerestart=0;restartlimit=uint64_t(restartlimit*1.5)+1;}
    continue;
   }
   if(status==1){
    vector<int>d(N);for(int f=0;f<N;f++)d[first(s.dom[f])]=f;witnesses++;
    if(selectedD.empty()){selectedD=d;selected=s.plain;}
    if(!enumerate)return true;
    allD.push_back(d);vector<Lit>block;for(int f=0;f<N;f++)if(!one(root.dom[f]))block.push_back({f,first(s.dom[f])});
    learned.push_back(block);s=root;decisions.clear();saved.clear();continue;
   }
   if((int)saved.size()<=depth)saved.push_back(s);else saved[depth]=s;
   int p=(phase[c]>=0&&(s.dom[c]&bit(phase[c])))?phase[c]:first(s.dom[c]);
   phase[c]=p;decisions.push_back({c,p});s.dom[c]=bit(p);branches++;
  }return false;
 }
 void solve(istream&in){
  int en;in>>N>>A>>B>>cap>>en;enumerate=en;all=(Mask(1)<<N)-1;letters=(Letters(1)<<A)-1;bank.resize(A);bi.assign(N,-1);bankmask=0;
  for(int a=0;a<A;a++){in>>bank[a];bi[bank[a]]=a;bankmask|=bit(bank[a]);}
  State s;s.dom.assign(N,0);Mask available=all;for(int p=0;p<N;p++){int c;in>>c;if(c>=0){s.dom[c]=bit(p);available&=~bit(p);}}
  for(int c=0;c<N;c++)if(!s.dom[c])s.dom[c]=available;
  T.resize(A*N);for(int&v:T)in>>v;pairs.resize(A);forward.assign(A,vector<int>(N));backward=forward;
  for(int a=0;a<A;a++)for(int p=0;p<N;p++){if(T[a*N+p]!=p){support|=bit(p);if(T[a*N+p]>p)pairs[a].push_back({p,T[a*N+p]});}forward[a][p]=T[a*N+(p+N-1)%N];backward[a][p]=(T[a*N+p]+1)%N;}
  cipher.resize(B);positions.resize(B,vector<vector<int>>(N));frequency.assign(N,0);
  for(int b=0;b<B;b++){int len;in>>len;cipher[b].resize(len);for(int t=0;t<len;t++){int c;in>>c;cipher[b][t]=c;positions[b][c].push_back(t);frequency[c]++;}}
  s.plain.resize(B);best.resize(B);s.perm.assign(B,vector<int>(N));for(auto&v:s.perm)iota(v.begin(),v.end(),0);
  s.q.resize(B);s.obs.resize(B);for(int b=0;b<B;b++){s.q[b].assign(cipher[b].size(),letters);s.obs[b].assign(cipher[b].size(),bankmask);}
  start=chrono::steady_clock::now();root=s;search(std::move(s));
 }
 void output(ostream&o){
  struct rusage rss;getrusage(RUSAGE_SELF,&rss);o<<"{\"peak_rss_bytes\":"<<rss.ru_maxrss<<",";
  auto vec=[&](const vector<int>&v){o<<'[';for(size_t i=0;i<v.size();i++){if(i)o<<',';o<<v[i];}o<<']';};
  auto vv=[&](const vector<vector<int>>&v){o<<'[';for(size_t i=0;i<v.size();i++){if(i)o<<',';vec(v[i]);}o<<']';};
  o<<"\"learned_clauses\":"<<accumulate(clausehist.begin(),clausehist.end(),uint64_t(0))<<",\"stored_clauses\":"<<learned.size()<<",\"learned_literals\":"<<learnedlits<<",\"replay_calls\":"<<replaycalls<<",\"replay_seconds\":"<<replayseconds<<",\"restarts\":"<<restarts<<",\"backjumps\":"<<jumps<<",\"backjump_sum\":"<<jumpsum<<",\"backjump_max\":"<<maxjump<<",\"clause_hist\":[";
  for(size_t i=0;i<clausehist.size();i++){if(i)o<<',';o<<clausehist[i];}o<<"],\"jump_hist\":[";
  for(size_t i=0;i<jumphist.size();i++){if(i)o<<',';o<<jumphist[i];}o<<"],\"status\":\""<<(timeout?"UNKNOWN":witnesses?"SAT":"UNSAT")<<"\",\"nodes\":"<<nodes<<",\"seconds\":"<<elapsed()<<",\"deepest\":"<<deepest<<",\"decision_depth\":"<<decisiondepth<<",\"witnesses\":"<<witnesses<<",\"cuts\":"<<cuts<<",\"path_passes\":"<<pathpasses<<",\"conflicts\":"<<conflicts<<",\"branches\":"<<branches<<",\"hall_cuts\":"<<hallcuts<<",\"letter_cuts\":"<<lettercuts<<",\"action_letter_cuts\":"<<actioncuts<<",\"prefix_steps_skipped\":"<<prefixskips<<",\"path_steps\":"<<pathsteps<<",\"D\":";vec(selectedD);o<<",\"plaintext\":";vv(selectedD.empty()?best:selected);o<<",\"all_D\":";vv(allD);o<<"}\n";
 }
};
int main(int argc,char**argv){if(argc!=3)return 2;ifstream in(argv[1]);ofstream out(argv[2]);Solver s;s.solve(in);s.output(out);}
