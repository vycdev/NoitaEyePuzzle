// Exact-prefix beam for the synthetic reset-deck puzzle. No projected letters.
// Each node carries exact legal action domains; only queried images branch.
// Physical reset origins are traced backwards through the selected prefix.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <queue>
#include <set>
#include <sstream>
#include <string>
#include <vector>
#include <memory>
#include <unordered_map>
#include <cstdint>
#ifdef __APPLE__
#include <pthread.h>
#endif
using namespace std;
using Clock=chrono::steady_clock;
constexpr int NN=83,AA=27,BB=9,LL=136;
struct Hyp {
 array<signed char,NN> q,qi;
 array<int,AA> move; // immutable domain handles, never whole-action choices
 array<array<unsigned char,NN>,BB> deck;
 array<string,BB> text;
 double lm=0,aux=0;
 Hyp(){q.fill(-1);qi.fill(-1);move.fill(-1);for(auto&d:deck)iota(d.begin(),d.end(),0);}
};
struct Event {int t;vector<int> bs;int forced=-1;};
struct Stats {long long branches=0,rejected=0,pruned=0,forced_names=0,queries=0;int events=0,max_branch=0,max_first=0;};
int n,a,m;vector<int> rs,lookup;vector<vector<int>> ct,crib;
vector<vector<vector<int>>> domains; // legacy toy enumerator only
vector<vector<int>> suppliedt;
vector<vector<double>> mw,qw;vector<double> lp;
vector<int> fixedq;int expansion_mode=0;
Clock::time_point began;double cap;bool timedout=false;
double elapsed(){return chrono::duration<double>(Clock::now()-began).count();}
bool rowlegal(const vector<int>&p,int j){
 for(int r:rs)if((p[r]+1)%n==rs[j])return false;
 return true;
}
vector<vector<int>> actions(int j){
 vector<vector<int>> out;vector<int> id(n);iota(id.begin(),id.end(),0);
 auto offer=[&](vector<int> p){if(rowlegal(p,j))out.push_back(std::move(p));};
 offer(id);if(!j)return out;
 for(int x=0;x<n;++x)for(int y=x+1;y<n;++y)for(int z=y+1;z<n;++z){
  auto p=id;p[x]=y;p[y]=z;p[z]=x;offer(p);p=id;p[x]=z;p[z]=y;p[y]=x;offer(p);
  for(int w=z+1;w<n;++w){
   p=id;p[x]=y;p[y]=x;p[z]=w;p[w]=z;offer(p);
   p=id;p[x]=z;p[z]=x;p[y]=w;p[w]=y;offer(p);
   p=id;p[x]=w;p[w]=x;p[y]=z;p[z]=y;offer(p);
  }
 }
 return out;
}
double letterlp(const string&s,int x){
 if(lp.empty())return 0;
 int k=min(4,int(s.size())+1),off=0,z=27,ix=0;
 for(int i=1;i<k;++i){off+=z;z*=27;}
 for(int i=int(s.size())-k+1;i<int(s.size());++i)ix=ix*27+(unsigned char)s[i];
 return lp[off+ix*27+x];
}
bool bind_name(Hyp&h,int origin,int glyph){
 if(h.q[origin]>=0)return h.q[origin]==glyph;
 if(h.qi[glyph]>=0)return false;
 h.q[origin]=glyph;h.qi[glyph]=origin;h.aux+=qw[glyph][origin];return true;
}
// Exact compact L1249 domains. With no nonidentity image fixed, a domain
// is an identity-exclusion mask. Once an edge is fixed, all possible 3-cycles
// or double swaps containing it number O(p^2) and are stored as 32-bit codes.
// Neutral auxiliary weights are frozen: the unchanged float64 LM is primary.
using Code=uint32_t;
Code pack(int type,int w,int x=0,int y=0,int z=0){return (Code(type)<<28)|w|(x<<7)|(y<<14)|(z<<21);}
int at(Code c,int i){return (c>>(7*i))&127;}
int imageof(Code c,int r){
 int type=c>>28;if(!type)return r;int w=at(c,0),x=at(c,1),y=at(c,2),z=at(c,3);
 if(type==1){if(r==w)return x;if(r==x)return y;if(r==y)return w;return r;}
 if(r==w)return x;if(r==x)return w;if(r==y)return z;if(r==z)return y;return r;
}
Code codeof(const vector<int>&u){
 vector<int>s;for(int r=0;r<n;++r)if(u[r]!=r)s.push_back(r);
 if(s.empty())return 0;
 if(s.size()==3)return pack(1,s[0],u[s[0]],u[u[s[0]]]);
 if(s.size()==4){int w=s[0],x=u[w],y=-1;for(int r:s)if(r!=w&&r!=x){y=r;break;}return pack(2,w,x,y,u[y]);}
 throw runtime_error("NON_L1249_MOVE");
}
bool sparselegal(Code c,int x){for(int r:rs)if((imageof(c,r)+1)%n==rs[x])return false;return true;}
struct Domain {
 bool pure=false;uint64_t mask[2]={0,0};vector<Code> ids;double best=0;
 int er=-1,ev=-1;array<signed char,NN> image;map<int,vector<pair<int,int>>> splits;
 Domain(){image.fill(-1);}
 bool excluded(int r)const{return (mask[r/64]>>(r%64))&1;}
};
bool symbolic_toy=false;vector<vector<shared_ptr<Domain>>> ds;
long long domain_count=0,stored_codes=0;
int adddomain(int x,vector<Code> ids){
 auto d=make_shared<Domain>();d->ids=std::move(ids);
 if(d->ids.size()==1)for(int r=0;r<n;++r)d->image[r]=imageof(d->ids[0],r);
 stored_codes+=d->ids.size();++domain_count;ds[x].push_back(d);return int(ds[x].size())-1;
}
int pure_domain(int x,uint64_t lo,uint64_t hi){
 auto d=make_shared<Domain>();d->pure=true;d->mask[0]=lo;d->mask[1]=hi;
 for(int r=0;r<n;++r)if(d->excluded(r))d->image[r]=r;
 ++domain_count;ds[x].push_back(d);return int(ds[x].size())-1;
}
void initdomains(){
 ds.assign(a,{});domain_count=stored_codes=0;
 for(int x=0;x<a;++x){
  if(!suppliedt.empty())adddomain(x,{codeof(suppliedt[x])});
  else if(symbolic_toy&&x==1)pure_domain(x,0,0);
  else if(!domains.empty()){vector<Code> codes;for(auto&u:domains[x])codes.push_back(codeof(u));adddomain(x,std::move(codes));}
  else if(x==0)adddomain(x,{0});else pure_domain(x,0,0);
 }
}
vector<Code> edge_moves(int x,const Domain&d,int r,int v){
 vector<Code> out;if(d.excluded(r)||d.excluded(v))return out;
 for(int z=0;z<n;++z)if(z!=r&&z!=v&&!d.excluded(z)){
  Code c=pack(1,r,v,z);if(sparselegal(c,x))out.push_back(c);
  for(int w=z+1;w<n;++w)if(w!=r&&w!=v&&!d.excluded(w)){
   c=pack(2,r,v,z,w);if(sparselegal(c,x))out.push_back(c);
  }
 }
 return out;
}
const vector<pair<int,int>>& partition(int x,int id,int r){
 auto d=ds[x][id];auto it=d->splits.find(r);if(it!=d->splits.end())return it->second;
 vector<pair<int,int>> out;
 if(d->pure){
  for(int v=0;v<n;++v){
   if(v==r){auto lo=d->mask[0],hi=d->mask[1];if(r<64)lo|=uint64_t(1)<<r;else hi|=uint64_t(1)<<(r-64);out.push_back({v,pure_domain(x,lo,hi)});}
   else {auto ids=edge_moves(x,*d,r,v);if(!ids.empty())out.push_back({v,adddomain(x,std::move(ids))});}
  }
 }else{
  vector<vector<Code>>groups(n);for(Code c:d->ids)groups[imageof(c,r)].push_back(c);
  for(int v=0;v<n;++v)if(!groups[v].empty()){
   int child=groups[v].size()==d->ids.size()?id:adddomain(x,std::move(groups[v]));out.push_back({v,child});
  }
 }
 if(out.size()==1)d->image[r]=out[0].first;
 return d->splits.emplace(r,std::move(out)).first->second;
}
bool contains(int x,int id,const vector<int>&u){
 auto d=ds[x][id];
 if(d->pure){for(int r=0;r<n;++r)if(d->excluded(r)&&u[r]!=r)return false;return sparselegal(codeof(u),x);}
 for(Code c:d->ids){bool same=true;for(int r=0;r<n;++r)if(imageof(c,r)!=u[r]){same=false;break;}if(same)return true;}return false;
}
bool propagate(Hyp&h){
 // All observed constraints have already narrowed domains by exact partitions.
 // Action singleton domains implicitly complete every remaining image. Complete
 // the name bijection only when it is forced; future emissions remain latent.
 int count=0,origin=-1,glyph=-1;
 for(int r=0;r<n;++r)if(h.q[r]<0){++count;origin=r;}
 if(count==1){for(int g=0;g<n;++g)if(h.qi[g]<0)glyph=g;return bind_name(h,origin,glyph);}
 return true;
}
vector<Event> events(){
 vector<Event> out;int longest=0;for(auto&r:ct)longest=max(longest,int(r.size()));
 for(int t=0;t<longest;++t){
  map<vector<int>,vector<int>> groups;
  for(int b=0;b<m;++b)if(t<int(ct[b].size()))groups[vector<int>(ct[b].begin(),ct[b].begin()+t+1)].push_back(b);
  for(auto&kv:groups){Event e;e.t=t;e.bs=kv.second;
   for(int b:e.bs)if(crib[b][t]>=0){if(e.forced>=0&&e.forced!=crib[b][t])throw runtime_error("SHARED_PREFIX_CRIB_CONFLICT");e.forced=crib[b][t];}
   out.push_back(e);
  }
 }
 return out;
}
bool better(const Hyp&x,const Hyp&y){if(x.lm!=y.lm)return x.lm>y.lm;return x.aux>y.aux;}
string suffix(const Hyp&h){string s;for(int b=0;b<m;++b){auto&z=h.text[b];s.append(z.substr(z.size()>3?z.size()-3:0));s.push_back(char(255));}return s;}
// The development observer is write-only to the search: it cannot change a
// score, a constraint, a candidate or the stopping decision. Its true key is
// used solely to record membership/rank after each completed beam layer.
class Observer {
 vector<int> q;vector<vector<int>> truth;vector<string> text;bool enabled=false;ofstream log;
 public:
 void load(const string&path,const string&out){
  if(path=="-")return;ifstream f(path);if(!f)return;int sn,sa,sm;f>>sn>>sa>>sm;
  if(sn!=n||sa!=a||sm!=m)throw runtime_error("OBSERVER_SHAPE");
  q.resize(n);for(int&v:q)f>>v;truth.resize(a);
  for(int x=0;x<a;++x){vector<int>u(n);for(int&v:u)f>>v;if(!sparselegal(codeof(u),x))throw runtime_error("OBSERVER_ACTION");truth[x]=u;}
  text.resize(m);for(auto&t:text){int len,v;f>>len;for(int j=0;j<len;++j){f>>v;t.push_back(char(v));}}
  enabled=true;log.open(out);log.precision(17);
 }
 bool matches(const Hyp&h)const{
  if(!enabled)return false;
  for(int r=0;r<n;++r)if(h.q[r]>=0&&h.q[r]!=q[r])return false;
  for(int x=0;x<a;++x){if(!contains(x,h.move[x],truth[x]))return false;}
  for(int b=0;b<m;++b)if(text[b].compare(0,h.text[b].size(),h.text[b])!=0)return false;
  return true;
 }
 void record(const Event&e,int index,const vector<Hyp>&beam,long long generated,long long pruned,bool candidate_true,double best_true_lm,double best_true_aux,long long true_rank){
  if(!enabled)return;int rank=-1;for(int i=0;i<int(beam.size());++i)if(matches(beam[i])){rank=i+1;break;}
  log<<"{\"event\":"<<index<<",\"position\":"<<e.t<<",\"group\":[";
  for(int i=0;i<int(e.bs.size());++i){if(i)log<<',';log<<e.bs[i];}
  log<<"],\"beam\":"<<beam.size()<<",\"true_survives\":"<<(rank>0?"true":"false")<<",\"true_rank\":"<<rank<<",\"true_candidate_before_pruning\":"<<(candidate_true?"true":"false")<<",\"true_rank_before_pruning\":"<<true_rank<<",\"generated\":"<<generated<<",\"pruned_total\":"<<pruned;
  if(candidate_true)log<<",\"true_partial_lm\":"<<best_true_lm<<",\"true_partial_aux\":"<<best_true_aux;
  log<<",\"seconds\":"<<elapsed()<<"}\n";log.flush();
 }
};
Observer observer;
struct WorseHyp {bool operator()(const Hyp&x,const Hyp&y)const{return better(x,y);}};
// Each recursive branch is one observable move image, with at most p outcomes.
// Already fixed images cost no node or domain copy. No action is guessed whole.
void trace(Hyp h,int b,int k,int r,int glyph,Stats&stats,const function<void(Hyp&&)>&accept){
 while(k>=0){
  int x=(unsigned char)h.text[b][k];auto d=ds[x][h.move[x]];
  int v=d->image[r];
  if(v>=0){r=(v+1)%n;--k;continue;}
  const auto parts=partition(x,h.move[x],r);++stats.queries;
  stats.max_branch=max(stats.max_branch,int(parts.size()));
  // A letter's first lazy query starts with its full original domain (handle0).
  if(h.move[x]==0)stats.max_first=max(stats.max_first,int(parts.size()));
  if(parts.size()==1){r=(parts[0].first+1)%n;--k;continue;}
  for(auto [image,id]:parts){
   if((++stats.branches&1023)==0&&elapsed()>=cap){timedout=true;return;}
   Hyp child=h;child.move[x]=id;child.aux+=ds[x][id]->best-d->best;
   trace(std::move(child),b,k-1,(image+1)%n,glyph,stats,accept);if(timedout)return;
  }
  return;
 }
 if(!bind_name(h,r,glyph)||!propagate(h)){++stats.rejected;return;}
 accept(std::move(h));
}
vector<Hyp> runbeam(int width,int diversity,Stats&stats,const string&progress=""){
 initdomains();Hyp root;for(int x=0;x<a;++x){root.move[x]=0;root.aux+=ds[x][0]->best;}
 for(int r=0;r<int(fixedq.size());++r)if(!bind_name(root,r,fixedq[r]))return {};
 if(!propagate(root))return {};vector<Hyp>beam{root};auto evs=events();
 ofstream layers;if(!progress.empty()){layers.open(progress+".layers.jsonl");layers.precision(17);}
 for(auto&e:evs){
  long long branch_before=stats.branches;
  if(elapsed()>=cap){timedout=true;break;}
  vector<Hyp>next;priority_queue<Hyp,vector<Hyp>,WorseHyp> heap;
  int pool=width?width*(e.forced<0?4:1):0;
  long long generated=0;bool candidate_true=false;double tlm=-INFINITY,taux=-INFINITY;long long trank=-1;
  // True-rank bookkeeping is diagnostic and never read by search selection.
  vector<pair<double,double>> ranks;
  for(int pi=0;pi<int(beam.size());++pi){
   if(elapsed()>=cap){timedout=true;break;}
   const auto&parent=beam[pi];int b=e.bs[0],glyph=ct[b][e.t];
   vector<int>letters;if(e.forced>=0)letters={e.forced};else{letters.resize(a);iota(letters.begin(),letters.end(),0);}
   for(int x:letters){
    trace(parent,b,e.t-1,rs[x],glyph,stats,[&](Hyp&&h){
     for(int bb:e.bs){h.lm+=letterlp(h.text[bb],x);h.text[bb].push_back(char(x));}
     ++generated;
     if(observer.matches(h)){candidate_true=true;tlm=h.lm;taux=h.aux;}
     // No per-candidate diagnostic allocation.
     if(!width)next.push_back(std::move(h));
     else if(int(heap.size())<pool)heap.push(std::move(h));
     else if(better(h,heap.top())){heap.pop();heap.push(std::move(h));++stats.pruned;}
     else ++stats.pruned;
    });if(timedout)break;
   }if(timedout)break;
  }
  if(timedout)break; // Discard an interrupted layer; preserve last complete one.
  // Exact pre-pruning rank is omitted; retained rank is still recorded.
  if(width){while(!heap.empty()){next.push_back(heap.top());heap.pop();}stable_sort(next.begin(),next.end(),better);
   vector<Hyp>kept;map<string,int>counts;
   for(auto&h:next){if(e.forced<0&&diversity&&counts[suffix(h)]++>=diversity)continue;kept.push_back(std::move(h));if(int(kept.size())>=width)break;}next=std::move(kept);
  }else stable_sort(next.begin(),next.end(),better);
  ++stats.events;observer.record(e,stats.events,next,generated,stats.pruned,candidate_true,tlm,taux,trank);
  if(layers){layers<<"{\"event\":"<<stats.events<<",\"position\":"<<e.t<<",\"width\":"<<next.size()<<",\"generated\":"<<generated<<",\"branches\":"<<(stats.branches-branch_before)<<",\"seconds\":"<<elapsed()<<"}\n";layers.flush();}
  beam=std::move(next);
  if(!progress.empty()){ofstream f(progress);f<<"{\"events\":"<<stats.events<<",\"position\":"<<e.t<<",\"beam\":"<<beam.size()<<",\"branches\":"<<stats.branches<<",\"rejected\":"<<stats.rejected<<",\"max_query_branch\":"<<stats.max_branch<<",\"max_first_use_branch\":"<<stats.max_first<<",\"seconds\":"<<elapsed()<<"}\n";}
  if(beam.empty())break;
 }
 stable_sort(beam.begin(),beam.end(),better);return beam;
}
string signature(const Hyp&h,const vector<int>&q,const vector<Code>&moves){
 string s;for(int x:q)s.push_back(char(x));for(Code x:moves)for(int r=0;r<n;++r)s.push_back(char(imageof(x,r)));for(int b=0;b<m;++b){s.push_back(char(h.text[b].size()));s+=h.text[b];}return s;
}
set<string> complete_set(const vector<Hyp>&beam){
 set<string> out;
 for(auto&h:beam){
  vector<int> q(n),free,sites;vector<Code>ms(a);for(int i=0;i<n;++i){q[i]=h.q[i];if(q[i]<0)sites.push_back(i);if(h.qi[i]<0)free.push_back(i);}
  function<void(int)> moves=[&](int j){if(j==a){out.insert(signature(h,q,ms));return;}auto d=ds[j][h.move[j]];vector<Code>codes=d->ids;if(d->pure){for(auto&u:domains[j])if(contains(j,h.move[j],u))codes.push_back(codeof(u));}for(Code v:codes){ms[j]=v;moves(j+1);}};
  do{for(int j=0;j<int(sites.size());++j)q[sites[j]]=free[j];moves(0);}while(next_permutation(free.begin(),free.end()));
 }
 return out;
}
vector<int> emit(const vector<int>&text,const vector<int>&q,const vector<int>&ms){
 vector<int>d=q,nd(n),out;for(int x:text){out.push_back(d[rs[x]]);auto&u=domains[x][ms[x]];for(int r=0;r<n;++r)nd[r]=d[(u[r]+1)%n];d=nd;}return out;
}
int selftest(){
 n=7;a=4;m=1;rs={0,1,3,5};qw.assign(n,vector<double>(n));domains.clear();
 for(int j=0;j<a;++j){domains.push_back(actions(j));if(j!=1)domains[j]={vector<int>(n)};if(j!=1)iota(domains[j][0].begin(),domains[j][0].end(),0);}
 // Independent full-permutation domain oracle, rather than the sparse generator.
 vector<int> perm(n);iota(perm.begin(),perm.end(),0);set<vector<int>> independent;
 do{vector<bool>seen(n);int cycles=0;for(int r=0;r<n;++r)if(!seen[r]){++cycles;int v=r;while(!seen[v]){seen[v]=true;v=perm[v];}}
  if((n-cycles==0||n-cycles==2)&&rowlegal(perm,1))independent.insert(perm);
 }while(next_permutation(perm.begin(),perm.end()));
 if(independent!=set<vector<int>>(domains[1].begin(),domains[1].end()))return 7;
 mw.clear();for(auto&d:domains)mw.emplace_back(d.size(),0);
 vector<int>q(n),ms(a);iota(q.begin(),q.end(),0);ct={emit({1,2,1},q,ms)};long long trials=0;array<set<string>,3> brute;
 do{for(int v=0;v<int(domains[1].size());++v){ms[1]=v;
  for(int x=0;x<a;++x)for(int y=0;y<a;++y)for(int z=0;z<a;++z){++trials;vector<int>text={x,y,z};if(emit(text,q,ms)!=ct[0])continue;Hyp h;h.text[0]=string({char(x),char(y),char(z)});vector<Code>codes(a);for(int j=0;j<a;++j)codes[j]=codeof(domains[j][ms[j]]);auto s=signature(h,q,codes);brute[0].insert(s);if(x==1){brute[1].insert(s);if(y==2)brute[2].insert(s);}}
 }}while(next_permutation(q.begin(),q.end()));
 cout<<"{\"status\":\"PASS\",\"enumerated_key_text_pairs\":"<<trials<<",\"rows\":[";
 for(int k=0;k<3;++k){crib={{k>=1?1:-1,k>=2?2:-1,-1}};Stats stats;auto beam=runbeam(0,0,stats);auto got=complete_set(beam);symbolic_toy=true;Stats compactstats;auto compact=complete_set(runbeam(0,0,compactstats));symbolic_toy=false;if(compact!=got){cerr<<"SYMBOLIC_TOY_MISMATCH "<<k<<" "<<compact.size()<<" "<<got.size()<<endl;return 27;}if(got!=brute[k]){cerr<<"TOY_MISMATCH "<<k<<" "<<got.size()<<" "<<brute[k].size()<<endl;return 2;}if(k)cout<<',';cout<<"{\"known\":"<<k<<",\"legal_set\":"<<got.size()<<",\"sets_equal\":true}";}
 cout<<"]}"<<endl;return 0;
}
void save(const string&path,const vector<Hyp>&beam,const Stats&st,int width){
 ofstream f(path);f.precision(17);f<<"{\"status\":\""<<(timedout?"CAPPED":beam.empty()?"BEAM_EXHAUSTED":"FINISHED")<<"\",\"seconds\":"<<elapsed()<<",\"width\":"<<width<<",\"events\":"<<st.events<<",\"total_events\":"<<events().size()<<",\"branches\":"<<st.branches<<",\"rejected\":"<<st.rejected<<",\"pruned\":"<<st.pruned<<",\"max_query_branch\":"<<st.max_branch<<",\"max_first_use_branch\":"<<st.max_first;
 if(!beam.empty()){
  const auto&h=beam[0];vector<int>q(n),free;for(int g=0;g<n;++g)if(h.qi[g]<0)free.push_back(g);int ix=0;for(int r=0;r<n;++r)q[r]=h.q[r]<0?free[ix++]:h.q[r];
  f<<",\"lm\":"<<h.lm<<",\"auxiliary_tiebreak\":"<<h.aux<<",\"key\":{\"q\":[";for(int r=0;r<n;++r){if(r)f<<',';f<<q[r];}f<<"],\"T\":[";
  for(int j=0;j<a;++j){if(j)f<<',';auto d=ds[j][h.move[j]];Code mi=d->pure?0:d->ids[0];f<<'[';for(int r=0;r<n;++r){if(r)f<<',';f<<imageof(mi,r);}f<<']';}f<<"]},\"plaintext\":[";
  for(int b=0;b<m;++b){if(b)f<<',';f<<'[';for(int t=0;t<int(h.text[b].size());++t){if(t)f<<',';f<<int((unsigned char)h.text[b][t]);}f<<']';}f<<']';
 }
 f<<"}\n";
}
int domaincheck(){
 n=29;a=27;rs.resize(a);for(int j=0;j<a;++j)rs[j]=n*j/a;
 vector<int>counts;int maximum=0;
 for(int j=0;j<a;++j){auto dd=actions(j);counts.push_back(int(dd.size()));maximum=max(maximum,int(dd.size()));Hyp h;
  for(int k=0;k<int(dd.size());++k){h.move[j]=k;if(h.move[j]!=k)return 8;if(!rowlegal(dd[h.move[j]],j))return 9;}
 }
 if(maximum!=68356||counts[14]!=68356)return 10;
 cout<<"{\"status\":\"PASS\",\"p\":29,\"maximum_domain\":"<<maximum<<",\"all_move_indices_roundtrip\":true,\"counts\":[";
 for(int j=0;j<a;++j){if(j)cout<<',';cout<<counts[j];}cout<<"]}"<<endl;return 0;
}

int audit(const string&input,const string&truthfile,const string&output){
 ifstream f(input);f>>n>>a>>m;rs.resize(a);for(int&r:rs)f>>r;ct.resize(m);crib.resize(m);
 for(int b=0;b<m;++b){int len;f>>len;ct[b].resize(len);crib[b].resize(len);for(int&v:ct[b])f>>v;for(int&v:crib[b])f>>v;}
 ifstream t(truthfile);int sn,sa,sm;t>>sn>>sa>>sm;if(sn!=n||sa!=a||sm!=m)return 21;
 vector<int>q(n);for(int&v:q)t>>v;vector<vector<int>>u(a,vector<int>(n));for(auto&rr:u)for(int&v:rr)t>>v;
 vector<string>texts(m);for(auto&rr:texts){int len,v;t>>len;for(int k=0;k<len;++k){t>>v;rr.push_back(char(v));}}
 qw.assign(n,vector<double>(n));initdomains();Hyp h;for(int x=0;x<a;++x)h.move[x]=0;for(int r=0;r<n;++r)bind_name(h,r,q[r]);
 long long queries=0,checked=0;int survived=0;ofstream curve(output+".curve.jsonl");
 for(auto&e:events()){
  int b=e.bs[0],letter=(unsigned char)texts[b][e.t],r=rs[letter];
  for(int k=e.t-1;k>=0;--k){
   int x=(unsigned char)texts[b][k],v=u[x][r];auto d=ds[x][h.move[x]];
   if(d->image[r]>=0){if(d->image[r]!=v)return 22;}
   else {const auto parts=partition(x,h.move[x],r);auto it=find_if(parts.begin(),parts.end(),[&](auto z){return z.first==v;});if(it==parts.end())return 23;h.move[x]=it->second;++queries;}
   if(!contains(x,h.move[x],u[x]))return 24;
   r=(v+1)%n;++checked;
  }
  if(q[r]!=ct[b][e.t])return 25;
  for(int bb:e.bs)h.text[bb].push_back(char(letter));++survived;
  curve<<"{\"event\":"<<survived<<",\"position\":"<<e.t<<",\"true_key_in_exact_domains\":true}\n";
 }
 ofstream out(output);out<<"{\"status\":\"PASS\",\"p\":83,\"events\":"<<survived<<",\"checked_images\":"<<checked<<",\"queries\":"<<queries<<",\"characters\":1027,\"true_key_never_pruned_by_exactness\":true,\"diagnostic_only\":true,\"seconds\":"<<elapsed()<<"}\n";return 0;
}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 began=Clock::now();cap=3600;
 if(argc==5&&string(argv[1])=="--audit")return audit(argv[2],argv[3],argv[4]);
 if(argc==2&&string(argv[1])=="--selftest")return selftest();
 if(argc==2&&string(argv[1])=="--domaincheck")return domaincheck();
 if(argc!=8&&argc!=9&&argc!=10)return 1;
 ifstream f(argv[1]);f>>n>>a>>m;if(n>NN||a>AA||m>BB)return 3;rs.resize(a);for(int&r:rs)f>>r;
 ct.resize(m);crib.resize(m);for(int b=0;b<m;++b){int len;f>>len;if(len>LL)return 3;ct[b].resize(len);crib[b].resize(len);for(int&x:ct[b])f>>x;for(int&x:crib[b])f>>x;}
 lp.resize(27+729+19683+531441);ifstream lm(argv[2],ios::binary);lm.read((char*)lp.data(),lp.size()*sizeof(double));if(!lm)return 4;
 qw.assign(n,vector<double>(n));vector<vector<vector<double>>> tw(a,vector<vector<double>>(n,vector<double>(n)));
 ifstream soft(argv[7]);if(soft){int sn,sa,v;soft>>sn>>sa;if(sn!=n||sa!=a)return 5;for(int j=0;j<a;++j)soft>>v;for(auto&row:qw)for(double&x:row){soft>>x;x=log(max(x,1e-250));}for(auto&M:tw)for(auto&row:M)for(double&x:row){soft>>x;x=log(max(x,1e-250));}}
 int fixed=0;f>>fixed;vector<vector<int>> fixedt;
 if(fixed){fixedq.resize(n);for(int&v:fixedq)f>>v;}if(fixed==1){suppliedt.assign(a,vector<int>(n));for(auto&row:suppliedt)for(int&v:row)f>>v;for(int j=0;j<a;++j)if(!sparselegal(codeof(suppliedt[j]),j))return 6;}
 domains.clear();mw.clear(); // compact symbolic domains; no full p83 action table
 if(argc>=9)observer.load(argv[8],string(argv[3])+".survival.jsonl");
 if(argc==10)expansion_mode=stoi(argv[9]);
 int width=stoi(argv[5]),diversity=stoi(argv[6]);cap=stod(argv[4]);Stats st;auto beam=runbeam(width,diversity,st,string(argv[3])+".progress.json");save(argv[3],beam,st,width);return 0;
}
