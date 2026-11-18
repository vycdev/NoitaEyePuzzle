// LMBEST1370: global bounded best-first refill for synthetic card puzzles.
// Unchanged DFS is retained as an observationally logged equal-cap control.
// Trajectory propagation adapted from tp1335_solver.cpp. Frozen1298 evaluation.
#include <stdexcept>
#include "fb1385_support.h"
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
#include <memory>
#include <unordered_map>
#include <unordered_set>
#include <map>
#include <tuple>
#include <sys/resource.h>
#include <unistd.h>
using namespace std;
using Mask=uint32_t;
static int pc(Mask m){return __builtin_popcount(m);}
static int bit(Mask m){return __builtin_ctz(m);}
struct Link{int b,f,c;};
struct Change{int v;Mask old;};
struct Stop{};
struct Solver{
 bool freq_order=false; int ng_cap=64; vector<int> knownfreq;
 bool diag=false,tracker=false; string trackpath="-"; vector<int> truthvals;
 ofstream graph,expanded_log,truthlog;
 void loadtracker(){
  if(trackpath=="-")return;tracker=true;ifstream f(trackpath);
  vector<vector<int>> vals(adj.size(),vector<int>(n,-1));
  for(int&r:vals[a])f>>r;for(int x=0;x<a;++x)for(int&r:vals[x]){f>>r;r=(r+1)%n;}
  if(!f)throw runtime_error("bad logging truth key");
  bool change=true;while(change){change=false;for(auto l:links)if(vals[l.b][0]>=0&&vals[l.c][0]<0){for(int r=0;r<n;++r)vals[l.c][r]=vals[l.b][vals[l.f][r]];change=true;}}
  truthvals.assign(d.size(),-1);for(int p=0;p<int(vals.size());++p)for(int r=0;r<n;++r){if(vals[p][r]<0)throw runtime_error("unrooted logging trajectory");truthvals[ix(p,r)]=vals[p][r];truthvals[ix(p,vals[p][r],true)]=r;}
 }
 bool truthcompatible(){if(!tracker)return false;for(size_t v=0;v<d.size();++v)if(!(d[v]&(Mask(1)<<truthvals[v])))return false;return true;}

 int n,a,support,states,enumlim; double cap; unsigned seed; bool restarts; bool branch_all=true;
 Mask full; vector<Mask>d; vector<Link> links;vector<vector<int>> adj;
 vector<int> queue; size_t head=0; vector<char> dirty; vector<Change> trail;
 vector<int> freq; vector<double> activity; vector<vector<int>> solutions;
 vector<int> blocked; vector<int> nodepath;
 vector<vector<vector<int>>> catalogue;
 uint64_t survivors=0,certificates=0; bool keepall=false,havebest=false,havecert=false;
 bool distinct=true; set<string> seen_text;
 string packed(const vector<vector<int>>& text){string z;for(const auto&row:text)for(int x:row)z.push_back(char(x));return z;}
 uint64_t partial_text_revisits=0,invalid_suffixes=0,trace_queries=0;
 Key bestkey,certkey; Eval besteval,certeval;
 double firstcert=-1;

 vector<vector<int>> knowntext,fullcipher;
 vector<int> crib_end, crib_position;
 vector<Mask> crib_rows;
 void index_crib_ends(const set<tuple<int,int,int>>& observations){
  map<pair<int,int>,int> transition;
  for(const auto& l:links)transition.emplace(make_pair(l.b,l.f),l.c);
  for(size_t b=0;b<knowntext.size();++b){
   const auto& known=knowntext[b];
   int length=find(known.begin(),known.end(),-1)-known.begin();
   int at=a, count=0;
   while(count<length){
    int x=known[count];
    if(!observations.count({at-a,readers[x],fullcipher[b][count]}))break;
    ++count;
    if(count==length)break;
    auto edge=transition.find({at,x});
    if(edge==transition.end()){--count;break;}
    at=edge->second;
   }
   // Use an anchor only when the graph covers the whole initial crib.
   if(count!=length){length=0;at=a;}
   Mask rows=0;
   for(int i=0;i+1<length;++i)rows|=Mask(1)<<known[i];
   crib_rows.push_back(rows);
   crib_position.push_back(length);
   crib_end.push_back(at);
  }
 }

 vector<int> readers;
 void makecatalogue(){
  catalogue.resize(a); vector<int> id(n);iota(id.begin(),id.end(),0);
  for(int x=0;x<a;++x){
   auto add=[&](const vector<int>& row){for(int r:readers)if((row[r]+1)%n==readers[x])return;catalogue[x].push_back(row);};
   add(id);if(!x)continue;
   for(int u=0;u<n;++u)for(int v=u+1;v<n;++v)for(int w=v+1;w<n;++w){
    auto row=id;row[u]=v;row[v]=w;row[w]=u;add(row);
    row=id;row[u]=w;row[w]=v;row[v]=u;add(row);
    for(int z=w+1;z<n;++z){
     row=id;swap(row[u],row[v]);swap(row[w],row[z]);add(row);
     row=id;swap(row[u],row[w]);swap(row[v],row[z]);add(row);
     row=id;swap(row[u],row[z]);swap(row[v],row[w]);add(row);
    }
   }
  }
 }
 // Optional BANK2 format: n a, then each letter's count and T rows.
 // Intersect in original catalogue order so a full bank preserves traversal.
 void allowlist(const string& path){
  if(path=="-")return;
  ifstream bank(path);int nn,aa;bank>>nn>>aa;
  if(!bank||nn!=n||aa!=a)throw runtime_error("bad row bank dimensions");
  for(int x=0;x<a;++x){
   int count;bank>>count;if(!bank||count<0)throw runtime_error("bad row bank count");
   set<vector<int>> allowed;
   for(int j=0;j<count;++j){vector<int> row(n);for(int&v:row)bank>>v;
    if(!bank)throw runtime_error("truncated row bank");allowed.insert(row);}
   vector<vector<int>> filtered;
   for(const auto&row:catalogue[x])if(allowed.erase(row))filtered.push_back(row);
   if(!allowed.empty())throw runtime_error("illegal row in bank");
   catalogue[x].swap(filtered);
  }
  string extra;if(bank>>extra)throw runtime_error("trailing row bank content");
 }
 bool legalfilter(int p){
  vector<Mask> unions(n,0);int count=0;
  for(const auto& row:catalogue[p]){
   bool ok=true;for(int r=0;r<n;++r)if(!(d[ix(p,r)]&(Mask(1)<<((row[r]+1)%n)))){ok=false;break;}
   if(ok){++count;for(int r=0;r<n;++r)unions[r]|=Mask(1)<<((row[r]+1)%n);}
  }
  if(!count)return false;
  for(int r=0;r<n;++r)if(!reduce(ix(p,r),unions[r]))return false;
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
   if(seen_text.insert(packed(e.text)).second){
    ofstream log(out+".texts.jsonl",ios::app);log.precision(17);
    log<<"{\"rank\":"<<seen_text.size()<<",\"seconds\":"<<elapsed()<<",\"key_visit\":"<<survivors<<",\"witness\":";
    keyjson(log,k,e);log<<"}\n";log.flush();
   }
   if(!havecert||e.lm>certeval.lm){havecert=true;certkey=k;certeval=e;}
  }
 }
 void keyjson(ostream& o,const Key& k,const Eval& e){
  o<<"{\"S_unknown_mean\":"<<fullS(e.text)<<",\"q\":[";for(int r=0;r<n;++r){if(r)o<<',';o<<k.q[r];}o<<"],\"T\":[";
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
  for(int x=0;x<a;++x){bool found=false;
   for(const auto& row:catalogue[x]){
    bool ok=true;for(int r=0;r<n;++r)if(!(d[ix(x,r)]&(Mask(1)<<((row[r]+1)%n)))){ok=false;break;}
    if(ok){for(int r=0;r<n;++r)flat.push_back((row[r]+1)%n);found=true;break;}
   }if(!found)throw runtime_error("no canonical legal row");
  }
  // Name cells are fixed by the unchanged prefix MRV before tracing.
  for(int r=0;r<n;++r){if(pc(d[ix(a,r)])!=1)throw runtime_error("unfixed canonical name");flat.push_back(bit(d[ix(a,r)]));}
  return flat;
 }
 uint64_t expansion_hash=1469598103934665603ull, stop_nodes=0; bool logpath=false; ofstream pathlog;
 void hashword(uint64_t v){for(int i=0;i<8;++i){expansion_hash^=(v&255);expansion_hash*=1099511628211ull;v>>=8;}}
 void observe(int depth,uint64_t serial){hashword(depth);hashword(serial);if(logpath){uint32_t dd=depth;pathlog.write((char*)&dd,4);for(int p=0;p<a+1;++p)for(int r=0;r<n;++r){Mask z=d[ix(p,r)];pathlog.write((char*)&z,4);}}}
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
 bool perm(int p){
  if(p<a&&!legalfilter(p))return false;
  // A fully fixed bijection is already a supported perfect matching.
  // Check both sides explicitly before skipping the general matching pass.
  Mask used=0;
  bool singleton=true;
  for(int r=0;r<n;++r){
   Mask v=d[ix(p,r)];
   if(pc(v)!=1 || (used&v) || d[ix(p,bit(v),true)]!=(Mask(1)<<r)){
    singleton=false;
    break;
   }
   used|=v;
  }
  if(singleton&&(p>=a||p==0||support>=4))return true;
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
 bool propagate(){
  while(head<queue.size()){
   int id=queue[head++];dirty[id]=0;++propops;
   if((propops&255)==0){struct rusage rr{};getrusage(RUSAGE_SELF,&rr);if(rr.ru_maxrss>3ull*1024*1024*1024)throw runtime_error("RSS_CAP_3_GIB");if(elapsed()>=cap)throw Stop();}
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
 int fixed(){int z=0;for(int j=0;j<a;++j)for(int r=0;r<n;++r)z+=pc(d[ix(j,r)])==1;return z;}
 vector<int> key(){vector<int>k;for(int j=0;j<a+1;++j)for(int r=0;r<n;++r)k.push_back(bit(d[ix(j,r)]));return k;}
 void output(){
  string temp=out+".tmp";ofstream o(temp);o.precision(17);struct rusage ru{};getrusage(RUSAGE_SELF,&ru);
  o<<'{';ng_output(o);
  o<<"\"state_domain_masks\":"<<state_domain_masks<<",\"root_variable_masks\":"<<root_variable_masks<<",";
  o<<"\"expansion_hash\":"<<expansion_hash<<",\"frontier_cap\":"<<frontier_cap<<",\"frontier_peak\":"<<frontier_peak<<",\"beam_pruned\":"<<beam_pruned<<",\"enqueued\":"<<enqueued<<",\"expanded\":"<<expanded<<",\"distinct_texts\":"<<seen_text.size()<<",\"partial_text_revisits\":"<<partial_text_revisits<<",\"invalid_suffixes\":"<<invalid_suffixes<<",\"trace_queries\":"<<trace_queries<<",\"status\":\""<<status<<"\",\"elapsed_seconds\":"<<elapsed()<<",\"root_seconds\":"<<rootseconds<<",\"root_complete\":"<<(rootdone?"true":"false")<<",\"root_consistent\":"<<(rootok?"true":"false")<<",\"root_fixed\":"<<rootfixed<<",\"best_search_fixed\":"<<bestfixed<<",\"nodes\":"<<nodes<<",\"failures\":"<<fails<<",\"propagator_operations\":"<<propops<<",\"restarts\":"<<restart_count<<",\"maximum_depth\":"<<maxdepth<<",\"peak_trail_entries\":"<<peaktrail<<",\"peak_rss_bytes\":"<<ru.ru_maxrss<<",\"solutions\":[";
  for(size_t k=0;k<solutions.size();++k){if(k)o<<',';o<<'[';for(size_t i=0;i<solutions[k].size();++i){if(i)o<<',';o<<solutions[k][i];}o<<']';}o<<"],\"prefix_completions\":"<<survivors<<",\"certified_completions\":"<<certificates<<",\"first_certificate_seconds\":"<<firstcert<<",\"best\":";
  if(havebest)keyjson(o,bestkey,besteval);else o<<"null";
  o<<",\"certified_best\":";if(havecert)keyjson(o,certkey,certeval);else o<<"null";
  o<<",\"root_domains\":[";
  // Captured separately at the root; search guesses are never called permanent fixes.
  for(size_t i=0;i<rootdomains.size();++i){if(i)o<<',';o<<rootdomains[i];}o<<"]}\n";o.close();rename(temp.c_str(),out.c_str());lastwrite=elapsed();
 }
 vector<Mask>rootdomains;
 int legacy_dfs(int depth,uint64_t limit){
  if(elapsed()>=cap)throw Stop();if(nodes>=limit)return 2;
  if(elapsed()-lastwrite>5)output();
  ++nodes;maxdepth=max(maxdepth,depth);bestfixed=max(bestfixed,fixed());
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
  ++nodes;maxdepth=max(maxdepth,depth);bestfixed=max(bestfixed,fixed());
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
    if(seen_text.count(packed(text))){++partial_text_revisits;return 0;}
    auto flat=canonical();leaf(flat);
    if(!seen_text.count(packed(text)))throw runtime_error("trace/certificate disagreement");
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
 size_t beam_width=20000,frontier_cap=0,frontier_peak=0;
 size_t state_domain_masks=0,root_variable_masks=0;
 uint64_t beam_pruned=0,enqueued=0,expanded=0;
 double partial_progress_bonus=.35;
 double Sletter(const vector<int>& body,int x){
  int order=min(5,int(body.size())+1),off=0,z=27,code=0;
  for(int k=1;k<order;++k){off+=z;z*=27;}
  for(int k=int(body.size())-order+1;k<int(body.size());++k)code=code*27+body[k];
  return slp[off+code*27+x];
 }
 struct Partial{int need=-1,decided=0;double sum=0;bool bad=false;vector<vector<int>> text;};
 Partial partial(){
  Partial outp;
  Mask fixed_rows=0;
  for(int p=0;p<=a;++p){
   bool fixed_row=true;
   for(int r=0;r<n;++r)if(pc(d[ix(p,r)])!=1){fixed_row=false;break;}
   if(fixed_row)fixed_rows|=Mask(1)<<p;
  }
  for(size_t b=0;b<fullcipher.size();++b){
   // This shortcut only crosses a crib the original trace would have
   // completely resolved. Its first unresolved cell and score are unchanged.
   bool skip=(fixed_rows&(Mask(1)<<a))&&!(crib_rows[b]&~fixed_rows);
   int known_prefix=skip?crib_position[b]:0;
   int anchor=known_prefix?known_prefix-1:0;
   int deck=known_prefix?crib_end[b]:a;
   vector<int> pos(n,-1),upto(n,anchor);
   vector<int> body(knowntext[b].begin(),knowntext[b].begin()+known_prefix);
   body.reserve(fullcipher[b].size());
   bool blocked_here=false;
   for(size_t t=known_prefix;t<fullcipher[b].size();++t){
    int g=fullcipher[b][t],need=-1;
    if(pos[g]<0){int v=ix(deck,g,true);++trace_queries;if(pc(d[v])>1)need=v;else pos[g]=bit(d[v]);}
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
 int prefix_choice(){
  int bv=-1,sz=100;double score=-1;
  // The same prefix MRV and needed-cell branching as the DFS control.
  for(int p=1;p<a+1;++p){if(p<a&&!freq[p])continue;
   for(int r=0;r<n;++r){int v=ix(p,r),cnt=pc(d[v]);if(cnt<2)continue;
    double weight=(p<a?freq[p]+activity[p]:1.0);
    if(freq_order&&p<a){weight=knownfreq[p];
     if(bv<0||weight>score||(weight==score&&cnt<sz)){sz=cnt;score=weight;bv=v;}}
    else if(!freq_order&&(cnt<sz||(cnt==sz&&weight>score))){sz=cnt;score=weight;bv=v;}
   }
  }return bv;
 }

 // A frozen1370 branch restricts an action-row cell (or a Q naming cell),
 // rather than assigning a whole row. Retain BOTH equality and exclusion
 // literals: forgetting name or exclusion decisions would make learning unsound.
 struct Literal{int v;Mask allowed;};
 bool nogood=false,ng_full=false;uint64_t ng_prunes=0,ng_min_calls=0,ng_bytes=0,ng_literals=0;
 double ng_seconds=0;vector<Mask> ng_root;vector<Literal> literals;
 unordered_map<uint64_t,uint32_t> literal_ids;
 vector<vector<uint32_t>> nogoods;unordered_map<uint32_t,vector<uint32_t>> ng_index;
 set<vector<uint32_t>> ng_unique;map<size_t,uint64_t> ng_hist,ng_letter_hist;
 vector<uint32_t> decisions,best_decisions;int best_decided=-1;double best_priority=-1e100;
 uint32_t intern(int v,Mask allowed){uint64_t key=(uint64_t(v)<<32)|allowed;auto it=literal_ids.find(key);if(it!=literal_ids.end())return it->second;uint32_t id=literals.size();literals.push_back({v,allowed});literal_ids.emplace(key,id);return id;}
 bool ng_contains(const vector<uint32_t>& ds){
  if(!nogood||nogoods.empty())return false;
  unordered_set<uint32_t> present(ds.begin(),ds.end());
  for(uint32_t lit:ds){auto it=ng_index.find(lit);if(it==ng_index.end())continue;
   for(uint32_t ni:it->second){bool all=true;for(auto l:nogoods[ni])if(!present.count(l)){all=false;break;}if(all){++ng_prunes;return true;}}
  }
  // An empty nogood means the root itself is contradictory.
  if(ng_unique.count(vector<uint32_t>{})){++ng_prunes;return true;}return false;
 }
 bool replay_conflict(const vector<uint32_t>& ds){
  d=ng_root;clearq();trail.clear();bool ok=true;
  for(auto id:ds){auto l=literals[id];if(!reduce(l.v,l.allowed)){ok=false;break;}}
  if(ok)ok=propagate();clearq();trail.clear();++ng_min_calls;return !ok;
 }
 void learn(const vector<uint32_t>& ds){
  if(!nogood||ng_full)return;
  double began=elapsed();auto saved_d=std::move(d);auto saved_trail=std::move(trail);clearq();
  vector<uint32_t> core=ds;sort(core.begin(),core.end());core.erase(unique(core.begin(),core.end()),core.end());
  try{
   size_t j=0;int tries=0;
   while(j<core.size()&&tries<ng_cap){auto test=core;test.erase(test.begin()+j);++tries;
    if(replay_conflict(test))core.swap(test);else ++j;
   }
  }catch(...){d=std::move(saved_d);trail=std::move(saved_trail);clearq();ng_seconds+=elapsed()-began;throw;}
  d=std::move(saved_d);trail=std::move(saved_trail);clearq();ng_seconds+=elapsed()-began;
  if(ng_unique.count(core))return;
  // Conservative accounting includes vector/set/index allocation overhead.
  uint64_t added=256+uint64_t(core.size())*48;
  if(nogoods.size()>=200000||ng_bytes+added>(512ull<<20)){ng_full=true;return;}
  uint32_t ni=nogoods.size();ng_unique.insert(core);nogoods.push_back(core);ng_bytes+=added;ng_literals+=core.size();++ng_hist[core.size()];
  set<int> letters;for(auto id:core)letters.insert(literals[id].v/(2*n));++ng_letter_hist[letters.size()];
  if(!core.empty()){auto anchor=*min_element(core.begin(),core.end(),[&](auto x,auto y){return ng_index[x].size()<ng_index[y].size();});ng_index[anchor].push_back(ni);}
 }
 void ng_output(ostream&o){
  o<<"\"freq_order\":"<<(freq_order?"true":"false")<<",\"ng_cap\":"<<ng_cap<<",";
  o<<"\"nogood_enabled\":"<<(nogood?"true":"false")<<",\"nogood_prunes\":"<<ng_prunes<<",\"nogood_count\":"<<nogoods.size()<<",\"nogood_store_bytes\":"<<ng_bytes<<",\"nogood_store_capped\":"<<(ng_full?"true":"false")<<",\"nogood_mean_size\":"<<(nogoods.empty()?0:double(ng_literals)/nogoods.size())<<",\"minimisation_seconds\":"<<ng_seconds<<",\"minimisation_propagations\":"<<ng_min_calls<<",\"nogood_sizes\":{";
  bool first=true;for(auto [sz,count]:ng_hist){if(!first)o<<',';first=false;o<<'"'<<sz<<"\":"<<count;}o<<"},\"nogood_letter_sizes\":{";first=true;for(auto [sz,count]:ng_letter_hist){if(!first)o<<',';first=false;o<<'"'<<sz<<"\":"<<count;}o<<"},\"best_state_decided\":"<<best_decided<<",\"best_state_decisions\":[";
  for(size_t j=0;j<best_decisions.size();++j){if(j)o<<',';auto l=literals[best_decisions[j]];o<<'['<<l.v<<','<<l.allowed<<']';}o<<"],";
 }
 void ng_dump(){if(!nogood)return;ofstream f(out+".nogoods.jsonl");for(auto&core:nogoods){f<<'[';for(size_t j=0;j<core.size();++j){if(j)f<<',';auto l=literals[core[j]];f<<'['<<l.v<<','<<l.allowed<<']';}f<<"]\n";}}
 struct FrozenBeamSize{vector<Mask> domains;double priority;int decided,depth;uint64_t serial;vector<uint32_t> decisions;};
 struct BeamState{vector<Mask> domains;double priority;int decided,depth;uint64_t serial;vector<uint32_t> decisions;bool truth=false;};
 struct BeamLess{bool operator()(const shared_ptr<BeamState>& x,const shared_ptr<BeamState>& y)const{
  return make_tuple(x->priority,x->decided,x->depth,UINT64_MAX-x->serial)<make_tuple(y->priority,y->decided,y->depth,UINT64_MAX-y->serial);
 }};
 void best_first(){
  multiset<shared_ptr<BeamState>,BeamLess> frontier;
  int unknown=0;for(const auto&row:knowntext)for(int x:row)unknown+=x<0;
  vector<size_t> variable;
  for(size_t i=0;i<d.size();++i)if(pc(d[i])>1)variable.push_back(i);
  const bool compressed=variable.size()*2<d.size();
  // In the widened frontier, reward longer resolved suffixes so a shorter,
  // high-mean prefix does not take precedence by score alone.
  const double progress_bonus=compressed?.75:partial_progress_bonus;
  const vector<Mask> root=compressed?d:vector<Mask>{};
  root_variable_masks=variable.size();
  state_domain_masks=compressed?variable.size():d.size();
  size_t estimated_state_bytes=state_domain_masks*sizeof(Mask)+(sizeof(FrozenBeamSize)-sizeof(vector<uint32_t>))+128;
  frontier_cap=beam_width?min(beam_width,max(size_t(1),size_t(256ull<<20)/estimated_state_bytes)):0;
  if(nogood)ng_root=d;
  auto enqueue=[&](int depth,uint64_t parent=UINT64_MAX,int edge_v=-1,Mask edge_mask=0){
   if(ng_contains(decisions))return;
   Partial p=partial();if(p.bad){++invalid_suffixes;return;}
   auto st=make_shared<BeamState>();
   if(compressed){
    st->domains.reserve(variable.size());
    for(size_t i:variable)st->domains.push_back(d[i]);
   }else st->domains=d;
   st->decided=p.decided;st->depth=depth;st->serial=enqueued++;if(nogood)st->decisions=decisions;
   st->priority=(p.decided?p.sum/p.decided:-3.5)+progress_bonus*double(p.decided)/max(1,unknown);
   if(nogood&&(st->decided>best_decided||(st->decided==best_decided&&st->priority>best_priority))){best_decided=st->decided;best_priority=st->priority;best_decisions=decisions;}
   if(diag)graph<<st->serial<<' '<<parent<<' '<<depth<<' '<<edge_v<<' '<<edge_mask<<' '<<st->priority<<' '<<st->decided<<'\n';
   st->truth=truthcompatible();
   frontier.insert(std::move(st));
   if(frontier_cap&&frontier.size()>frontier_cap){if(tracker&&(*frontier.begin())->truth)truthlog<<"PRUNE "<<(*frontier.begin())->serial<<' '<<(*frontier.begin())->depth<<' '<<(*frontier.begin())->priority<<'\n';frontier.erase(frontier.begin());++beam_pruned;}
   frontier_peak=max(frontier_peak,frontier.size());
  };
  enqueue(0);
  while(!frontier.empty()){
   if(elapsed()>=cap)throw Stop();if(elapsed()-lastwrite>5)output();
   int truthrank=-1,truthdepth=-1;double truthpriority=0;
   if(tracker){int rank=0;for(auto ri=frontier.rbegin();ri!=frontier.rend();++ri){++rank;if((*ri)->truth){truthrank=rank;truthdepth=(*ri)->depth;truthpriority=(*ri)->priority;break;}}}
   auto it=prev(frontier.end());auto st=*it;frontier.erase(it);if(ng_contains(st->decisions))continue;
   if(diag)expanded_log<<st->serial<<' '<<st->depth<<' '<<st->priority<<' '<<st->decided<<'\n';
   if(tracker)truthlog<<"POP "<<st->serial<<' '<<st->depth<<' '<<st->truth<<' '<<truthrank<<' '<<truthdepth<<' '<<truthpriority<<' '<<frontier.size()<<'\n';
   if(compressed){
    d=root;
    for(size_t j=0;j<variable.size();++j)d[variable[j]]=st->domains[j];
   }else d=std::move(st->domains);
   int depth=st->depth;if(nogood)decisions=st->decisions;
   clearq();trail.clear();++nodes;++expanded;maxdepth=max(maxdepth,depth);bestfixed=max(bestfixed,fixed());
   observe(depth,st->serial);if(stop_nodes&&nodes>=stop_nodes){status="NODE_SLICE";return;}
   int bv=prefix_choice();
   if(bv<0){
    Partial p=partial();if(p.bad){++invalid_suffixes;continue;}bv=p.need;
    if(bv<0){
     if(seen_text.count(packed(p.text))){++partial_text_revisits;continue;}
     leaf(canonical());if(!seen_text.count(packed(p.text)))throw runtime_error("beam trace/certificate disagreement");
     if(enumlim>0&&survivors>=uint64_t(enumlim)){status="SAT";return;}continue;
    }
   }
   int bp=bv/(2*n),br=bv%n;bool inverse=(bv%(2*n))>=n;Mask opts=d[bv];
   int y=bit(opts),baseline=inverse?(br+n-1)%n:(br+1)%n;
   if(bp<a&&support<n&&(opts&(Mask(1)<<baseline)))y=baseline;
   size_t mark=trail.size();
   for(int arm=0;arm<2;++arm){
    Mask allowed=arm==0?(Mask(1)<<y):(full&~(Mask(1)<<y));
    if(nogood)decisions.push_back(intern(bv,allowed));
    if(!ng_contains(decisions)){
     bool ok=reduce(bv,allowed);
     if(ok&&propagate())enqueue(depth+1,st->serial,bv,allowed);else{++fails;learn(decisions);if(bp<a)activity[bp]+=1.0;}
    }
    if(nogood)decisions.pop_back();undo(mark);
   }
  }
  exhaustive=beam_pruned==0;status=exhaustive?(survivors?"ALL":"UNSAT"):"BEAM_EXHAUSTED";
 }


 bool probe_mode=false;int probe_parity=0;string domainpath="-";uint64_t tested_rows=0,tested_cells=0,rejected_rows=0,rejected_cells=0;int empty_letter=-1;
 bool compatible(int x,const vector<int>&row){for(int r=0;r<n;++r)if(!(d[ix(x,r)]&(Mask(1)<<((row[r]+1)%n))))return false;return true;}
 bool compact_rows(){for(int x=0;x<a;++x){auto&bank=catalogue[x];bank.erase(remove_if(bank.begin(),bank.end(),[&](const auto&r){return !compatible(x,r);}),bank.end());if(bank.empty()){empty_letter=x;return false;}}return true;}
 void probe_output(){
  compact_rows();ofstream bank(out+".bank");bank<<n<<' '<<a<<'\n';for(auto&rows:catalogue){bank<<rows.size()<<'\n';for(auto&row:rows){for(int v:row)bank<<v<<' ';bank<<'\n';}}
  ofstream dom(out+".domains",ios::binary);dom.write((char*)d.data(),d.size()*sizeof(Mask));
  ofstream o(out);o.precision(17);struct rusage ru{};getrusage(RUSAGE_SELF,&ru);
  o<<"{\"status\":\""<<status<<"\",\"elapsed_seconds\":"<<elapsed()<<",\"root_consistent\":"<<(rootok?"true":"false")<<",\"root_fixed\":"<<fixed()<<",\"empty_letter\":"<<empty_letter<<",\"tested_rows\":"<<tested_rows<<",\"tested_cells\":"<<tested_cells<<",\"rejected_rows\":"<<rejected_rows<<",\"rejected_cells\":"<<rejected_cells<<",\"peak_rss_bytes\":"<<ru.ru_maxrss<<"}\n";
 }
 void probe_run(){
  // Each worker uses a frozen snapshot. Every removal follows a completed
  // contradiction with the original propagator. Incomplete trials are undone.
  try{
   rootok=propagate();if(!rootok){status="UNSAT";probe_output();return;}
   if(domainpath!="-"){ifstream dom(domainpath,ios::binary);vector<Mask>old(d.size());dom.read((char*)old.data(),old.size()*sizeof(Mask));if(!dom)throw runtime_error("bad domains");for(size_t v=0;v<d.size();++v)if(!reduce(v,old[v])){rootok=false;break;}if(rootok)rootok=propagate();}
   if(!rootok||!compact_rows()){status="UNSAT";probe_output();return;}
   trail.clear();
   for(int x=1;x<a;++x)if(x%2==probe_parity){
    for(size_t j=0;j<catalogue[x].size();){
     if(elapsed()>=cap)throw Stop();auto row=catalogue[x][j];size_t mark=trail.size();bool ok=true;
     try{for(int r=0;r<n;++r)if(!assign(x,r,(row[r]+1)%n)){ok=false;break;}if(ok)ok=propagate();}catch(Stop&){undo(mark);throw;}
     undo(mark);++tested_rows;
     if(!ok){catalogue[x].erase(catalogue[x].begin()+j);++rejected_rows;schedule(x);if(!propagate()){rootok=false;status="UNSAT";probe_output();return;}trail.clear();}else ++j;
    }
   }
   // Q's hidden name cells, including the two nonreader card labels. Forward
   // assignments also impose their inverse assignment through reduce().
   for(int r=0;r<n;++r)if(r%2==probe_parity){int v=ix(a,r);Mask opts=d[v];if(pc(opts)<2)continue;
    while(opts){int y=bit(opts);opts&=opts-1;if(!(d[v]&(Mask(1)<<y)))continue;if(elapsed()>=cap)throw Stop();size_t mark=trail.size();bool ok;
     try{ok=reduce(v,Mask(1)<<y)&&propagate();}catch(Stop&){undo(mark);throw;}undo(mark);++tested_cells;
     if(!ok){++rejected_cells;if(!reduce(v,full&~(Mask(1)<<y))||!propagate()){rootok=false;status="UNSAT";probe_output();return;}trail.clear();}
    }
   }
   status="ROUND_DONE";
  }catch(Stop&){status="CAPPED";}probe_output();
 }
 void run(){
  try{
   rootok=propagate();rootdone=true;rootseconds=elapsed();rootfixed=fixed();bestfixed=rootfixed;
   for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)rootdomains.push_back(d[ix(p,r)]);
   output();if(!rootok){status="UNSAT";exhaustive=true;output();return;}
   trail.clear();best_first();
  }catch(Stop&){status="CAPPED";}output();
 }
 void read(string path){
  ifstream in(path);in>>n>>a>>support>>cap>>enumlim>>seed>>restarts;full=(Mask(1)<<n)-1;rng.seed(seed);
  vector<int>q(n),T(a*n);for(auto&v:q)in>>v;for(auto&v:T)in>>v;
  readers.resize(a);for(int x=0;x<a;++x)readers[x]=n*x/a;makecatalogue();
  int edges,obs;in>>states>>edges>>obs;int np=a+states;d.assign(np*2*n,full);adj.resize(np);freq.assign(a,0);activity.assign(a,0);
  for(int i=0;i<edges;++i){int b,c,x;in>>b>>c>>x;links.push_back({a+b,x,a+c});adj[a+b].push_back(i);adj[x].push_back(i);adj[a+c].push_back(i);++freq[x];}
  dirty.assign(np+edges,0);
  for(int p=0;p<np;++p)schedule(p);for(int l=0;l<edges;++l)schedule(np+l);
  bool ok=true;for(int r=0;r<n;++r)if(q[r]>=0)ok=assign(a,r,q[r])&&ok;
  for(int x=0;x<a;++x)for(int r=0;r<n;++r){if(T[x*n+r]>=0)ok=assign(x,r,(T[x*n+r]+1)%n)&&ok;
   if(x==0)ok=assign(x,r,(r+1)%n)&&ok;
   if(r==n)abort();}
  for(int x=1;x<a;++x)for(int j=0;j<a;++j)ok=reduce(ix(x,n*j/a),full&~(Mask(1)<<(n*x/a)))&&ok;
  set<tuple<int,int,int>> observations;
  for(int i=0;i<obs;++i){
   int g,p,y;in>>g>>p>>y;ok=assign(a+g,p,y)&&ok;
   observations.emplace(g,p,y);
  }
  int blocksize=0;in>>blocksize;blocked.resize(blocksize);for(auto&v:blocked)in>>v;
  int msg;in>>msg;knowntext.resize(msg);fullcipher.resize(msg);
  for(int b=0;b<msg;++b){int z;in>>z;fullcipher[b].resize(z);knowntext[b].resize(z);for(int&y:fullcipher[b])in>>y;for(int&x:knowntext[b])in>>x;}
  string lmpath;in>>lmpath>>keepall;
  index_crib_ends(observations);
  ::n=n;::a=a;::m=msg;::rs=readers;::ct=fullcipher;::crib=knowntext;::lookup.assign(n,-1);for(int x=0;x<a;++x)::lookup[readers[x]]=x;
  ::lp.resize(27+27*27+27*27*27+27*27*27*27);ifstream lm(lmpath,ios::binary);lm.read((char*)::lp.data(),::lp.size()*sizeof(double));if(!lm)throw runtime_error("bad LM");
  if(!in)throw runtime_error("bad input");string bankpath;if(in>>bankpath)allowlist(bankpath);
  knownfreq.assign(a,0);for(const auto&row:knowntext)for(int x:row)if(x>=0)++knownfreq[x];loadtracker();
  string spath;in>>spath>>beam_width;if(!in)throw runtime_error("missing S/beam");
  size_t sz=0,power=1;for(int k=1;k<=5;++k){power*=27;sz+=power;}slp.resize(sz);
  ifstream sf(spath,ios::binary);sf.read((char*)slp.data(),slp.size()*sizeof(double));if(!sf)throw runtime_error("bad S model");if(!ok){status="UNSAT";rootdone=true;rootok=false;rootfixed=fixed();rootseconds=elapsed();output();exit(0);}
 }
};
int main(int argc,char**argv){if(argc<3)return 2;
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 Solver s;s.start=chrono::steady_clock::now();s.out=argv[2];s.branch_all=false;
 for(int i=3;i<argc;++i){string arg=argv[i];if(arg=="--nogood")s.nogood=true;if(arg=="--freq-order")s.freq_order=true;if(arg=="--ng-cap"){s.ng_cap=stoi(argv[++i]);if(s.ng_cap<0)throw runtime_error("negative ng cap");s.nogood=true;}
 if(arg=="--diag"){s.diag=true;s.graph.open(s.out+".graph");s.expanded_log.open(s.out+".expanded");s.graph.precision(17);s.expanded_log.precision(17);}
 if(arg=="--truth-log"){s.trackpath=argv[++i];s.truthlog.open(s.out+".truth");s.truthlog.precision(17);}if(arg=="--probe"){s.probe_mode=true;s.probe_parity=stoi(argv[++i]);s.domainpath=argv[++i];}if(arg=="--domains")s.domainpath=argv[++i];if(arg=="--nodes")s.stop_nodes=stoull(argv[++i]);if(arg=="--logpath"){s.logpath=true;s.pathlog.open(s.out+".path.bin",ios::binary);}}
 try{s.read(argv[1]);if(s.probe_mode)s.probe_run();else{if(s.domainpath!="-"){ifstream f(s.domainpath,ios::binary);vector<Mask>ds(s.d.size());f.read((char*)ds.data(),ds.size()*sizeof(Mask));if(!f)throw runtime_error("bad domains");for(size_t v=0;v<ds.size();++v)if(!s.reduce(v,ds[v])){s.rootok=false;s.status="UNSAT";s.output();return 0;}}s.run();s.ng_dump();}}catch(exception&e){cerr<<e.what()<<'\n';return 3;}return 0;}
