// Step973: free naming + exact prefix constraints; one thread, legality only.
#include "mtn973_rules.cpp"
#include <chrono>
#include <functional>
#include <unordered_map>
#include <set>
#include <cstring>
using Clock=std::chrono::steady_clock;
using Emit=void(*)(const int*,const int*,const int*,int);
struct Search {
 int N,A,rule,B,total,domain; const int *ct,*known,*allow,*ties;
 int len[9],off[9],plen[9],w[6],q[83],occ[83],bank[83],pt[1027],depth[9]={};
 int radix[6];bool support[83]={};vector<int> supports[2];
 uint64_t nodes=0,phaseA=0,phaseB=0,leaves=0,bindings=0,rejects=0,maxnodes;
 int maxhits;bool capped=false,hitcap=false;double cap;Clock::time_point start;Emit emit;
 unordered_map<uint64_t,array<unsigned char,83>> cache;
 vector<pair<int,int>> events;
 bool tick(){if(capped||hitcap)return false;nodes++;if(nodes>maxnodes||((nodes&255)==1&&chrono::duration<double>(Clock::now()-start).count()>=cap)){capped=true;return false;}return true;}
 unsigned need(int a){if(rule==2)return 63;unsigned m=1u<<(a%6);if(rule==0||rule==5)m|=1u<<((a+1)%6);if(rule==4)m|=1;return m;}
 const array<unsigned char,83>& swaps(int a){
  unsigned req=need(a);uint64_t id=a;for(int j=0;j<6;j++)if(req&(1u<<j))id=id*32+w[j];
  auto it=cache.find(id);if(it!=cache.end())return it->second;
  array<unsigned char,83> z;for(int p=0;p<N;p++)z[p]=p;
  for(auto&s:supports){if(s.size()<2)continue;auto v=ordering(rule,s.size(),a,w);for(int j=0;j+1<(int)s.size()&&j<6;j+=2)swap(z[s[v[j]]],z[s[v[j+1]]]);}
  return cache.emplace(id,z).first->second;
 }
 template<class F>void bind(unsigned mask,unsigned req,F cont){
  if(!tick())return;unsigned missing=req&~mask;
  if(!missing){cont(mask);return;}
  int chosen=-1;for(int j=0;j<6;j++)if(missing&(1u<<j))if(chosen<0||radix[j]<radix[chosen])chosen=j;
  for(int x=0;x<radix[chosen]&&!capped&&!hitcap;x++){w[chosen]=x;bindings++;bind(mask|(1u<<chosen),req,cont);}w[chosen]=0;
 }
 // Trace a current reader backwards to its initial site. Returns missing mask.
 unsigned backward(int b,int t,int a,unsigned mask,int&site){
  int shift=0;for(int s=max(0,t-3);s<t;s++)shift+=pt[off[b]+s]+1;site=N*((a+shift)%A)/A;
  for(int s=t-1;s>=0;s--){if(s>=3&&support[site]){int delayed=pt[off[b]+s-3];unsigned missing=need(delayed)&~mask;if(missing)return missing;site=swaps(delayed)[site];}site=(site+1)%N;}return 0;
 }
 unsigned forward(int b,int t,int initial,unsigned mask,int&site){
  site=initial;for(int s=0;s<t;s++){site=(site+N-1)%N;if(s>=3&&support[site]){int delayed=pt[off[b]+s-3];unsigned missing=need(delayed)&~mask;if(missing)return missing;site=swaps(delayed)[site];}}return 0;
 }
 bool permitted(int c,int p){return !allow||allow[c*N+p];}
 void prefix(unsigned mask){
  if(!tick())return;phaseA++;fill(q,q+N,-1);fill(occ,occ+N,-1);
  for(auto [b,t]:events){int a=known[off[b]+t],c=ct[off[b]+t],site;
   unsigned missing=backward(b,t,a,mask,site);if(missing){bind(mask,missing,[&](unsigned m){prefix(m);});return;}
   if(!permitted(c,site)||(q[c]>=0&&q[c]!=site)||(occ[site]>=0&&occ[site]!=c)){rejects++;return;}q[c]=site;occ[site]=c;
  }
  continuation(0,0,mask);
 }
 bool complete_matching(int c){
  while(c<N&&q[c]>=0)c++;if(c==N)return true;
  for(int p=0;p<N;p++)if(occ[p]<0&&permitted(c,p)){q[c]=p;occ[p]=c;if(complete_matching(c+1))return true;q[c]=-1;occ[p]=-1;}return false;
 }
 void emit_completions(int c){
  while(c<N&&q[c]>=0)c++;if(c==N){leaves++;emit(w,q,pt,total);if(maxhits>0&&leaves>=(uint64_t)maxhits)hitcap=true;return;}
  for(int p=0;p<N&&!capped&&!hitcap;p++)if(occ[p]<0&&permitted(c,p)){q[c]=p;occ[p]=c;emit_completions(c+1);q[c]=-1;occ[p]=-1;}
 }
 void leaf(unsigned mask){
  // Bind unused action entries as well: all nominal keys in reduced controls;
  // production canonical residues represent a proved action-equivalent class.
  if(mask!=63){bind(mask,63,[&](unsigned m){leaf(m);});return;}
  int saveq[83],saveocc[83];copy(q,q+N,saveq);copy(occ,occ+N,saveocc);
  if(N<83)emit_completions(0);else if(complete_matching(0)){leaves++;emit(w,q,pt,total);if(maxhits>0&&leaves>=(uint64_t)maxhits)hitcap=true;}
  copy(saveq,saveq+N,q);copy(saveocc,saveocc+N,occ);
 }
 void continuation(int t,int b,unsigned mask){
  if(!tick())return;phaseB++;
  while(t<1027&&(b>=B||t>=len[b])){if(++b>=B){b=0;t++;}}
  int longest=*max_element(len,len+B);if(t>=longest){leaf(mask);return;}
  int index=off[b]+t,c=ct[index],want=known[index];
  if(ties&&ties[index]>=0){int a=pt[ties[index]];if(want>=0&&want!=a)return;want=a;}
  auto next=[&](int a,unsigned m){pt[off[b]+t]=a;depth[b]=max(depth[b],t+1);int nb=b+1,nt=t;if(nb==B){nb=0;nt++;}continuation(nt,nb,m);};
  if(q[c]>=0){int site;unsigned missing=forward(b,t,q[c],mask,site);
   if(missing){bind(mask,missing,[&](unsigned m){continuation(t,b,m);});return;}
   int ix=bank[site];if(ix<0)return;int shift=0;for(int s=max(0,t-3);s<t;s++)shift+=pt[off[b]+s]+1;
   int a=positive(ix-shift,A);if(want<0||a==want)next(a,mask);return;
  }
  for(int a=0;a<A&&!capped&&!hitcap;a++)if(want<0||a==want)choose(t,b,c,a,mask,next);
 }
 template<class F>void choose(int t,int b,int c,int a,unsigned mask,F next){
  if(!tick())return;int site;unsigned missing=backward(b,t,a,mask,site);
  if(missing){bind(mask,missing,[&](unsigned m){choose(t,b,c,a,m,next);});return;}
  if(occ[site]>=0||!permitted(c,site))return;q[c]=site;occ[site]=c;next(a,mask);q[c]=-1;occ[site]=-1;
 }
};
extern "C" void search973(int N,int A,int rule,int B,const int*l,const int*ct,const int*known,const int*allowed,const int*ties,int domain,int canonical,double cap,uint64_t maxnodes,int maxhits,Emit emit,uint64_t*stats,int*depth){
 Search s;s.N=N;s.A=A;s.rule=rule;s.B=B;s.ct=ct;s.known=known;s.allow=allowed;s.ties=ties;s.domain=domain;s.cap=cap;s.maxnodes=maxnodes;s.maxhits=maxhits;s.emit=emit;s.start=Clock::now();s.total=0;
 fill(s.w,s.w+6,0);fill(s.bank,s.bank+N,-1);for(int a=0;a<A;a++)s.bank[N*a/A]=a;
 for(int a=0;a<min(A,14);a++)s.supports[0].push_back(N*a/A);
 for(int p=0;p<N&&s.supports[1].size()<13;p++)if(s.bank[p]<0)s.supports[1].push_back(p);
 for(auto&v:s.supports)for(int p:v)s.support[p]=true;
 for(int j=0;j<6;j++){int period=rule==1?12:rule==2?(j<3?3:4):rule==3?13:rule==4?16:domain;s.radix[j]=canonical?min(domain,period):domain;}
 bool possible=true;int longest=0;
 for(int b=0;b<B;b++){s.off[b]=s.total;s.len[b]=l[b];s.total+=l[b];longest=max(longest,l[b]);s.plen[b]=0;while(s.plen[b]<l[b]&&known[s.off[b]+s.plen[b]]>=0)s.plen[b]++;for(int t=s.plen[b];t<l[b];t++)if(known[s.off[b]+t]>=0)possible=false;for(int t=0;t<l[b];t++){s.pt[s.off[b]+t]=known[s.off[b]+t];if(t&&ct[s.off[b]+t]==ct[s.off[b]+t-1])possible=false;}}
 // Identical known plaintext paths yield an identical emitted position. Dedup
 // them but check every ciphertext occurrence before removing shared work.
 set<vector<int>> seen;unordered_map<string,int> expected;
 for(int t=0;t<longest;t++)for(int b=0;b<B;b++)if(t<s.plen[b]){
  vector<int> key(known+s.off[b],known+s.off[b]+t+1);string k;for(int a:key)k.push_back(char(a));auto it=expected.find(k);int c=ct[s.off[b]+t];if(it!=expected.end()&&it->second!=c)possible=false;expected[k]=c;
  key.push_back(c);if(seen.insert(key).second)s.events.push_back({b,t});
 }
 // Phase A consistency on every crib-covered endpoint in a component.
 if(ties){int value[1027];fill(value,value+s.total,-1);for(int i=0;i<s.total;i++)if(known[i]>=0){int root=ties[i]<0?i:ties[i];if(value[root]>=0&&value[root]!=known[i])possible=false;value[root]=known[i];}}
 if(possible)s.prefix(0);
 stats[0]=s.nodes;stats[1]=s.phaseA;stats[2]=s.phaseB;stats[3]=s.leaves;stats[4]=s.bindings;stats[5]=s.rejects;stats[6]=s.capped;stats[7]=s.hitcap;stats[8]=s.events.size();stats[9]=s.cache.size();copy(s.depth,s.depth+B,depth);
}
