// EMITBRANCH/1379: emission observations before prefix MRV. WIDEREFILL/1377: W4 catalogue; frozen1370 order. Based on INDEX83/1375: exact indexed refill for synthetic practice card puzzles.
// Unchanged DFS is retained as an observationally logged equal-cap control.
// Trajectory propagation adapted from tp1335_solver.cpp. Frozen1298 evaluation.
#define main frozen_1298_main
#include "tt1298_search.cpp"
#undef main
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <functional>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
#include <set>
#include <map>
#include <memory>
#include <tuple>
#include <sys/resource.h>
#include <unistd.h>
using namespace std;
// PREFIX83: 83-bit domains and compact enumeration of the same legal rows.
using Mask=unsigned __int128;
static int pc(Mask m){return __builtin_popcountll((uint64_t)m)+__builtin_popcountll((uint64_t)(m>>64));}
static int bit(Mask m){return (uint64_t)m?__builtin_ctzll((uint64_t)m):64+__builtin_ctzll((uint64_t)(m>>64));}
static ostream& operator<<(ostream& o,Mask m){string s;do{s.push_back('0'+int(m%10));m/=10;}while(m);reverse(s.begin(),s.end());return o<<s;}

struct Link{int b,f,c;};
struct Change{int v;Mask old;};
struct Stop{};
struct Solver{
 int n,a,support,states,enumlim; double cap; unsigned seed; bool restarts; bool branch_all=true;
 Mask full; vector<Mask>d; vector<Link> links;vector<vector<int>> adj;
 vector<int> queue; size_t head=0; vector<char> dirty; vector<Change> trail;
 vector<int> freq; vector<double> activity; vector<vector<int>> solutions;
 vector<int> blocked; vector<int> nodepath;
 struct Row{uint8_t len=0;array<uint8_t,4> site{},image{};Mask support=0;};
 vector<Row> catalogue;Mask reader_mask=0;
 uint64_t survivors=0,certificates=0; bool keepall=false,havebest=false,havecert=false;
 bool distinct=true; set<vector<vector<int>>> seen_text;
 uint64_t partial_text_revisits=0,invalid_suffixes=0,trace_queries=0;
 Key bestkey,certkey; Eval besteval,certeval;
 double firstcert=-1;
 vector<vector<int>> knowntext,fullcipher;
 vector<int> readers;
 bool w4=true,emit=false;
 vector<vector<int>> chosen;vector<vector<int>> prefix_states;
 uint64_t emission_branches=0,dependency_branches=0,scored_characters=0,score_calls=0,expanded_decided=0;
 int maximum_decided=0;

 void makecatalogue(){
  for(int r:readers)reader_mask|=Mask(1)<<r;
  catalogue.push_back(Row{});
  auto add=[&](initializer_list<int> sites,initializer_list<int> images){Row row;row.len=sites.size();int j=0;for(int x:sites){row.site[j++]=x;row.support|=Mask(1)<<x;}j=0;for(int x:images)row.image[j++]=x;catalogue.push_back(row);};
  if(w4){
   for(int k=2;k<=4;++k){
    vector<int> sites;
    function<void(int)> choose=[&](int first){
     if(int(sites.size())==k){auto image=sites;
      do{bool der=true;for(int j=0;j<k;++j)der&=sites[j]!=image[j];if(!der)continue;
       Row row;row.len=k;for(int j=0;j<k;++j){row.site[j]=sites[j];row.image[j]=image[j];row.support|=Mask(1)<<sites[j];}catalogue.push_back(row);
      }while(next_permutation(image.begin(),image.end()));return;
     }
     for(int v=first;v<n;++v){sites.push_back(v);choose(v+1);sites.pop_back();}
    };choose(0);
   }return;
  }
  for(int u=0;u<n;++u)for(int v=u+1;v<n;++v)for(int w=v+1;w<n;++w){
   add({u,v,w},{v,w,u});add({u,v,w},{w,u,v});
   for(int z=w+1;z<n;++z){add({u,v,w,z},{v,u,z,w});add({u,v,w,z},{w,z,u,v});add({u,v,w,z},{z,w,v,u});}
  }
 }
 bool candidate(int p,const Row& row,Mask forced){
  if((forced&~row.support)!=0)return false;
  int forbidden=(readers[p]+n-1)%n,pre=forbidden;
  for(int j=0;j<row.len;++j){if(row.image[j]==forbidden)pre=row.site[j];if(!(d[ix(p,row.site[j])]&(Mask(1)<<((row.image[j]+1)%n))))return false;}
  if(reader_mask&(Mask(1)<<pre))return false;
  return true;
 }
 bool scanned_legalfilter(int p){
  Mask forced=0;bool single=true;for(int r=0;r<n;++r){if(!(d[ix(p,r)]&(Mask(1)<<((r+1)%n))))forced|=Mask(1)<<r;single&=pc(d[ix(p,r)])==1;}
  // A fixed row can be checked directly; expanding millions of full rows is unnecessary.
  if(single){vector<int> row(n);int moved=0;for(int r=0;r<n;++r){row[r]=(bit(d[ix(p,r)])+n-1)%n;moved+=row[r]!=r;}
   if(w4){if(moved>4)return false;}
   else{if(moved!=0&&moved!=3&&moved!=4)return false;
    if(moved==4)for(int r=0;r<n;++r)if(row[row[r]]!=r)return false;}

   for(int r:readers)if((row[r]+1)%n==readers[p])return false;return true;
  }
  vector<Mask> unions(n,0);uint64_t count=0;Mask always=full;
  size_t limit=p==0?1:catalogue.size();
  for(size_t k=0;k<limit;++k){const auto& row=catalogue[k];if(!candidate(p,row,forced))continue;
   ++count;always&=row.support;for(int j=0;j<row.len;++j)unions[row.site[j]]|=Mask(1)<<((row.image[j]+1)%n);
  }
  if(!count)return false;
  for(int r=0;r<n;++r){if(!(always&(Mask(1)<<r)))unions[r]|=Mask(1)<<((r+1)%n);if(!reduce(ix(p,r),unions[r]))return false;}
  return true;
 }

 // Shared immutable row incidence lists: (touched input, image before advance).
 // Letter-specific legality remains candidate(p,row,forced), exactly as1371.
 // Audit-only exact memoization of the unchanged reference scan. No search
 // arm uses this cache. Failed partially mutating calls are never memoized.
 struct RefResult{bool ok;vector<Mask> out;};
 vector<map<vector<Mask>,RefResult>> refcache;
 uint64_t reference_cache_hits=0,reference_cache_misses=0;
 bool unindexed_legalfilter(int p){
  if(!audit||indexed)return scanned_legalfilter(p);
  bool single=true;vector<Mask> before(n);
  for(int r=0;r<n;++r){before[r]=d[ix(p,r)];single&=pc(before[r])==1;}
  if(single)return scanned_legalfilter(p);
  if(refcache.empty())refcache.resize(a);
  auto it=refcache[p].find(before);
  if(it!=refcache[p].end()){
   ++reference_cache_hits;const auto&v=it->second;if(!v.ok)return false;
   for(int r=0;r<n;++r)if(!reduce(ix(p,r),v.out[r]))return false;return true;
  }
  ++reference_cache_misses;size_t mark=trail.size();bool ok=scanned_legalfilter(p);
  if(ok||mark==trail.size()){vector<Mask> after(n);for(int r=0;r<n;++r)after[r]=d[ix(p,r)];refcache[p].emplace(std::move(before),RefResult{ok,std::move(after)});}
  return ok;
 }
 vector<vector<uint32_t>> incidence;
 size_t index_bytes=0;bool indexed=true,bestfirst=false;
 uint64_t indexed_queries=0,indexed_candidates=0;
 void makeindex(){
  incidence.resize(n*n);vector<size_t> counts(n*n,0);
  for(const auto&row:catalogue)for(int j=0;j<row.len;++j)++counts[row.site[j]*n+row.image[j]];
  for(int i=0;i<n*n;++i)incidence[i].reserve(counts[i]);
  for(uint32_t k=0;k<catalogue.size();++k){const auto&row=catalogue[k];for(int j=0;j<row.len;++j)incidence[row.site[j]*n+row.image[j]].push_back(k);}
  index_bytes=incidence.capacity()*sizeof(incidence[0]);for(const auto&v:incidence)index_bytes+=v.capacity()*sizeof(uint32_t);
 }
 bool legalfilter(int p){
  if(!indexed)return unindexed_legalfilter(p);
  Mask forced=0;bool single=true;
  for(int r=0;r<n;++r){if(!(d[ix(p,r)]&(Mask(1)<<((r+1)%n))))forced|=Mask(1)<<r;single&=pc(d[ix(p,r)])==1;}
  // Keep1371's direct singleton test, including row0.
  if(single||p==0)return unindexed_legalfilter(p);
  vector<Mask> unions(n,0);uint64_t count=0;Mask always=full;
  if(forced){
   // A row must touch every forced site. Enumerate the smallest incidence union.
   int anchor=-1;size_t smallest=SIZE_MAX;Mask f=forced;
   while(f){int r=bit(f);f&=f-1;size_t z=0;Mask m=d[ix(p,r)];
    while(m){int y=bit(m);m&=m-1;z+=incidence[r*n+(y+n-1)%n].size();}
    if(z<smallest){smallest=z;anchor=r;}
   }
   if(anchor<0)return false;Mask m=d[ix(p,anchor)];
   while(m){int y=bit(m);m&=m-1;++indexed_queries;
    for(uint32_t k:incidence[anchor*n+(y+n-1)%n]){const auto&row=catalogue[k];++indexed_candidates;if(!candidate(p,row,forced))continue;
     ++count;always&=row.support;for(int j=0;j<row.len;++j)unions[row.site[j]]|=Mask(1)<<((row.image[j]+1)%n);
    }
   }
  }else{
   // Identity supports all baseline edges. Each other edge is supported iff an
   // incident legal row survives the current facts. Unsupported rows never scan.
   bool id=candidate(p,catalogue[0],0);if(!id)return unindexed_legalfilter(p);
   count=1;always=0;
   for(int r=0;r<n;++r){Mask m=d[ix(p,r)]&~(Mask(1)<<((r+1)%n));
    while(m){int y=bit(m);m&=m-1;++indexed_queries;
     for(uint32_t k:incidence[r*n+(y+n-1)%n]){++indexed_candidates;if(candidate(p,catalogue[k],0)){unions[r]|=Mask(1)<<y;break;}}
    }
   }
  }
  if(!count)return false;
  for(int r=0;r<n;++r){if(!(always&(Mask(1)<<r)))unions[r]|=Mask(1)<<((r+1)%n);if(!reduce(ix(p,r),unions[r]))return false;}
  return true;
 }
 void leaf(vector<int> flat={}){
  ++survivors;if(flat.empty())flat=key();if(keepall)solutions.push_back(flat);
  Key k;k.q.assign(flat.begin()+a*n,flat.end());k.t.resize(a,vector<int>(n));
  for(int x=0;x<a;++x)for(int r=0;r<n;++r)k.t[x][r]=(flat[x*n+r]+n-1)%n;
  Eval e=evaluate(k,true);
  if(!havebest||e.score>besteval.score){havebest=true;bestkey=k;besteval=e;}
  int total=0,known=0;for(auto&row:fullcipher)total+=row.size();for(auto&row:knowntext)for(int x:row)known+=x>=0;
  if(e.valid==total&&e.known==known){
   if(direct(e.text,k)!=fullcipher)throw runtime_error("physical re-encryption failed");
   ++certificates;if(firstcert<0)firstcert=elapsed();
   if(seen_text.insert(e.text).second){
    ofstream log(out+".texts.jsonl",ios::app);log.precision(17);
    log<<"{\"rank\":"<<seen_text.size()<<",\"seconds\":"<<elapsed()<<",\"key_visit\":"<<survivors<<",\"witness\":";
    keyjson(log,k,e);log<<"}\n";log.flush();
   }
   if(!havecert||e.lm>certeval.lm){havecert=true;certkey=k;certeval=e;}
  }
 }
 void keyjson(ostream& o,const Key& k,const Eval& e){
  if(!slp.empty())o<<"{\"S_unknown_mean\":"<<fullS(e.text)<<",";else o<<"{";o<<"\"q\":[";for(int r=0;r<n;++r){if(r)o<<',';o<<k.q[r];}o<<"],\"T\":[";
  for(int x=0;x<a;++x){if(x)o<<',';o<<'[';for(int r=0;r<n;++r){if(r)o<<',';o<<k.t[x][r];}o<<']';}o<<"],\"objective\":"<<e.score<<",\"lm\":"<<e.lm<<",\"reader_hits\":"<<e.valid<<",\"crib_hits\":"<<e.known<<",\"plaintext\":[";
  for(size_t b=0;b<e.text.size();++b){if(b)o<<',';o<<'[';for(size_t t=0;t<e.text[b].size();++t){if(t)o<<',';o<<e.text[b][t];}o<<']';}o<<"]}";
 }

 // Return -1 for a determined text, -2 for a physical miss, or a needed cell.
 int trace(vector<vector<int>>& text){
  text.clear();
  for(size_t b=0;b<fullcipher.size();++b){
   vector<int> pos(n,-1),upto(n,0),body;
   for(size_t t=0;t<fullcipher[b].size();++t){
    int g=fullcipher[b][t];
    if(pos[g]<0){int v=ix(a,g,true);++trace_queries;if(pc(d[v])>1)return v;pos[g]=bit(d[v]);}
    while(upto[g]<int(t)){
     int x=body[upto[g]],v=ix(x,pos[g],true);++trace_queries;
     if(pc(d[v])>1)return v;pos[g]=bit(d[v]);++upto[g];
    }
    int x=::lookup[pos[g]];
    if(x<0||(knowntext[b][t]>=0&&knowntext[b][t]!=x))return -2;
    body.push_back(x);
   }text.push_back(body);
  }return -1;
 }
 vector<int> canonical(){
  vector<int> flat;
  for(int x=0;x<a;++x){Mask forced=0;for(int r=0;r<n;++r)if(!(d[ix(x,r)]&(Mask(1)<<((r+1)%n))))forced|=Mask(1)<<r;bool found=false;
   size_t limit=x==0?1:catalogue.size();for(size_t k=0;k<limit;++k){const auto& row=catalogue[k];if(!candidate(x,row,forced))continue;
    vector<int> dense(n);iota(dense.begin(),dense.end(),0);for(int j=0;j<row.len;++j)dense[row.site[j]]=row.image[j];for(int r:dense)flat.push_back((r+1)%n);found=true;break;
   }if(!found)throw runtime_error("no canonical legal row");
  }
  for(int r=0;r<n;++r){if(pc(d[ix(a,r)])!=1)throw runtime_error("unfixed canonical name");flat.push_back(bit(d[ix(a,r)]));}return flat;
 }
 // Observational partial-key export; it neither branches nor changes domain values.
 vector<int> deepest;int deepest_emissions=-1,deepest_cells=-1,deepest_rows=0,deepest_names=0;
 void partial(){
  int emissions=0;
  for(size_t b=0;b<fullcipher.size();++b){vector<int> pos(n,-1),upto(n,0);bool stop=false;
   for(size_t t=0;t<knowntext[b].size()&&knowntext[b][t]>=0;++t){int g=fullcipher[b][t];if(pos[g]<0){Mask z=d[ix(a,g,true)];if(pc(z)!=1)break;pos[g]=bit(z);}
    while(upto[g]<int(t)){int x=knowntext[b][upto[g]],v=ix(x,pos[g],true);if(pc(d[v])!=1){stop=true;break;}pos[g]=bit(d[v]);++upto[g];}
    if(stop||pos[g]!=readers[knowntext[b][t]])break;++emissions;
   }
  }
  int cells=fixed(),names=0,rows=0;for(int r=0;r<n;++r)names+=pc(d[ix(a,r)])==1;
  if(emissions<deepest_emissions||(emissions==deepest_emissions&&cells+names<=deepest_cells))return;
  deepest_emissions=emissions;deepest_cells=cells+names;deepest.clear();
  for(int x=0;x<a+1;++x){bool whole=true;for(int r=0;r<n;++r){Mask z=d[ix(x,r)];int y=pc(z)==1?bit(z):-1;if(y<0)whole=false;deepest.push_back(y<0?-1:(x<a?(y+n-1)%n:y));}if(x<a&&whole)++rows;}
  deepest_names=names;deepest_rows=rows;
 }
 uint64_t nodes=0,fails=0,propops=0,restart_count=0,node_limit=0;
 int rootfixed=0,bestfixed=0,maxdepth=0; bool rootok=false,rootdone=false,exhaustive=false;
 string status="CAPPED",out; mt19937 rng; chrono::steady_clock::time_point start;
 double lastwrite=0,rootseconds=0; size_t peaktrail=0;
 double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
 int ix(int p,int r,bool inv=false){return p*2*n+(inv?n:0)+r;}
 void schedule(int id){if(!dirty[id]){dirty[id]=1;queue.push_back(id);}}
 void changed(int p){schedule(p);for(int l:adj[p])schedule(int(adj.size())+l);}
 void clearq(){for(size_t i=head;i<queue.size();++i)dirty[queue[i]]=0;queue.clear();head=0;}
 bool reduce(int v,Mask m){
  Mask old=d[v];m&=old;if(m==old)return true;
  trail.push_back({v,old});d[v]=m;peaktrail=max(peaktrail,trail.size());
  int p=v/(2*n),t=v%(2*n),r=t%n;bool inv=t>=n;
  changed(p);
  Mask gone=old&~m;
  while(gone){int c=bit(gone);gone&=gone-1;int w=ix(p,c,!inv);Mask z=d[w];
   if(z&(Mask(1)<<r)){trail.push_back({w,z});d[w]=z&~(Mask(1)<<r);if(!d[w])return false;}}
  return m!=0;
 }
 bool assign(int p,int r,int y){return reduce(ix(p,r),Mask(1)<<y);}
 void undo(size_t t){clearq();while(trail.size()>t){auto c=trail.back();trail.pop_back();d[c.v]=c.old;}}
 bool perm_impl(int p){
  if(p<a&&!legalfilter(p))return false;
  // Singleton and inverse-singleton filtering before exact matching/SCC pruning.
  for(int inv=0;inv<2;++inv)for(int r=0;r<n;++r){Mask m=d[ix(p,r,inv)];if(!m)return false;
   if(pc(m)==1){int c=bit(m);for(int s=0;s<n;++s)if(s!=r&&!reduce(ix(p,s,inv),full&~(Mask(1)<<c)))return false;}}
  if(p<a&&p>0&&support<n){int forced=0;for(int r=0;r<n;++r)forced+=!(d[ix(p,r)]&(Mask(1)<<((r+1)%n)));
   if(forced>support)return false;
   if(forced==support)for(int r=0;r<n;++r){Mask z=Mask(1)<<((r+1)%n);if(d[ix(p,r)]&z)if(!reduce(ix(p,r),z))return false;}}
  vector<int> match(n,-1),rowmatch(n,-1);
  function<bool(int,Mask&)> aug=[&](int r,Mask& seen){Mask m=d[ix(p,r)]&~seen;while(m){int c=bit(m);m&=m-1;seen|=Mask(1)<<c;
    if(match[c]<0||aug(match[c],seen)){match[c]=r;rowmatch[r]=c;return true;}}return false;};
  vector<int>order(n);iota(order.begin(),order.end(),0);stable_sort(order.begin(),order.end(),[&](int x,int y){return pc(d[ix(p,x)])<pc(d[ix(p,y)]);});
  for(int r:order){Mask seen=0;if(!aug(r,seen))return false;}
  vector<vector<int>>graph(2*n);for(int r=0;r<n;++r){Mask m=d[ix(p,r)];while(m){int c=bit(m);m&=m-1;if(rowmatch[r]==c)graph[n+c].push_back(r);else graph[r].push_back(n+c);}}
  vector<int>idx(2*n,-1),low(2*n),stack,comp(2*n,-1);vector<char>on(2*n,0);int clock=0,cc=0;
  function<void(int)> visit=[&](int v){idx[v]=low[v]=clock++;stack.push_back(v);on[v]=1;for(int w:graph[v]){if(idx[w]<0){visit(w);low[v]=min(low[v],low[w]);}else if(on[w])low[v]=min(low[v],idx[w]);}
   if(low[v]==idx[v]){while(true){int w=stack.back();stack.pop_back();on[w]=0;comp[w]=cc;if(w==v)break;}++cc;}};
  for(int v=0;v<2*n;++v)if(idx[v]<0)visit(v);
  for(int r=0;r<n;++r){Mask m=d[ix(p,r)],keep=0;while(m){int c=bit(m);m&=m-1;if(rowmatch[r]==c||comp[r]==comp[n+c])keep|=Mask(1)<<c;}if(!reduce(ix(p,r),keep))return false;}
  return true;
 }
 bool composition(int b,bool bi,int f,bool fi,int c,bool ci){
  // C=B o F. Arc consistency also uses the inverse fact that every B row is used.
  for(int p=0;p<n;++p){Mask options=d[ix(f,p,fi)],keep=0,u=0,cm=d[ix(c,p,ci)];
   while(options){int s=bit(options);options&=options-1;Mask bm=d[ix(b,s,bi)];if(bm&cm){keep|=Mask(1)<<s;u|=bm;}}
   if(!reduce(ix(f,p,fi),keep)||!reduce(ix(c,p,ci),u))return false;}
  for(int s=0;s<n;++s){Mask options=d[ix(f,s,!fi)],u=0;while(options){int p=bit(options);options&=options-1;u|=d[ix(c,p,ci)];if(u==full)break;}
   if(!reduce(ix(b,s,bi),u))return false;}
  return true;
 }
 bool propagate_impl(){
  while(head<queue.size()){
   int id=queue[head++];dirty[id]=0;++propops;
   if((propops&255)==0&&elapsed()>=cap)throw Stop();
   bool ok;if(id<int(adj.size()))ok=perm(id);else{auto l=links[id-adj.size()];ok=composition(l.b,0,l.f,0,l.c,0)&&composition(l.f,1,l.b,1,l.c,1);}
   if(!ok){clearq();return false;}
  }clearq();
  if(!blocked.empty()){
   int missing=0,last=-1;bool differs=false;
   for(int j=0;j<a+1&&!differs;++j)for(int r=0;r<n;++r){int y=blocked[j*n+r];if(y<0)continue;Mask m=d[ix(j,r)];if(!(m&(Mask(1)<<y))){differs=true;break;}if(pc(m)>1){++missing;last=j*n+r;}}
   if(!differs&&missing==0)return false;
   if(!differs&&missing==1){int j=last/n,r=last%n;if(!reduce(ix(j,r),full&~(Mask(1)<<blocked[last])))return false;return propagate();}
  }
  return true;
 }

 bool audit=false;uint64_t audit_samples=0;
 bool propagate(){return propagate_impl();}
 // Compare the entire domain array at each changed letter-propagator boundary.
 // This checks every modified primitive step of the same en75 DFS trace,
 // rather than rescanning unchanged constraints in 1000 separate closures.
 bool perm(int p){
  if(!audit||p>=a)return perm_impl(p);
  bool single=true;for(int r=0;r<n;++r)single&=pc(d[ix(p,r)])==1;
  if(single)return perm_impl(p);
  auto initial=d;auto tq=queue;auto td=dirty;auto tt=trail;auto th=head;
  indexed=true;bool ok=perm_impl(p);auto expected=d;auto eq=queue;auto ed=dirty;auto et=trail;auto eh=head;
  d=initial;queue=tq;dirty=td;trail=tt;head=th;indexed=false;
  bool oldok=perm_impl(p);
  if(oldok!=ok||d!=expected||queue!=eq||dirty!=ed||head!=eh)throw runtime_error("INDEX DOMAIN MISMATCH");
  indexed=true;d=std::move(expected);queue=std::move(eq);dirty=std::move(ed);trail=std::move(et);head=eh;
  ++audit_samples;if(audit_samples>=1000){output();throw Stop();}
  return ok;
 }

 int fixed(){int z=0;for(int j=0;j<a;++j)for(int r=0;r<n;++r)z+=pc(d[ix(j,r)])==1;return z;}
 vector<int> key(){vector<int>k;for(int j=0;j<a+1;++j)for(int r=0;r<n;++r)k.push_back(bit(d[ix(j,r)]));return k;}
 void output(){
  string temp=out+".tmp";ofstream o(temp);o.precision(17);struct rusage ru{};getrusage(RUSAGE_SELF,&ru);
  o<<"{\"branching\":\""<<(emit?"emit":"mrv")<<"\",\"emission_branches\":"<<emission_branches<<",\"dependency_branches\":"<<dependency_branches<<",\"scored_characters\":"<<scored_characters<<",\"score_calls\":"<<score_calls<<",\"expanded_decided\":"<<expanded_decided<<",\"maximum_decided\":"<<maximum_decided<<",\"reference_cache_hits\":"<<reference_cache_hits<<",\"reference_cache_misses\":"<<reference_cache_misses<<",\"index_bytes\":"<<index_bytes<<",\"catalogue_rows\":"<<catalogue.size()<<",\"indexed_queries\":"<<indexed_queries<<",\"indexed_candidates\":"<<indexed_candidates<<",\"audit_samples\":"<<audit_samples<<",\"frontier_cap\":"<<frontier_cap<<",\"frontier_peak\":"<<frontier_peak<<",\"beam_pruned\":"<<beam_pruned<<",\"distinct_texts\":"<<seen_text.size()<<",\"partial_text_revisits\":"<<partial_text_revisits<<",\"invalid_suffixes\":"<<invalid_suffixes<<",\"trace_queries\":"<<trace_queries<<",\"status\":\""<<status<<"\",\"elapsed_seconds\":"<<elapsed()<<",\"root_seconds\":"<<rootseconds<<",\"root_complete\":"<<(rootdone?"true":"false")<<",\"root_consistent\":"<<(rootok?"true":"false")<<",\"root_fixed\":"<<rootfixed<<",\"best_search_fixed\":"<<bestfixed<<",\"nodes\":"<<nodes<<",\"failures\":"<<fails<<",\"propagator_operations\":"<<propops<<",\"restarts\":"<<restart_count<<",\"maximum_depth\":"<<maxdepth<<",\"peak_trail_entries\":"<<peaktrail<<",\"peak_rss_bytes\":"<<ru.ru_maxrss<<",\"solutions\":[";
  for(size_t k=0;k<solutions.size();++k){if(k)o<<',';o<<'[';for(size_t i=0;i<solutions[k].size();++i){if(i)o<<',';o<<solutions[k][i];}o<<']';}o<<"],\"prefix_completions\":"<<survivors<<",\"certified_completions\":"<<certificates<<",\"first_certificate_seconds\":"<<firstcert<<",\"best\":";
  if(havebest)keyjson(o,bestkey,besteval);else o<<"null";
  o<<",\"certified_best\":";if(havecert)keyjson(o,certkey,certeval);else o<<"null";
  o<<",\"root_domains\":[";
  // Captured separately at the root; search guesses are never called permanent fixes.
  for(size_t i=0;i<rootdomains.size();++i){if(i)o<<',';o<<rootdomains[i];}o<<"],\"deepest_emissions\":"<<deepest_emissions<<",\"deepest_fixed_cells\":"<<deepest_cells<<",\"deepest_fixed_rows\":"<<deepest_rows<<",\"deepest_fixed_names\":"<<deepest_names<<",\"deepest_partial\":[";for(size_t i=0;i<deepest.size();++i){if(i)o<<',';o<<deepest[i];}o<<"]}\n";o.close();rename(temp.c_str(),out.c_str());lastwrite=elapsed();
 }
 vector<Mask>rootdomains;
 int legacy_dfs(int depth,uint64_t limit){
  if(elapsed()>=cap)throw Stop();if(nodes>=limit)return 2;
  if(elapsed()-lastwrite>5)output();
  partial();++nodes;maxdepth=max(maxdepth,depth);bestfixed=max(bestfixed,fixed());
  int bv=-1,sz=100,ties=0;double score=-1;
  // MRV includes inverse entries and trajectory states, not only forward key rows.
  int maxperm=branch_all?int(adj.size()):a+1;
  for(int p=1;p<maxperm;++p)for(int inv=0;inv<(branch_all?2:1);++inv)for(int r=0;r<n;++r){int v=ix(p,r,inv),cnt=pc(d[v]);if(cnt<2)continue;
   double weight=(p<a?freq[p]+activity[p]:1.0);
   if(cnt<sz||(cnt==sz&&weight>score)){sz=cnt;score=weight;bv=v;ties=1;}
   else if(cnt==sz&&weight==score){++ties;if(restart_count&&rng()%ties==0)bv=v;}}
  if(bv<0){
   leaf();if(enumlim>0&&survivors>=uint64_t(enumlim))return 1;return 0;
  }
  int bp=bv/(2*n),br=bv%n;bool inverse=(bv%(2*n))>=n;
  Mask opts=d[bv];int y=bit(opts);int baseline=inverse?(br+n-1)%n:(br+1)%n;
  if(bp<a&&support<n&&(opts&(Mask(1)<<baseline)))y=baseline;
  else if(restart_count){int v=rng()%pc(opts);while(v--)opts&=opts-1;y=bit(opts);}
  size_t mark=trail.size();
  for(int arm=0;arm<2;++arm){bool ok=arm==0?reduce(bv,Mask(1)<<y):reduce(bv,full&~(Mask(1)<<y));
   int result=0;if(ok&&propagate())result=legacy_dfs(depth+1,limit);else{++fails;if(bp<a)activity[bp]+=1.0;}
   undo(mark);if(result)return result;
  }return 0;
 }
 int dfs(int depth,uint64_t limit){
  if(!distinct)return legacy_dfs(depth,limit);
  if(elapsed()>=cap)throw Stop();if(nodes>=limit)return 2;
  if(elapsed()-lastwrite>5)output();
  partial();++nodes;maxdepth=max(maxdepth,depth);bestfixed=max(bestfixed,fixed());
  int bv=-1,sz=100;double score=-1;
  // Preserve the prefix MRV, excluding rows absent from all prefix transitions.
  for(int p=1;p<a+1;++p){if(p<a&&!freq[p])continue;
   for(int r=0;r<n;++r){int v=ix(p,r),cnt=pc(d[v]);if(cnt<2)continue;
    double weight=(p<a?freq[p]+activity[p]:1.0);
    if(cnt<sz||(cnt==sz&&weight>score)){sz=cnt;score=weight;bv=v;}
   }
  }
  if(bv<0){
   vector<vector<int>> text;bv=trace(text);
   if(bv==-2){++invalid_suffixes;return 0;}
   if(bv==-1){
    if(seen_text.count(text)){++partial_text_revisits;return 0;}
    auto flat=canonical();leaf(flat);
    if(!seen_text.count(text))throw runtime_error("trace/certificate disagreement");
    if(enumlim>0&&survivors>=uint64_t(enumlim))return 1;return 0;
   }
  }
  int bp=bv/(2*n),br=bv%n;bool inverse=(bv%(2*n))>=n;
  Mask opts=d[bv];int y=bit(opts),baseline=inverse?(br+n-1)%n:(br+1)%n;
  if(bp<a&&support<n&&(opts&(Mask(1)<<baseline)))y=baseline;
  size_t mark=trail.size();
  for(int arm=0;arm<2;++arm){bool ok=arm==0?reduce(bv,Mask(1)<<y):reduce(bv,full&~(Mask(1)<<y));
   int result=0;if(ok&&propagate())result=dfs(depth+1,limit);else{++fails;if(bp<a)activity[bp]+=1.0;}
   undo(mark);if(result)return result;
  }return 0;
 }
 // Global beam ranking is a heuristic, not an admissible score bound. Every
 // retained state is exact; only the fixed frontier cap can discard branches.
 // Uncapped mode (beam_width=0) is used solely for exhaustive tiny checks.
 double fullS(const vector<vector<int>>& text){
  double sum=0;int count=0;
  for(size_t b=0;b<text.size();++b){vector<int> body;
   for(size_t t=0;t<text[b].size();++t){int x=text[b][t];if(knowntext[b][t]<0){sum+=Sletter(body,x);++count;}body.push_back(x);}
  }return sum/max(1,count);
 }
 vector<double> slp;
 size_t beam_width=20000,frontier_cap=0,frontier_peak=0,frontier_bytes=256ull<<20;
 uint64_t beam_pruned=0,enqueued=0,expanded=0;
 double partial_progress_bonus=.35;
 double Sletter(const vector<int>& body,int x){
  int order=min(5,int(body.size())+1),off=0,z=27,code=0;
  for(int k=1;k<order;++k){off+=z;z*=27;}
  for(int k=int(body.size())-order+1;k<int(body.size());++k)code=code*27+body[k];
  return slp[off+code*27+x];
 }
 struct Partial{int need=-1,decided=0;double sum=0;bool bad=false;vector<vector<int>> text;};
 Partial scorepartial(){
  Partial outp;
  for(size_t b=0;b<fullcipher.size();++b){
   vector<int> pos(n,-1),upto(n,0),body;
   bool blocked_here=false;
   for(size_t t=0;t<fullcipher[b].size();++t){
    int g=fullcipher[b][t],need=-1;
    if(pos[g]<0){int v=ix(a,g,true);++trace_queries;if(pc(d[v])>1)need=v;else pos[g]=bit(d[v]);}
    if(need<0)while(upto[g]<int(t)){
     int x=body[upto[g]],v=ix(x,pos[g],true);++trace_queries;
     if(pc(d[v])>1){need=v;break;}pos[g]=bit(d[v]);++upto[g];
    }
    if(need>=0){if(outp.need<0)outp.need=need;blocked_here=true;break;}
    int x=::lookup[pos[g]];
    if(x<0||(knowntext[b][t]>=0&&knowntext[b][t]!=x)){outp.bad=true;return outp;}
    if(knowntext[b][t]<0){outp.sum+=Sletter(body,x);++outp.decided;}
    body.push_back(x);
   }
   outp.text.push_back(std::move(body));(void)blocked_here;
  }return outp;
 }

 struct EmissionDecision{int cell=-1,b=-1,t=-1;bool bad=false;};
 void emission_init(){
  chosen=knowntext;prefix_states.resize(knowntext.size());
  for(size_t b=0;b<knowntext.size();++b){int state=a;
   for(size_t t=0;t<knowntext[b].size()&&knowntext[b][t]>=0;++t){prefix_states[b].push_back(state);
    if(t+1<knowntext[b].size()&&knowntext[b][t+1]>=0){int next=-1;for(const auto&l:links)if(l.b==state&&l.f==knowntext[b][t]){next=l.c;break;}
     if(next<0)throw runtime_error("missing prefix state");state=next;}
   }
  }
 }
 // Intersect reachable sites for the exact observation deck_t[reader[x]]=g.
 // Only singleton endpoints are reduced; all other path choices remain live.
 // This does not change any existing permutation or composition propagator.
 EmissionDecision explain(int b,int t){
  int base=max(0,int(prefix_states[b].size())-1),baseperm=prefix_states[b].empty()?a:prefix_states[b].back();
  vector<int> path;for(int j=t-1;j>=base;--j){if(chosen[b][j]<0)throw runtime_error("nonchronological emission");path.push_back(chosen[b][j]);}path.push_back(baseperm);
  int len=path.size();vector<Mask> reach(len+1),back(len+1),live(len+1);
  EmissionDecision result;
  while(true){
   reach[0]=Mask(1)<<readers[chosen[b][t]];
   for(int j=0;j<len;++j){reach[j+1]=0;Mask m=reach[j];while(m){int r=bit(m);m&=m-1;reach[j+1]|=d[ix(path[j],r)];}}
   back[len]=Mask(1)<<fullcipher[b][t];
   for(int j=len-1;j>=0;--j){back[j]=0;Mask m=back[j+1];while(m){int r=bit(m);m&=m-1;back[j]|=d[ix(path[j],r,true)];}}
   for(int j=0;j<=len;++j){live[j]=reach[j]&back[j];if(!live[j]){result.bad=true;return result;}}
   size_t before=trail.size();
   for(int j=0;j<len;++j){
    if(pc(live[j])==1&&!reduce(ix(path[j],bit(live[j])),live[j+1])){result.bad=true;return result;}
    if(pc(live[j+1])==1&&!reduce(ix(path[j],bit(live[j+1]),true),live[j])){result.bad=true;return result;}
   }
   if(trail.size()==before)break;if(!propagate()){result.bad=true;return result;}
  }
  int sz=100;double weight=-1;
  for(int j=0;j<len;++j){
   // Both endpoint orientations are exact partitions; choose MRV among cells
   // whose input is already forced on this emission's viable path.
   for(int inv=0;inv<2;++inv){int endpoint=inv?j+1:j;if(pc(live[endpoint])!=1)continue;
    int v=ix(path[j],bit(live[endpoint]),inv),cnt=pc(d[v]);if(cnt<2)continue;
    double w=path[j]<a?freq[path[j]]+activity[path[j]]:1.;
    if(cnt<sz||(cnt==sz&&w>weight)){sz=cnt;weight=w;result.cell=v;}
   }
  }
  return result;
 }
 EmissionDecision emission_choice(){
  // Global position first, then message order. A pending observation is fully
  // explained before a later hidden letter is chosen.
  size_t longest=0;for(const auto&r:chosen)longest=max(longest,r.size());
  for(size_t t=0;t<longest;++t)for(size_t b=0;b<chosen.size();++b){
   if(t>=chosen[b].size()||knowntext[b][t]>=0)continue;
   if(chosen[b][t]<0)return EmissionDecision{-1,int(b),int(t),false};
   auto result=explain(b,t);if(result.bad||result.cell>=0)return result;
  }return EmissionDecision{};
 }
 Partial emission_score(){
  Partial p;
  for(size_t b=0;b<chosen.size();++b){vector<int> body;
   for(size_t t=0;t<chosen[b].size();++t){int x=chosen[b][t];if(x<0)break;
    if(knowntext[b][t]<0){p.sum+=Sletter(body,x);++p.decided;}body.push_back(x);
   }p.text.push_back(std::move(body));
  }return p;
 }
 int emit_dfs(int depth,uint64_t limit){
  if(elapsed()>=cap)throw Stop();if(nodes>=limit)return 2;
  if(elapsed()-lastwrite>5)output();partial();++nodes;maxdepth=max(maxdepth,depth);bestfixed=max(bestfixed,fixed());
  size_t mark=trail.size();auto goal=emission_choice();if(goal.bad){undo(mark);++fails;return 0;}
  if(goal.b>=0){++emission_branches;
   for(int x=0;x<a;++x){chosen[goal.b][goal.t]=x;int result=emit_dfs(depth+1,limit);undo(mark);if(result){chosen[goal.b][goal.t]=-1;return result;}}
   chosen[goal.b][goal.t]=-1;return 0;
  }
  int bv=goal.cell;if(bv>=0)++dependency_branches;else bv=prefix_choice();
  if(bv<0){vector<vector<int>> text;bv=trace(text);if(bv==-2){++invalid_suffixes;undo(mark);return 0;}
   if(bv==-1){if(!seen_text.count(text))leaf(canonical());else ++partial_text_revisits;undo(mark);return enumlim>0&&survivors>=uint64_t(enumlim)?1:0;}
  }
  int bp=bv/(2*n),br=bv%n;bool inv=(bv%(2*n))>=n;Mask opts=d[bv];int y=bit(opts),baseline=inv?(br+n-1)%n:(br+1)%n;
  if(bp<a&&support<n&&(opts&(Mask(1)<<baseline)))y=baseline;
  size_t split=trail.size();
  for(int arm=0;arm<2;++arm){bool ok=reduce(bv,arm==0?Mask(1)<<y:full&~(Mask(1)<<y));int result=0;
   if(ok&&propagate())result=emit_dfs(depth+1,limit);else{++fails;if(bp<a)activity[bp]+=1.;}undo(split);if(result){undo(mark);return result;}
  }undo(mark);return 0;
 }
 int prefix_choice(){
  int bv=-1,sz=100;double score=-1;
  // The same prefix MRV and needed-cell branching as the DFS control.
  for(int p=1;p<a+1;++p){if(p<a&&!freq[p])continue;
   for(int r=0;r<n;++r){int v=ix(p,r),cnt=pc(d[v]);if(cnt<2)continue;
    double weight=(p<a?freq[p]+activity[p]:1.0);
    if(cnt<sz||(cnt==sz&&weight>score)){sz=cnt;score=weight;bv=v;}
   }
  }return bv;
 }
 struct BeamState{vector<Mask> domains;double priority;int decided,depth;uint64_t serial;vector<vector<int>> emission_text;};
 struct BeamLess{bool operator()(const shared_ptr<BeamState>& x,const shared_ptr<BeamState>& y)const{
  return make_tuple(x->priority,x->decided,x->depth,UINT64_MAX-x->serial)<make_tuple(y->priority,y->decided,y->depth,UINT64_MAX-y->serial);
 }};
 void best_first(){
  multiset<shared_ptr<BeamState>,BeamLess> frontier;
  int unknown=0;for(const auto&row:knowntext)for(int x:row)unknown+=x<0;
  size_t estimated_state_bytes=d.size()*sizeof(Mask)+sizeof(BeamState)+128;
  frontier_cap=beam_width?min(beam_width,max(size_t(1),frontier_bytes/estimated_state_bytes)):0;
  auto enqueue=[&](int depth){
   Partial p=emit?emission_score():scorepartial();if(p.bad){++invalid_suffixes;return;}
   scored_characters+=p.decided;++score_calls;maximum_decided=max(maximum_decided,p.decided);
   auto st=make_shared<BeamState>();st->domains=d;st->decided=p.decided;st->depth=depth;st->serial=enqueued++;if(emit)st->emission_text=chosen;
   st->priority=(p.decided?p.sum/p.decided:-3.5)+partial_progress_bonus*double(p.decided)/max(1,unknown);
   frontier.insert(std::move(st));
   if(frontier_cap&&frontier.size()>frontier_cap){frontier.erase(frontier.begin());++beam_pruned;}
   frontier_peak=max(frontier_peak,frontier.size());
  };
  enqueue(0);
  while(!frontier.empty()){
   if(elapsed()>=cap||(node_limit&&nodes>=node_limit))throw Stop();if(elapsed()-lastwrite>5)output();
   auto it=prev(frontier.end());auto st=*it;frontier.erase(it);d=std::move(st->domains);int depth=st->depth;if(emit)chosen=std::move(st->emission_text);expanded_decided+=st->decided;
   clearq();trail.clear();partial();++nodes;++expanded;maxdepth=max(maxdepth,depth);bestfixed=max(bestfixed,fixed());
   int bv=-1;
   if(emit){auto goal=emission_choice();if(goal.bad){++fails;continue;}
    if(goal.b>=0){++emission_branches;size_t mark=trail.size();
     for(int x=0;x<a;++x){chosen[goal.b][goal.t]=x;auto check=explain(goal.b,goal.t);
      if(!check.bad)enqueue(depth+1);else ++fails;undo(mark);
     }chosen[goal.b][goal.t]=-1;continue;
    }bv=goal.cell;if(bv>=0)++dependency_branches;
   }
   if(bv<0)bv=prefix_choice();
   if(bv<0){
    Partial p=scorepartial();if(p.bad){++invalid_suffixes;continue;}bv=p.need;
    if(bv<0){
     if(seen_text.count(p.text)){++partial_text_revisits;continue;}
     leaf(canonical());if(!seen_text.count(p.text))throw runtime_error("beam trace/certificate disagreement");
     if(enumlim>0&&survivors>=uint64_t(enumlim)){status="SAT";return;}continue;
    }
   }
   int bp=bv/(2*n),br=bv%n;bool inverse=(bv%(2*n))>=n;Mask opts=d[bv];
   int y=bit(opts),baseline=inverse?(br+n-1)%n:(br+1)%n;
   if(bp<a&&support<n&&(opts&(Mask(1)<<baseline)))y=baseline;
   size_t mark=trail.size();
   for(int arm=0;arm<2;++arm){
    bool ok=arm==0?reduce(bv,Mask(1)<<y):reduce(bv,full&~(Mask(1)<<y));
    if(ok&&propagate())enqueue(depth+1);else{++fails;if(bp<a)activity[bp]+=1.0;}
    undo(mark);
   }
  }
  exhaustive=beam_pruned==0;status=exhaustive?(survivors?"ALL":"UNSAT"):"BEAM_EXHAUSTED";
 }

 void run(){
  try{
   rootok=propagate();if(rootok)partial();rootdone=true;rootseconds=elapsed();rootfixed=fixed();bestfixed=rootfixed;
   for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)rootdomains.push_back(d[ix(p,r)]);
   output();if(!rootok){status="UNSAT";exhaustive=true;output();return;}
   trail.clear();if(bestfirst){best_first();output();return;}uint64_t allowance=512;
   while(true){size_t mark=trail.size();uint64_t lim=restarts?nodes+allowance:UINT64_MAX;int result=emit?emit_dfs(0,lim):dfs(0,lim);undo(mark);
    if(result==1){status="SAT";break;}if(result==0){status=survivors==0?"UNSAT":"ALL";exhaustive=true;break;}
    ++restart_count;allowance=min<uint64_t>(allowance*2,1ull<<40);
   }
  }catch(Stop&){status="CAPPED";}output();
 }
 void read(string path){
  ifstream in(path);in>>n>>a>>support>>cap>>enumlim>>seed>>restarts;full=(Mask(1)<<n)-1;rng.seed(seed);
  vector<int>q(n),T(a*n);for(auto&v:q)in>>v;for(auto&v:T)in>>v;
  readers.resize(a);for(int x=0;x<a;++x)readers[x]=n==83?3*x:n*x/a;makecatalogue();if(indexed)makeindex();
  int edges,obs;in>>states>>edges>>obs;int np=a+states;d.assign(np*2*n,full);adj.resize(np);freq.assign(a,0);activity.assign(a,0);
  for(int i=0;i<edges;++i){int b,c,x;in>>b>>c>>x;links.push_back({a+b,x,a+c});adj[a+b].push_back(i);adj[x].push_back(i);adj[a+c].push_back(i);++freq[x];}
  dirty.assign(np+edges,0);
  for(int p=0;p<np;++p)schedule(p);for(int l=0;l<edges;++l)schedule(np+l);
  bool ok=true;for(int r=0;r<n;++r)if(q[r]>=0)ok=assign(a,r,q[r])&&ok;
  for(int x=0;x<a;++x)for(int r=0;r<n;++r){if(T[x*n+r]>=0)ok=assign(x,r,(T[x*n+r]+1)%n)&&ok;
   if(x==0)ok=assign(x,r,(r+1)%n)&&ok;
   if(r==n)abort();}
  for(int x=1;x<a;++x)for(int j=0;j<a;++j)ok=reduce(ix(x,readers[j]),full&~(Mask(1)<<(readers[x])))&&ok;
  for(int i=0;i<obs;++i){int g,p,y;in>>g>>p>>y;ok=assign(a+g,p,y)&&ok;}
  int blocksize=0;in>>blocksize;blocked.resize(blocksize);for(auto&v:blocked)in>>v;
  int msg;in>>msg;knowntext.resize(msg);fullcipher.resize(msg);
  for(int b=0;b<msg;++b){int z;in>>z;fullcipher[b].resize(z);knowntext[b].resize(z);for(int&y:fullcipher[b])in>>y;for(int&x:knowntext[b])in>>x;}
  string lmpath;in>>lmpath>>keepall;
  ::n=n;::a=a;::m=msg;::rs=readers;::ct=fullcipher;::crib=knowntext;::lookup.assign(n,-1);for(int x=0;x<a;++x)::lookup[readers[x]]=x;
  ::lp.resize(27+27*27+27*27*27+27*27*27*27);ifstream lm(lmpath,ios::binary);lm.read((char*)::lp.data(),::lp.size()*sizeof(double));if(!lm)throw runtime_error("bad LM");
  if(!in)throw runtime_error("bad input");
  if(bestfirst){string spath;in>>spath>>beam_width>>frontier_bytes;if(!in)throw runtime_error("missing S/beam");
   size_t sz=0,power=1;for(int k=1;k<=5;++k){power*=27;sz+=power;}slp.resize(sz);
   ifstream sf(spath,ios::binary);sf.read((char*)slp.data(),slp.size()*sizeof(double));if(!sf)throw runtime_error("bad S model");}
  if(emit)emission_init();
  if(!ok){status="UNSAT";rootdone=true;rootok=false;rootfixed=fixed();rootseconds=elapsed();output();exit(0);}
 }
};
int main(int argc,char**argv){
 if(argc==5&&string(argv[1])=="--catalogue"){
  Solver s;s.n=stoi(argv[2]);s.w4=string(argv[3])=="W4";s.makecatalogue();ofstream o(argv[4]);
  for(const auto&row:s.catalogue){vector<int> dense(s.n);iota(dense.begin(),dense.end(),0);for(int j=0;j<row.len;++j)dense[row.site[j]]=row.image[j];for(int y:dense)o<<y<<' ';o<<'\n';}return 0;
 }
 if(argc<3||argc>7)return 2;
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 Solver s;s.start=chrono::steady_clock::now();s.out=argv[2];if(argc>=5)s.w4=string(argv[4])!="L1249";if(argc>=4){string mode=argv[3];s.branch_all=false;s.bestfirst=mode=="best";s.indexed=mode!="unindexed";s.audit=mode=="audit";}if(argc==4&&string(argv[3])=="legacy"){s.distinct=false;s.branch_all=false;}if(argc>=6)s.emit=string(argv[5])=="emit";if(argc>=7)s.node_limit=stoull(argv[6]);try{s.read(argv[1]);s.run();}catch(exception&e){cerr<<e.what()<<'\n';return 3;}return 0;}
