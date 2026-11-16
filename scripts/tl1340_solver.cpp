// TRAJLAZY1340: trajectory-pruned lazy prefix search for synthetic card puzzles.
// Inherits1335 composition/matching domains and1333 chronological entry decisions.
#include <algorithm>
#include <array>
#include <cassert>
#include <set>
#ifdef __APPLE__
#include <pthread.h>
#endif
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
#include <sys/resource.h>
#include <unistd.h>
using namespace std;
using Mask=uint64_t;
static int pc(Mask m){return __builtin_popcountll(m);}
static int bit(Mask m){return __builtin_ctzll(m);}
struct Link{int b,f,c;};
struct Change{int v;Mask old;};
struct Stop{};
struct Solver{
 int n,a,support,states,enumlim; vector<int> readers;
 struct Event{int b,t,x,y;}; vector<Event> events; vector<vector<int>> cr;
 uint64_t solution_count=0,shape_candidates=0; double first_seconds=-1;
 bool root_only=false,factor_unused=false; double cap; unsigned seed; bool restarts; bool branch_all=true;
 vector<pair<int,uint64_t>> independent_rows;
 Mask full; vector<Mask>d; vector<Link> links;vector<vector<int>> adj;
 vector<int> queue; size_t head=0; vector<char> dirty; vector<Change> trail;
 vector<int> freq; vector<double> activity; vector<vector<int>> solutions;
 vector<int> blocked; vector<int> nodepath;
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
  // Singleton and inverse-singleton filtering before exact matching/SCC pruning.
  for(int inv=0;inv<2;++inv)for(int r=0;r<n;++r){Mask m=d[ix(p,r,inv)];if(!m)return false;
   if(pc(m)==1){int c=bit(m);for(int s=0;s<n;++s)if(s!=r&&!reduce(ix(p,s,inv),full&~(Mask(1)<<c)))return false;}}
  if(p<a&&p>0&&!shape(p,true))return false;
  bool allfixed=true,allfull=true;for(int r=0;r<n;++r){allfixed&=pc(d[ix(p,r)])==1;allfull&=d[ix(p,r)]==full;}
  if(allfixed||allfull)return true;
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
 // Sound L1249 shape filtering. Every supported row is identity, one 3-cycle,
 // or two disjoint swaps. With two required vertices, union every compatible
 // shape; with fewer, exact existence suffices. All singleton leaves are legal.
 bool shape(int p,bool filtering){
  Mask required=0;int forced=0;
  for(int r=0;r<n;++r){Mask z=d[ix(p,r)],id=Mask(1)<<((r+1)%n);
   if(!(z&id)){required|=Mask(1)<<r;++forced;}
   if(pc(z)==1&&z!=id)required|=Mask(1)<<((bit(z)+n-1)%n);
  }
  if(pc(required)>4||forced>4)return false;
  if(forced==4)for(int r=0;r<n;++r){Mask id=Mask(1)<<((r+1)%n);if(d[ix(p,r)]&id)if(!reduce(ix(p,r),id))return false;}
  bool gac=filtering&&pc(required)>=2,found=false;vector<Mask> keep(n,0);Mask intersection=full;
  auto candidate=[&](const vector<int>&v,const int*order){
   ++shape_candidates;Mask moved=0;
   for(int z:v)moved|=Mask(1)<<z;
   for(int r=0;r<n;++r)if(!(moved&(Mask(1)<<r))&&!(d[ix(p,r)]&(Mask(1)<<((r+1)%n))))return false;
   for(int i=0;i<int(v.size());++i)if(!(d[ix(p,v[i])]&(Mask(1)<<((v[order[i]]+1)%n))))return false;
   found=true;intersection&=moved;
   for(int i=0;i<int(v.size());++i)keep[v[i]]|=Mask(1)<<((v[order[i]]+1)%n);
   return !gac;
  };
  vector<int> base,extra;for(int r=0;r<n;++r){if(required&(Mask(1)<<r))base.push_back(r);else if(d[ix(p,r)]!=(Mask(1)<<((r+1)%n)))extra.push_back(r);}
  if(required==0){vector<int> v;if(candidate(v,nullptr))return true;}
  static const int p3[2][4]={{1,2,0,0},{2,0,1,0}};
  static const int p4[3][4]={{1,0,3,2},{2,3,0,1},{3,2,1,0}};
  for(int size:{3,4}){int need=size-int(base.size());if(need<0||need>int(extra.size()))continue;
   auto go=[&](auto&&self,int start,int left)->bool{
    if(!left){auto v=base;sort(v.begin(),v.end());for(int z=0;z<(size==3?2:3);++z)if(candidate(v,size==3?p3[z]:p4[z]))return true;return false;}
    for(int i=start;i<=int(extra.size())-left;++i){base.push_back(extra[i]);bool stop=self(self,i+1,left-1);base.pop_back();if(stop)return true;}return false;
   };if(go(go,0,need))return true;
  }
  if(!found)return false;
  if(gac)for(int r=0;r<n;++r){if(!(intersection&(Mask(1)<<r)))keep[r]|=Mask(1)<<((r+1)%n);if(!reduce(ix(p,r),keep[r]))return false;}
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
  string temp=out+".tmp";ofstream o(temp);struct rusage ru{};getrusage(RUSAGE_SELF,&ru);
  o<<"{\"status\":\""<<status<<"\",\"elapsed_seconds\":"<<elapsed()<<",\"root_seconds\":"<<rootseconds<<",\"root_complete\":"<<(rootdone?"true":"false")<<",\"root_consistent\":"<<(rootok?"true":"false")<<",\"root_fixed\":"<<rootfixed<<",\"best_search_fixed\":"<<bestfixed<<",\"nodes\":"<<nodes<<",\"failures\":"<<fails<<",\"propagator_operations\":"<<propops<<",\"solution_count\":"<<solution_count<<",\"first_seconds\":"<<first_seconds<<",\"shape_candidates\":"<<shape_candidates<<",\"exhaustive\":"<<(exhaustive?"true":"false")<<",\"restarts\":"<<restart_count<<",\"maximum_depth\":"<<maxdepth<<",\"peak_trail_entries\":"<<peaktrail<<",\"peak_rss_bytes\":"<<ru.ru_maxrss<<",\"solutions\":[";
  for(size_t k=0;k<solutions.size();++k){if(k)o<<',';o<<'[';for(size_t i=0;i<solutions[k].size();++i){if(i)o<<',';o<<solutions[k][i];}o<<']';}o<<"],\"independent_rows\":[";
  for(size_t i=0;i<independent_rows.size();++i){if(i)o<<',';o<<'['<<independent_rows[i].first<<','<<independent_rows[i].second<<']';}o<<"],\"stored_solution_limit\":256,\"root_domains\":[";
  // Captured separately at the root; search guesses are never called permanent fixes.
  for(size_t i=0;i<rootdomains.size();++i){if(i)o<<',';o<<rootdomains[i];}o<<"]}\n";o.close();rename(temp.c_str(),out.c_str());lastwrite=elapsed();
 }
 vector<Mask>rootdomains;
 void factor(){
  // A row absent from every prefix transition has no links or observations.
  // Its legal completions are independent of all remaining key/name choices.
  // Count them exactly and retain one representative in this ladder-only mode.
  for(int p=1;p<a;++p)if(freq[p]==0){
   bool unresolved=false;for(int r=0;r<n;++r)unresolved|=pc(d[ix(p,r)])>1;
   if(!unresolved)continue;
   vector<int>row(n),first;iota(row.begin(),row.end(),0);uint64_t count=0,tried=0;
   auto add=[&](){if((++tried&1023)==0&&elapsed()>=cap)throw Stop();
    for(int r=0;r<n;++r)if(!(d[ix(p,r)]&(Mask(1)<<((row[r]+1)%n))))return;
    if(!count)first=row;++count;
   };
   add();
   for(int x=0;x<n;++x)for(int y=x+1;y<n;++y)for(int z=y+1;z<n;++z){
    row[x]=y;row[y]=z;row[z]=x;add();row[x]=z;row[y]=x;row[z]=y;add();row[x]=x;row[y]=y;row[z]=z;
    for(int w=z+1;w<n;++w){
     row[x]=y;row[y]=x;row[z]=w;row[w]=z;add();
     row[x]=z;row[z]=x;row[y]=w;row[w]=y;add();
     row[x]=w;row[w]=x;row[y]=z;row[z]=y;add();
     row[x]=x;row[y]=y;row[z]=z;row[w]=w;
    }
   }
   assert(count>0);independent_rows.push_back({p,count});
   for(int r=0;r<n;++r)assert(assign(p,r,(first[r]+1)%n));
  }
  assert(propagate());
 }
 int resolved_trace(int b,int t,int pos){for(;t>=0;--t){Mask z=d[ix(cr[b][t],pos)];if(pc(z)!=1)return -1;pos=bit(z);}return pos;}
 bool stopcheck(){if(elapsed()>=cap)throw Stop();if(elapsed()-lastwrite>5)output();return false;}
 bool record(){
  ++solution_count;if(first_seconds<0)first_seconds=elapsed();if(n<=7||solutions.size()<256)solutions.push_back(key());
  return enumlim>0&&solution_count>=uint64_t(enumlim);
 }
 bool complete_key(int depth){
  stopcheck();maxdepth=max(maxdepth,depth);int bv=-1,sz=100;
  for(int p=1;p<a+1;++p)for(int r=0;r<n;++r){int v=ix(p,r),cnt=pc(d[v]);if(cnt>1&&cnt<sz){bv=v;sz=cnt;}}
  if(bv<0)return record();
  Mask opts=d[bv];int p=bv/(2*n),r=bv%n,id=(r+1)%n;
  vector<int> values;while(opts){int y=bit(opts);opts&=opts-1;values.push_back(y);}
  if(p<a)stable_sort(values.begin(),values.end(),[&](int x,int y){return (x==id)>(y==id);});
  for(int y:values){++nodes;size_t mark=trail.size();bool done=false;if(reduce(bv,Mask(1)<<y)&&propagate())done=complete_key(depth+1);else ++fails;undo(mark);if(done)return true;}return false;
 }
 bool lazy(int e,int t,int pos,int depth){
  stopcheck();maxdepth=max(maxdepth,depth);bestfixed=max(bestfixed,fixed());
  if(e==int(events.size()))return complete_key(depth);
  auto event=events[e];
  for(;t>=0;--t){int j=cr[event.b][t],v=ix(j,pos);Mask opts=d[v];
   if(pc(opts)==1){pos=bit(opts);continue;}
   struct Value{int y,rank;};vector<Value>values;
   while(opts){int y=bit(opts);opts&=opts-1;int c=resolved_trace(event.b,t-1,y),rank=y==(pos+1)%n?1:2;
    if(c>=0){Mask q=d[ix(a,c)];if(!(q&(Mask(1)<<event.y)))continue;if(q==(Mask(1)<<event.y))rank=0;}
    values.push_back({y,rank});}
   stable_sort(values.begin(),values.end(),[](Value x,Value y){return x.rank<y.rank;});
   // The old lazy solver visits T sources in increasing order (F=T+1 mod n).
   stable_sort(values.begin(),values.end(),[&](Value x,Value y){return x.rank!=y.rank?x.rank<y.rank:(x.y+n-1)%n<(y.y+n-1)%n;});
   for(auto z:values){++nodes;size_t mark=trail.size();bool done=false;
    if(reduce(v,Mask(1)<<z.y)&&propagate())done=lazy(e,t-1,z.y,depth+1);else ++fails;
    undo(mark);if(done)return true;
   }return false;
  }
  size_t mark=trail.size();bool done=false;
  if(assign(a,pos,event.y)&&propagate()){
   if(e+1==int(events.size()))done=lazy(e+1,-1,0,depth);
   else {auto next=events[e+1];done=lazy(e+1,next.t-1,readers[next.x],depth);}
  }else ++fails;
  undo(mark);return done;
 }
 void run(){
  try{
   rootok=propagate();rootdone=true;rootseconds=elapsed();rootfixed=fixed();bestfixed=rootfixed;
   for(int p=0;p<int(adj.size());++p)for(int r=0;r<n;++r)rootdomains.push_back(d[ix(p,r)]);
   output();if(!rootok){status="UNSAT";exhaustive=true;output();return;}
   if(root_only){status="ROOT";output();return;}
   if(factor_unused)factor();
   trail.clear();bool done;
   if(events.empty())done=complete_key(0);else {auto z=events[0];done=lazy(0,z.t-1,readers[z.x],0);}
   exhaustive=!done;status=done?"LIMIT":solution_count?"ALL":"UNSAT";
  }catch(Stop&){status="CAPPED";}output();
 }
 void read(string path){
  ifstream in(path);in>>n>>a>>support>>cap>>enumlim>>seed>>restarts;assert(n>=3&&n<=63);full=(Mask(1)<<n)-1;rng.seed(seed);readers.resize(a);for(int&v:readers)in>>v;
  vector<int>q(n),T(a*n);for(auto&v:q)in>>v;for(auto&v:T)in>>v;
  int edges,obs;in>>states>>edges>>obs;int np=a+states;d.assign(np*2*n,full);adj.resize(np);freq.assign(a,0);activity.assign(a,0);
  for(int i=0;i<edges;++i){int b,c,x;in>>b>>c>>x;links.push_back({a+b,x,a+c});adj[a+b].push_back(i);adj[x].push_back(i);adj[a+c].push_back(i);++freq[x];}
  dirty.assign(np+edges,0);
  for(int p=0;p<np;++p)schedule(p);for(int l=0;l<edges;++l)schedule(np+l);
  bool ok=true;for(int r=0;r<n;++r)if(q[r]>=0)ok=assign(a,r,q[r])&&ok;
  for(int x=0;x<a;++x)for(int r=0;r<n;++r){if(T[x*n+r]>=0)ok=assign(x,r,(T[x*n+r]+1)%n)&&ok;
   if(x==0)ok=assign(x,r,(r+1)%n)&&ok;
   if(r==n)abort();}
  for(int x=1;x<a;++x)for(int j=0;j<a;++j)ok=reduce(ix(x,readers[j]),full&~(Mask(1)<<readers[x]))&&ok;
  for(int i=0;i<obs;++i){int g,p,y;in>>g>>p>>y;ok=assign(a+g,p,y)&&ok;}
  int blocksize=0;in>>blocksize;blocked.resize(blocksize);for(auto&v:blocked)in>>v;
  int bodies;in>>bodies;cr.resize(bodies);vector<vector<int>> ct(bodies);
  for(int b=0;b<bodies;++b){int length;in>>length;cr[b].resize(length);ct[b].resize(length);for(int&v:cr[b])in>>v;for(int&v:ct[b])in>>v;}
  for(int t=0;;++t){bool any=false;for(int b=0;b<bodies;++b)if(t<int(cr[b].size())){events.push_back({b,t,cr[b][t],ct[b][t]});any=true;}if(!any)break;}
  if(!in)throw runtime_error("bad input");if(!ok){status="UNSAT";rootdone=true;rootok=false;rootfixed=fixed();rootseconds=elapsed();output();exit(0);}
 }
};
int main(int argc,char**argv){if(argc!=3&&argc!=4)return 2;nice(10);
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 Solver s;s.start=chrono::steady_clock::now();s.out=argv[2];if(argc==4){s.root_only=string(argv[3])=="root";s.factor_unused=string(argv[3])=="factor";}try{s.read(argv[1]);s.run();}catch(exception&e){cerr<<e.what()<<'\n';return 3;}return 0;}
