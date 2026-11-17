// BLANKBEST1374 observational copy of LMBEST1370: global bounded best-first refill for synthetic card puzzles.
// Unchanged DFS is retained as an observationally logged equal-cap control.
// Trajectory propagation adapted from tp1335_solver.cpp. Frozen1298 evaluation.
#include "mc1383_eval.h"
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
#include <tuple>
#include <sstream>
#include <CommonCrypto/CommonDigest.h>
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
 bool rowcomplete=false, use_dfs=false, retainall=false;
 uint64_t scored_enqueues=0,scored_characters=0,branch_nodes=0,propagated_children=0;
 vector<int> legalrows(int x){vector<int> rows;for(int j=0;j<int(catalogue[x].size());++j){const auto&row=catalogue[x][j];bool ok=true;for(int r=0;r<n;++r)if(!(d[ix(x,r)]&(Mask(1)<<((row[r]+1)%n)))){ok=false;break;}if(ok)rows.push_back(j);}return rows;}
 bool setrow(int x,int j){for(int r=0;r<n;++r)if(!assign(x,r,(catalogue[x][j][r]+1)%n))return false;return true;}
 // ENGLADDER1378: truth is an observational log input, never a decision input.
 vector<int> truthvals,knownfreq; bool tracker=false,current_true=true;
 string experiment="unchanged"; uint64_t expansion_limit=0;
 CC_SHA256_CTX sequence_ctx; ofstream expansions;
 int truth_pruned=-1;
 void loadtracker(const string& path){
  CC_SHA256_Init(&sequence_ctx);expansions.open(out+".expansions.jsonl");
  knownfreq.assign(a,0);for(const auto&row:knowntext)for(int x:row)if(x>=0)++knownfreq[x];
  if(path=="-")return;tracker=true;ifstream f(path);
  vector<vector<int>> vals(adj.size(),vector<int>(n,-1));
  for(int&r:vals[a])f>>r;
  for(int x=0;x<a;++x)for(int&r:vals[x]){f>>r;r=(r+1)%n;}
  if(!f)throw runtime_error("bad logging truth key");
  bool change=true;while(change){change=false;for(auto l:links)if(vals[l.b][0]>=0&&vals[l.c][0]<0){
   for(int r=0;r<n;++r)vals[l.c][r]=vals[l.b][vals[l.f][r]];change=true;}}
  truthvals.assign(d.size(),-1);
  for(int p=0;p<int(vals.size());++p)for(int r=0;r<n;++r){if(vals[p][r]<0)throw runtime_error("unrooted logging trajectory");
   truthvals[ix(p,r)]=vals[p][r];truthvals[ix(p,vals[p][r],true)]=r;}
 }
 bool truthcompatible(){if(!tracker||!current_true)return false;
  for(size_t i=0;i<d.size();++i)if(!(d[i]&(Mask(1)<<truthvals[i])))return false;return true;}
 string sequencehash(){auto ctx=sequence_ctx;unsigned char h[32];CC_SHA256_Final(h,&ctx);string s;const char*z="0123456789abcdef";for(auto c:h){s+=z[c>>4];s+=z[c&15];}return s;}
 void observation_summary(){ofstream f(out+".observation.json");f<<"{\"sequence_sha256\":\""<<sequencehash()<<"\",\"expanded\":"<<expanded<<",\"tracker\":"<<(tracker?"true":"false")<<",\"truth_pruned_depth\":"<<truth_pruned<<"}\n";expansions.flush();}
 int legalcount(int x){int count=0;for(const auto&row:catalogue[x]){bool ok=true;
  for(int r=0;r<n;++r)if(!(d[ix(x,r)]&(Mask(1)<<((row[r]+1)%n)))){ok=false;break;}count+=ok;}return count;}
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
    logcertificate(k,e);
   }
   if(!havecert||e.lm>certeval.lm){havecert=true;certkey=k;certeval=e;}
  }
 }

 struct Saved{double S;uint64_t rank;string record;};
 vector<Saved> saved;
 string texthash(const vector<vector<int>>& text){
  string z=packed(text);unsigned char h[CC_SHA256_DIGEST_LENGTH];
  CC_SHA256(z.data(),CC_LONG(z.size()),h);static const char* hex="0123456789abcdef";string s;
  for(unsigned char b:h){s+=hex[b>>4];s+=hex[b&15];}return s;
 }
 double old_unknown(const vector<vector<int>>& text){
  double sum=0;int count=0;
  for(size_t b=0;b<text.size();++b){vector<int> body;
   for(size_t t=0;t<text[b].size();++t){int x=text[b][t];if(knowntext[b][t]<0){sum+=letterlp(body,x);++count;}body.push_back(x);}}
  return sum/max(1,count);
 }
 void logcertificate(const Key& k,const Eval& e){
  double S=fullS(e.text),old=old_unknown(e.text),when=elapsed();uint64_t rank=seen_text.size();
  if(rowcomplete||retainall){ofstream all(out+".alltexts.jsonl",ios::app);all.precision(17);all<<"{\"witness\":";keyjson(all,k,e);all<<"}\n";}
  ofstream meta(out+".certificates.jsonl",ios::app);meta.precision(17);
  meta<<"{\"rank\":"<<rank<<",\"seconds\":"<<when<<",\"S\":"<<S<<",\"old4\":"<<old<<",\"text_sha256\":\""<<texthash(e.text)<<"\"}\n";
  if(retainall||saved.size()<1000||S>saved.back().S){
   ostringstream log;log.precision(17);log<<"{\"rank\":"<<rank<<",\"seconds\":"<<when<<",\"key_visit\":"<<survivors<<",\"witness\":";
   keyjson(log,k,e);log<<"}";saved.push_back({S,rank,log.str()});
   stable_sort(saved.begin(),saved.end(),[](const Saved&x,const Saved&y){return x.S>y.S;});if(!retainall&&saved.size()>1000)saved.pop_back();
  }
 }
 void savecertificates(){
  ofstream f(out+".texts.jsonl.tmp");for(const auto& x:saved)f<<x.record<<'\n';f.close();
  rename((out+".texts.jsonl.tmp").c_str(),(out+".texts.jsonl").c_str());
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
   if((propops&255)==0){struct rusage ru{};getrusage(RUSAGE_SELF,&ru);if(ru.ru_maxrss>3ull*1024*1024*1024)throw runtime_error("RSS_3_GIB");if(elapsed()>=cap)throw Stop();}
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
  observation_summary();
  savecertificates();
  string temp=out+".tmp";ofstream o(temp);o.precision(17);struct rusage ru{};getrusage(RUSAGE_SELF,&ru);
  o<<"{\"scored_enqueues\":"<<scored_enqueues<<",\"scored_characters\":"<<scored_characters<<",\"branch_nodes\":"<<branch_nodes<<",\"propagated_children\":"<<propagated_children<<",\"first_prune_depth\":"<<first_prune_depth<<",\"first_discarded_depth\":"<<first_discarded_depth<<",\"first_prune_seconds\":"<<first_prune_seconds<<",\"frontier_cap\":"<<frontier_cap<<",\"frontier_peak\":"<<frontier_peak<<",\"beam_pruned\":"<<beam_pruned<<",\"enqueued\":"<<enqueued<<",\"expanded\":"<<expanded<<",\"distinct_texts\":"<<seen_text.size()<<",\"partial_text_revisits\":"<<partial_text_revisits<<",\"invalid_suffixes\":"<<invalid_suffixes<<",\"trace_queries\":"<<trace_queries<<",\"status\":\""<<status<<"\",\"elapsed_seconds\":"<<elapsed()<<",\"root_seconds\":"<<rootseconds<<",\"root_complete\":"<<(rootdone?"true":"false")<<",\"root_consistent\":"<<(rootok?"true":"false")<<",\"root_fixed\":"<<rootfixed<<",\"best_search_fixed\":"<<bestfixed<<",\"nodes\":"<<nodes<<",\"failures\":"<<fails<<",\"propagator_operations\":"<<propops<<",\"restarts\":"<<restart_count<<",\"maximum_depth\":"<<maxdepth<<",\"peak_trail_entries\":"<<peaktrail<<",\"peak_rss_bytes\":"<<ru.ru_maxrss<<",\"solutions\":[";
  for(size_t k=0;k<solutions.size();++k){if(k)o<<',';o<<'[';for(size_t i=0;i<solutions[k].size();++i){if(i)o<<',';o<<solutions[k][i];}o<<']';}o<<"],\"prefix_completions\":"<<survivors<<",\"certified_completions\":"<<certificates<<",\"first_certificate_seconds\":"<<firstcert<<",\"best\":";
  o<<"null";
  o<<",\"certified_best\":";o<<"null";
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

 int complete_dfs(int depth){
  if(elapsed()>=cap)throw Stop();++nodes;++expanded;maxdepth=max(maxdepth,depth);
  int bv=prefix_choice();if(bv<0){auto p=partial();if(p.bad)return 0;bv=p.need;
   if(bv<0){if(!seen_text.count(packed(p.text)))leaf(canonical());return 0;}}
  int bp=bv/(2*n);size_t mark=trail.size();
  if(bp<a){auto rows=legalrows(bp);for(int j:rows){if(setrow(bp,j)&&propagate())complete_dfs(depth+1);else ++fails;undo(mark);}}
  else {int y=bit(d[bv]);for(int arm=0;arm<2;++arm){if((arm==0?reduce(bv,Mask(1)<<y):reduce(bv,full&~(Mask(1)<<y)))&&propagate())complete_dfs(depth+1);else ++fails;undo(mark);}}
  return 0;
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
 int first_prune_depth=-1,first_discarded_depth=-1;double first_prune_seconds=-1;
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
 int prefix_choice(){
  // One input-only change: supplied-text frequency estimates unknown frequency.
  // MRV within the most frequent observed letter; then original name/trace logic.
  if(experiment=="frequent"){
   int pick=-1,weight=-1,small=100;
   for(int p=1;p<a;++p){if(!freq[p])continue;for(int r=0;r<n;++r){int v=ix(p,r),cnt=pc(d[v]);if(cnt<2)continue;
    if(knownfreq[p]>weight||(knownfreq[p]==weight&&cnt<small)){pick=v;weight=knownfreq[p];small=cnt;}}}
   if(pick>=0)return pick;
  }

  int bv=-1,sz=100;double score=-1;
  // The same prefix MRV and needed-cell branching as the DFS control.
  for(int p=1;p<a+1;++p){if(p<a&&!freq[p])continue;
   for(int r=0;r<n;++r){int v=ix(p,r),cnt=pc(d[v]);if(cnt<2)continue;
    double weight=(p<a?freq[p]+activity[p]:1.0);
    if(cnt<sz||(cnt==sz&&weight>score)){sz=cnt;score=weight;bv=v;}
   }
  }return bv;
 }
 struct BeamState{vector<Mask> domains;double priority;int decided,depth;uint64_t serial;bool truth=false;int subtree=-1;};
 struct BeamLess{bool operator()(const shared_ptr<BeamState>& x,const shared_ptr<BeamState>& y)const{
  return make_tuple(x->priority,x->decided,x->depth,UINT64_MAX-x->serial)<make_tuple(y->priority,y->decided,y->depth,UINT64_MAX-y->serial);
 }};
 bool fair=false;
 vector<uint64_t> subtree_expanded;
 void best_first(){
  multiset<shared_ptr<BeamState>,BeamLess> frontier;
  int unknown=0;for(const auto&row:knowntext)for(int x:row)unknown+=x<0;
  size_t estimated_state_bytes=d.size()*sizeof(Mask)+sizeof(BeamState)+128;
  frontier_cap=beam_width?min(beam_width,max(size_t(1),size_t(beam_width>20000?(1ull<<30):(256ull<<20))/estimated_state_bytes)):0;
  auto enqueue=[&](int depth,int subtree){
   Partial p=partial();if(p.bad){++invalid_suffixes;return;}
   scored_enqueues+=p.decided>0;scored_characters+=p.decided;
   auto st=make_shared<BeamState>();st->domains=d;st->decided=p.decided;st->depth=depth;st->serial=enqueued++;
   st->truth=truthcompatible();st->subtree=subtree;
   st->priority=(p.decided?p.sum/p.decided:-3.5)+partial_progress_bonus*double(p.decided)/max(1,unknown);
   frontier.insert(std::move(st));
   if(frontier_cap&&frontier.size()>frontier_cap){if(!beam_pruned){first_prune_depth=depth;first_discarded_depth=(*frontier.begin())->depth;first_prune_seconds=elapsed();}if((*frontier.begin())->truth)truth_pruned=(*frontier.begin())->depth;frontier.erase(frontier.begin());++beam_pruned;}
   frontier_peak=max(frontier_peak,frontier.size());
  };
  enqueue(0,-1);
  while(!frontier.empty()){
   if(elapsed()>=cap)throw Stop();if(elapsed()-lastwrite>5)output();
   if(expansion_limit&&expanded>=expansion_limit){status="NODE_LIMIT";return;}
   int truthrank=-1,truthdepth=-1,truthdecided=-1;double truthpriority=0;
   if(tracker){int rank=0;for(auto ri=frontier.rbegin();ri!=frontier.rend();++ri){++rank;if((*ri)->truth){truthrank=rank;truthdepth=(*ri)->depth;truthdecided=(*ri)->decided;truthpriority=(*ri)->priority;break;}}}
   auto it=prev(frontier.end());
   // FAIRGATE: score ties share work across the first decision's subtrees.
   // Scan in the historical order; that order resolves equal expansion counts.
   if(fair){double top=(*it)->priority;uint64_t count=UINT64_MAX;
    for(auto ri=frontier.rbegin();ri!=frontier.rend();++ri){
     if(top-(*ri)->priority>1e-12)break;
     int root=(*ri)->subtree;uint64_t used=root<0?0:subtree_expanded.at(root);
     if(used<count){count=used;it=prev(ri.base());}
    }
   }
   auto st=*it;if(fair&&st->subtree>=0)++subtree_expanded.at(st->subtree);frontier.erase(it);d=std::move(st->domains);int depth=st->depth;current_true=st->truth;
   CC_SHA256_Update(&sequence_ctx,d.data(),CC_LONG(d.size()*sizeof(Mask)));CC_SHA256_Update(&sequence_ctx,&depth,sizeof(depth));
   clearq();trail.clear();++nodes;++expanded;maxdepth=max(maxdepth,depth);bestfixed=max(bestfixed,fixed());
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
   int legalchildren=0,rowcount=tracker&&bp<a?legalcount(bp):-1;
   if(rowcomplete&&bp<a){
    auto rows=legalrows(bp);rowcount=rows.size();
    for(int j:rows){if(elapsed()>=cap)throw Stop();bool ok=setrow(bp,j);
     if(ok&&propagate()){++legalchildren;enqueue(depth+1,depth==0?int(subtree_expanded.size()):st->subtree);if(depth==0)subtree_expanded.push_back(0);}else{++fails;activity[bp]+=1.0;}undo(mark);}
   }else{
   for(int arm=0;arm<2;++arm){
    bool ok=arm==0?reduce(bv,Mask(1)<<y):reduce(bv,full&~(Mask(1)<<y));
    if(ok&&propagate()){++legalchildren;enqueue(depth+1,depth==0?int(subtree_expanded.size()):st->subtree);if(depth==0)subtree_expanded.push_back(0);}else{++fails;if(bp<a)activity[bp]+=1.0;}
    undo(mark);
   }
   }
   ++branch_nodes;propagated_children+=legalchildren;
   expansions.precision(17);expansions<<"{\"node\":"<<expanded<<",\"depth\":"<<depth<<",\"letter\":"<<bp<<",\"cell\":"<<br<<",\"inverse\":"<<inverse<<",\"children\":"<<legalchildren<<",\"legal_rows\":"<<rowcount<<",\"frontier\":"<<frontier.size()<<",\"truth\":"<<st->truth<<",\"truth_rank\":"<<truthrank<<",\"truth_depth\":"<<truthdepth<<",\"truth_decided\":"<<truthdecided<<",\"truth_priority\":"<<truthpriority<<",\"priority\":"<<st->priority<<",\"decided\":"<<st->decided<<",\"subtree\":"<<st->subtree<<"}\n";
  }
  exhaustive=beam_pruned==0;status=exhaustive?(survivors?"ALL":"UNSAT"):"BEAM_EXHAUSTED";
 }

 void run(){
  try{
   rootok=propagate();rootdone=true;rootseconds=elapsed();rootfixed=fixed();bestfixed=rootfixed;
   for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)rootdomains.push_back(d[ix(p,r)]);
   output();if(!rootok){status="UNSAT";exhaustive=true;output();return;}
   if(tracker||rowcomplete){ofstream f(out+".letters.json");f<<'[';for(int x=0;x<a;++x){if(x)f<<',';f<<"{\"letter\":"<<x<<",\"known_count\":"<<knownfreq[x]<<",\"prefix_transitions\":"<<freq[x]<<",\"catalogue_rows\":"<<catalogue[x].size()<<",\"root_legal_rows\":"<<legalcount(x)<<'}';}f<<"]\n";}
   trail.clear();if(use_dfs){complete_dfs(0);exhaustive=true;status=survivors?"ALL":"UNSAT";}else best_first();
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
  for(int i=0;i<obs;++i){int g,p,y;in>>g>>p>>y;ok=assign(a+g,p,y)&&ok;}
  int blocksize=0;in>>blocksize;blocked.resize(blocksize);for(auto&v:blocked)in>>v;
  int msg;in>>msg;knowntext.resize(msg);fullcipher.resize(msg);
  for(int b=0;b<msg;++b){int z;in>>z;fullcipher[b].resize(z);knowntext[b].resize(z);for(int&y:fullcipher[b])in>>y;for(int&x:knowntext[b])in>>x;}
  string lmpath;in>>lmpath>>keepall;
  ::n=n;::a=a;::m=msg;::rs=readers;::ct=fullcipher;::crib=knowntext;::lookup.assign(n,-1);for(int x=0;x<a;++x)::lookup[readers[x]]=x;
  ::lp.resize(27+27*27+27*27*27+27*27*27*27);ifstream lm(lmpath,ios::binary);lm.read((char*)::lp.data(),::lp.size()*sizeof(double));if(!lm)throw runtime_error("bad LM");
  if(!in)throw runtime_error("bad input");string bankpath;if(in>>bankpath)allowlist(bankpath);
  string spath;in>>spath>>beam_width;if(!in)throw runtime_error("missing S/beam");
  size_t sz=0,power=1;for(int k=1;k<=5;++k){power*=27;sz+=power;}slp.resize(sz);
  ifstream sf(spath,ios::binary);sf.read((char*)slp.data(),slp.size()*sizeof(double));if(!sf)throw runtime_error("bad S model");
  string trackpath;in>>trackpath>>expansion_limit>>experiment;if(!in)throw runtime_error("missing1378 options");loadtracker(trackpath);
  if(!ok){status="UNSAT";rootdone=true;rootok=false;rootfixed=fixed();rootseconds=elapsed();output();exit(0);}
 }
};
int main(int argc,char**argv){if(argc<3)return 2;
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 struct rlimit memlimit{3ull*1024*1024*1024,3ull*1024*1024*1024};setrlimit(RLIMIT_DATA,&memlimit);
 Solver s;s.start=chrono::steady_clock::now();s.out=argv[2];
 for(int j=3;j<argc;++j){string arg=argv[j];if(arg=="--rowbranch"&&j+1<argc){s.rowcomplete=string(argv[++j])=="complete";}else if(arg=="--fair")s.fair=true;else if(arg=="--dfs")s.use_dfs=true;else if(arg=="--retain-all")s.retainall=true;else return 2;}
 try{s.read(argv[1]);s.run();}catch(exception&e){cerr<<e.what()<<'\n';return 3;}return 0;}
