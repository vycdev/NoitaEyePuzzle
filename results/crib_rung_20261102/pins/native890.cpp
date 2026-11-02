// LU2: supplied actions, ordered independent bank and origin; unknown initial labels.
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
 State root;vector<int>selectedD;vector<vector<int>>selected,best,allD;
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
   if(!alldiff(s)||!naming(s))return -1;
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
 bool dfs(State s,int depth){
  nodes++;if(expired())return false;decisiondepth=max(decisiondepth,depth);int c=-1,status=propagate(s,c);if(timeout)return false;
  if(status<0){conflicts++;return false;}
  if(status==1){
   vector<int>d(N);for(int c=0;c<N;c++)d[first(s.dom[c])]=c;witnesses++;
   if(selectedD.empty()){selectedD=d;selected=s.plain;}if(enumerate)allD.push_back(d);return !enumerate;
  }
  Mask m=s.dom[c];while(m){int p=first(m);m&=m-1;State child=s;child.dom[c]=bit(p);branches++;if(dfs(std::move(child),depth+1))return true;if(timeout)return false;}return false;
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
  start=chrono::steady_clock::now();root=s;
 }
 void output(ostream&o){
  auto vec=[&](const vector<int>&v){o<<'[';for(size_t i=0;i<v.size();i++){if(i)o<<',';o<<v[i];}o<<']';};
  auto vv=[&](const vector<vector<int>>&v){o<<'[';for(size_t i=0;i<v.size();i++){if(i)o<<',';vec(v[i]);}o<<']';};
  o<<"{\"status\":\""<<(timeout?"UNKNOWN":witnesses?"SAT":"UNSAT")<<"\",\"nodes\":"<<nodes<<",\"seconds\":"<<elapsed()<<",\"deepest\":"<<deepest<<",\"decision_depth\":"<<decisiondepth<<",\"witnesses\":"<<witnesses<<",\"cuts\":"<<cuts<<",\"path_passes\":"<<pathpasses<<",\"conflicts\":"<<conflicts<<",\"branches\":"<<branches<<",\"hall_cuts\":"<<hallcuts<<",\"letter_cuts\":"<<lettercuts<<",\"action_letter_cuts\":"<<actioncuts<<",\"prefix_steps_skipped\":"<<prefixskips<<",\"path_steps\":"<<pathsteps<<",\"D\":";vec(selectedD);o<<",\"plaintext\":";vv(selectedD.empty()?best:selected);o<<",\"all_D\":";vv(allD);o<<"}\n";
 }
};

#include <sstream>
struct Context{Solver s;string output;uint64_t queries=0;};
extern "C" void* ll_create(const char*file){auto*q=new Context;ifstream in(file);q->s.solve(in);return q;}
extern "C" void ll_delete(void*ptr){delete (Context*)ptr;}
extern "C" const char* ll_probe(void*ptr,const int*cp,int count){
 auto&q=*(Context*)ptr;auto&s=q.s;State state=s.root;bool bad=false;
 for(int i=0;i<count;i++){int c=cp[2*i],p=cp[2*i+1];if(!(state.dom[c]&bit(p))){bad=true;break;}state.dom[c]=bit(p);}
 int choice=-1,status=bad?-1:s.propagate(state,choice);q.queries++;
 ostringstream o;o<<"{\"status\":"<<status<<",\"timeout\":"<<(s.timeout?"true":"false")<<",\"choice\":"<<choice<<",\"queries\":"<<q.queries<<",\"deepest\":"<<s.deepest<<",\"dom\":[";
 for(int c=0;c<s.N;c++){if(c)o<<',';o<<'[';auto m=state.dom[c];bool comma=false;while(m){int p=first(m);m&=m-1;if(comma)o<<',';o<<p;comma=true;}o<<']';}o<<"],\"plaintext\":[";
 for(int b=0;b<s.B;b++){if(b)o<<',';o<<'[';for(size_t t=0;t<s.best[b].size();t++){if(t)o<<',';o<<s.best[b][t];}o<<']';}o<<"]}";q.output=o.str();return q.output.c_str();
}
