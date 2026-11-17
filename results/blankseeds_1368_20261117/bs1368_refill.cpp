// BLANKSEEDS1368: optional branch orders for synthetic practice puzzles.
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
 int n,a,support,states,enumlim; double cap; unsigned seed; bool restarts; bool branch_all=true;
 Mask full; vector<Mask>d; vector<Link> links;vector<vector<int>> adj;
 vector<int> queue; size_t head=0; vector<char> dirty; vector<Change> trail;
 vector<int> freq; vector<double> activity; vector<vector<int>> solutions;
 vector<int> blocked; vector<int> nodepath;
 vector<vector<vector<int>>> catalogue;
 uint64_t survivors=0,certificates=0; bool keepall=false,havebest=false,havecert=false;
 bool distinct=true; set<vector<vector<int>>> seen_text;
 bool seeded_order=false,lm_order=false; unsigned order_seed=0;
 string binary_path,decision_path; ofstream binary;
 vector<array<int,4>> decisions;
 // Decode only the prefix determined by current domains. No answer is read.
 pair<double,int> determined_suffix(){
  double score=0;int count=0;
  for(size_t b=0;b<fullcipher.size();++b){
   vector<int> pos(n,-1),upto(n,0),body;
   for(size_t t=0;t<fullcipher[b].size();++t){
    int g=fullcipher[b][t];bool known=true;
    if(pos[g]<0){int v=ix(a,g,true);if(pc(d[v])>1)break;pos[g]=bit(d[v]);}
    while(upto[g]<int(t)){int x=body[upto[g]],v=ix(x,pos[g],true);if(pc(d[v])>1){known=false;break;}pos[g]=bit(d[v]);++upto[g];}
    if(!known)break;int x=::lookup[pos[g]];if(x<0)break;
    if(knowntext[b][t]<0){score+=::letterlp(body,x);++count;}
    body.push_back(x);
   }
  }return {score,count};
 }
 int choose_value(int v,int baseline){
  Mask opts=d[v];vector<int> values;while(opts){values.push_back(bit(opts));opts&=opts-1;}
  if(seeded_order)shuffle(values.begin(),values.end(),rng);
  if(lm_order){
   if(!seeded_order&&find(values.begin(),values.end(),baseline)!=values.end())rotate(values.begin(),find(values.begin(),values.end(),baseline),find(values.begin(),values.end(),baseline)+1);
   vector<pair<double,int>> scores;
   auto before=determined_suffix();
   for(int y:values){size_t mark=trail.size();bool ok=reduce(v,Mask(1)<<y)&&propagate();
    auto after=ok?determined_suffix():before;
    double score=!ok?-1e300:after.second>before.second?(after.first-before.first)/(after.second-before.second):-1e200;
    undo(mark);scores.push_back({score,y});}
   stable_sort(scores.begin(),scores.end(),[](auto x,auto y){return x.first>y.first;});return scores[0].second;
  }
  return values[0];
 }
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
   if(seen_text.insert(e.text).second){
    if(!binary_path.empty()){
     double when=elapsed();binary.write((char*)&when,sizeof(when));binary.write((char*)&survivors,sizeof(survivors));
     for(int x:k.q)binary.write((char*)&x,sizeof(x));for(auto& row:k.t)for(int x:row)binary.write((char*)&x,sizeof(x));
     for(auto& row:e.text)for(int x:row)binary.write((char*)&x,sizeof(x));
    }else{ofstream log(out+".texts.jsonl",ios::app);log.precision(17);
    log<<"{\"rank\":"<<seen_text.size()<<",\"seconds\":"<<elapsed()<<",\"key_visit\":"<<survivors<<",\"witness\":";
    keyjson(log,k,e);log<<"}\n";log.flush();}
    if(seen_text.size()==1&&!decision_path.empty()){ofstream log(decision_path);for(auto row:decisions)log<<row[0]<<' '<<row[1]<<' '<<row[2]<<' '<<row[3]<<'\n';}
   }
   if(!havecert||e.lm>certeval.lm){havecert=true;certkey=k;certeval=e;}
  }
 }
 void keyjson(ostream& o,const Key& k,const Eval& e){
  o<<"{\"q\":[";for(int r=0;r<n;++r){if(r)o<<',';o<<k.q[r];}o<<"],\"T\":[";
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
 int fixed(){int z=0;for(int j=0;j<a;++j)for(int r=0;r<n;++r)z+=pc(d[ix(j,r)])==1;return z;}
 vector<int> key(){vector<int>k;for(int j=0;j<a+1;++j)for(int r=0;r<n;++r)k.push_back(bit(d[ix(j,r)]));return k;}
 void output(){
  string temp=out+".tmp";ofstream o(temp);o.precision(17);struct rusage ru{};getrusage(RUSAGE_SELF,&ru);
  o<<"{\"distinct_texts\":"<<seen_text.size()<<",\"partial_text_revisits\":"<<partial_text_revisits<<",\"invalid_suffixes\":"<<invalid_suffixes<<",\"trace_queries\":"<<trace_queries<<",\"status\":\""<<status<<"\",\"elapsed_seconds\":"<<elapsed()<<",\"root_seconds\":"<<rootseconds<<",\"root_complete\":"<<(rootdone?"true":"false")<<",\"root_consistent\":"<<(rootok?"true":"false")<<",\"root_fixed\":"<<rootfixed<<",\"best_search_fixed\":"<<bestfixed<<",\"nodes\":"<<nodes<<",\"failures\":"<<fails<<",\"propagator_operations\":"<<propops<<",\"restarts\":"<<restart_count<<",\"maximum_depth\":"<<maxdepth<<",\"peak_trail_entries\":"<<peaktrail<<",\"peak_rss_bytes\":"<<ru.ru_maxrss<<",\"solutions\":[";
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
  int bv=-1,sz=100,ties=0;double score=-1;
  // Preserve the prefix MRV, excluding rows absent from all prefix transitions.
  for(int p=1;p<a+1;++p){if(p<a&&!freq[p])continue;
   for(int r=0;r<n;++r){int v=ix(p,r),cnt=pc(d[v]);if(cnt<2)continue;
    double weight=(p<a?freq[p]+activity[p]:1.0);
    if(cnt<sz||(cnt==sz&&weight>score)){sz=cnt;score=weight;bv=v;ties=1;}
    else if(seeded_order&&cnt==sz&&weight==score){++ties;if(rng()%ties==0)bv=v;}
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
  if(seeded_order||lm_order)y=choose_value(bv,baseline);
  size_t mark=trail.size();
  for(int arm=0;arm<2;++arm){bool ok=arm==0?reduce(bv,Mask(1)<<y):reduce(bv,full&~(Mask(1)<<y));
   decisions.push_back({depth,bv,y,arm});
   int result=0;if(ok&&propagate())result=dfs(depth+1,limit);else{++fails;if(bp<a)activity[bp]+=1.0;}
   decisions.pop_back();
   undo(mark);if(result)return result;
  }return 0;
 }
 void run(){
  try{
   rootok=propagate();rootdone=true;rootseconds=elapsed();rootfixed=fixed();bestfixed=rootfixed;
   for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)rootdomains.push_back(d[ix(p,r)]);
   output();if(!rootok){status="UNSAT";exhaustive=true;output();return;}
   trail.clear();uint64_t allowance=512;
   while(true){size_t mark=trail.size();uint64_t lim=restarts?nodes+allowance:UINT64_MAX;int result=dfs(0,lim);undo(mark);
    if(result==1){status="SAT";break;}if(result==0){status=survivors==0?"UNSAT":"ALL";exhaustive=true;break;}
    ++restart_count;allowance=min<uint64_t>(allowance*2,1ull<<40);
   }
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
  if(!in)throw runtime_error("bad input");if(!ok){status="UNSAT";rootdone=true;rootok=false;rootfixed=fixed();rootseconds=elapsed();output();exit(0);}
 }
};
#ifndef BS1368_GRADE
int main(int argc,char**argv){if(argc<3)return 2;
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 Solver s;s.start=chrono::steady_clock::now();s.out=argv[2];
 for(int i=3;i<argc;++i){string arg=argv[i];
  if(arg=="--seed"&&i+1<argc){s.seeded_order=true;s.order_seed=stoul(argv[++i]);}
  else if(arg=="--order"&&i+1<argc){if(string(argv[++i])!="lm")return 2;s.lm_order=true;}
  else if(arg=="--binary-log"&&i+1<argc)s.binary_path=argv[++i];
  else if(arg=="--decision-log"&&i+1<argc)s.decision_path=argv[++i];
  else if(arg=="keys")s.branch_all=false;
  else if(arg=="legacy"){s.distinct=false;s.branch_all=false;}
  else return 2;
 }
 try{s.read(argv[1]);if(s.seeded_order)s.rng.seed(s.order_seed);if(!s.binary_path.empty())s.binary.open(s.binary_path,ios::binary);s.run();}catch(exception&e){cerr<<e.what()<<'\n';return 3;}return 0;}
#endif
