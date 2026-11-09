// Owned RELABELJOIN fork; source: pinned tp1168_native.cpp.
// Exact native TC2 puzzle card-path domains. No language objective.
#include "json.hpp"
#include <algorithm>
#include <chrono>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <set>
#include <unordered_set>
#include <vector>
#include <array>
#include <sys/resource.h>
#include <sys/time.h>
#include <signal.h>
#include <unistd.h>
using J=nlohmann::json; using B=unsigned __int128; using VI=std::vector<int>;using VV=std::vector<VI>;
static B bit(int i){return B(1)<<i;} static int pop(B b){return __builtin_popcountll((uint64_t)b)+__builtin_popcountll((uint64_t)(b>>64));}
static int first(B b){return (uint64_t)b?__builtin_ctzll((uint64_t)b):64+__builtin_ctzll((uint64_t)(b>>64));}
static int fd=-1;static void hb(int){rusage u{};getrusage(RUSAGE_SELF,&u);char s[48];int n=snprintf(s,sizeof(s),"%ld\n",u.ru_maxrss);write(fd,s,n);}
struct Cand{int p[4],v[4],m=0;};
static uint32_t pack(int u,int v,int w,int z){return u|(v<<7)|(w<<14)|(z<<21);}
static Cand unpack(uint32_t c){Cand r;if(!c)return r;int u=c&127,v=(c>>7)&127,w=(c>>14)&127,z=(c>>21)&127;int ps[]={u,v,w,z};for(int p:ps){bool found=false;for(int j=0;j<r.m;j++)found|=r.p[j]==p;if(!found){int q=p;if(q==w)q=z;else if(q==z)q=w;if(q==u)q=v;else if(q==v)q=u;r.p[r.m]=p;r.v[r.m++]=q;}}return r;}
static int value(const Cand&c,int p){for(int i=0;i<c.m;i++)if(c.p[i]==p)return c.v[i];return p;}
struct Node{int parent,y,b,t;};
struct Change{B*ptr;B old;};
struct Link{int u,v;std::array<B,83> f,r;};
struct Solver{
 int n,a;B full,letters;double cap;bool mutant,enumerate,timed=false;J req,keys=J::array();std::string output;
 VV ct,body;VI readers;std::vector<std::pair<int,int>> copies;std::vector<Link> links;std::vector<Node> nd;std::vector<B> deck,q,x;std::vector<Change> trail;
 std::vector<std::vector<uint32_t>> act;std::vector<size_t> len;std::vector<std::vector<B>> proj;std::vector<bool> dirty;
 std::chrono::steady_clock::time_point start;double last=0;uint64_t nodes=0,failures=0,filters=0,checks=0;int maxdepth=0;VI horizon,besth;std::unordered_set<std::string> nogoods;J progress;J samples=J::array();J prefixes=J::array();
 Solver(J p,std::string o):req(p),output(o){n=p.value("n",83);a=p.value("a",27);full=(bit(n)-1);letters=bit(a)-1;cap=p.at("cap");mutant=p.value("disable_no_double",false);enumerate=p.value("enumerate_all",false);ct=p.at("ciphertext").get<VV>();start=std::chrono::steady_clock::now();for(int j=0;j<a;j++)readers.push_back(n==83&&a==27?3*j:n*j/a);}
 double elapsed(){return std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();}
 void checkpoint(std::string phase){rusage u{};getrusage(RUSAGE_SELF,&u);std::vector<size_t> sz=len;progress={{"phase",phase},{"nodes",nodes},{"nodes_per_second",nodes/std::max(.001,elapsed())},{"failures",failures},{"candidate_filters",filters},{"propagation_checks",checks},{"maximum_search_depth",maxdepth},{"action_domain_sizes",sz},{"elapsed_seconds",elapsed()},{"peak_rss_bytes",u.ru_maxrss},{"instantiated_prefix_horizon_per_body",besth},{"horizon_scope","Maximum physically replayed prefix under a search branch; not a certified full-packet solution or entailed root prefix."},{"nogoods",nogoods.size()},{"Knuth_samples",samples}};std::ofstream(output+".progress.json")<<progress.dump(2)<<"\n";last=elapsed();}
 bool stop(){if(elapsed()-last>2)checkpoint("native_search");if(elapsed()>=cap){timed=true;return true;}return false;}
 bool put(B&v,B mask,bool&change){B z=v&mask;if(z==v)return z!=0;trail.push_back({&v,v});v=z;change=true;return z!=0;}
 void restore(size_t mark,const std::vector<size_t>&old){while(trail.size()>mark){auto r=trail.back();trail.pop_back();*r.ptr=r.old;}for(int j=0;j<a;j++)if(len[j]!=old[j])dirty[j]=true;len=old;}
 bool valid(const Cand&c,int letter){if(mutant)return true;int target=(readers[letter]+n-1)%n;int source=target;for(int k=0;k<c.m;k++)if(c.v[k]==target)source=c.p[k];return std::find(readers.begin(),readers.end(),source)==readers.end();}
 uint32_t encode(VI p){std::vector<VI> tape;for(int v=n-1;v>0;v--)if(p[v]!=v){int u=std::find(p.begin(),p.end(),v)-p.begin();if(u>=v)throw std::runtime_error("bad endpoint");std::swap(p[u],p[v]);tape.push_back({u,v});}std::reverse(tape.begin(),tape.end());if(tape.empty())return 0;if(tape.size()!=2)throw std::runtime_error("not radius two even endpoint");return pack(tape[0][0],tape[0][1],tape[1][0],tape[1][1]);}
 bool setup(){
  if(!mutant)for(auto&r:ct)for(size_t t=1;t<r.size();t++)if(r[t]==r[t-1])return false;
  nd.push_back({-1,-1,-1,-1});std::map<std::pair<int,int>,int> trie;J crib=req.value("crib",J::array());body.resize(ct.size());std::vector<int>known(1,-1);
  // Build in fixed interleaved body/time order. Identical reset histories share frames.
  VI prev(ct.size(),0);size_t longest=0;for(auto&r:ct)longest=std::max(longest,r.size());
  for(size_t t=0;t<longest;t++)for(size_t b=0;b<ct.size();b++)if(t<ct[b].size()){
   int y=ct[b][t];if(y<0||y>=n)throw std::runtime_error("glyph range");auto key=std::make_pair(prev[b],y);int id;
   auto it=trie.find(key);if(it==trie.end()){id=nd.size();trie[key]=id;nd.push_back({prev[b],y,(int)b,(int)t});known.push_back(-1);}else id=it->second;
   if(b<crib.size()&&t<crib[b].size()&&!crib[b][t].is_null()){int v=crib[b][t];if(v<0||v>=a)throw std::runtime_error("crib range");if(known[id]>=0&&known[id]!=v)return false;known[id]=v;}
   prev[b]=id;body[b].push_back(id);
  }
  for(auto c:req.value("copies",J::array()))for(int t=0;t<c[4].get<int>();t++)copies.push_back({body[c[0].get<int>()][c[1].get<int>()+t],body[c[2].get<int>()][c[3].get<int>()+t]});
  deck.assign(nd.size()*n,full);for(int p=0;p<n;p++)deck[p]=bit(p);x.assign(nd.size(),letters);for(size_t i=1;i<nd.size();i++)if(known[i]>=0)x[i]=bit(known[i]);q.assign(n,full);
  J fk=req.value("fixed_key",J::object()),fq=fk.contains("q")?fk["q"]:req.value("fixed_q",J()),ft=fk.contains("T")?fk["T"]:req.value("fixed_T",J());
  if(!fq.is_null()){VI v=fq.get<VI>();for(int j=0;j<n;j++)q[j]=bit(v.at(j));}
  act.resize(a);len.resize(a);proj.assign(a,std::vector<B>(n));dirty.assign(a,true);
  for(int letter=0;letter<a;letter++){
   auto&v=act[letter];if(!ft.is_null()){uint32_t c=encode(ft[letter].get<VI>());if(letter==0&&c)return false;if(!valid(unpack(c),letter))return false;v.push_back(c);}
   else if(letter==0){if(!valid(Cand{},0))return false;v.push_back(0);}
   else{
    if(valid(Cand{},letter))v.push_back(0);
    for(int z=2;z<n;z++)for(int v1=1;v1<z;v1++)for(int u=0;u<v1;u++)for(int w=0;w<z;w++){uint32_t code=pack(u,v1,w,z);if(valid(unpack(code),letter))v.push_back(code);}
   }
   len[letter]=v.size();if(!len[letter])return false;if(stop())return true;
  }
  besth.assign(ct.size(),0);return true;
 }
 void project(int letter){auto&r=proj[letter];std::fill(r.begin(),r.end(),0);VI moved(n);for(size_t j=0;j<len[letter];j++){Cand c=unpack(act[letter][j]);for(int k=0;k<c.m;k++){r[c.p[k]]|=bit(c.v[k]);moved[c.p[k]]++;}}for(int p=0;p<n;p++)if((size_t)moved[p]<len[letter])r[p]|=bit(p);dirty[letter]=false;}
 bool alldiff(B*d,bool&change,bool matching){B single=0,uni=0;for(int p=0;p<n;p++){if(!d[p])return false;uni|=d[p];if(pop(d[p])==1){if(single&d[p])return false;single|=d[p];}}if(pop(uni)<n)return false;
  std::map<B,int> same;for(int p=0;p<n;p++){if(pop(d[p])>1){if(!put(d[p],full^single,change))return false;same[d[p]]++;}}
  for(auto&kv:same)if(pop(kv.first)<kv.second)return false;
  if(matching){VI owner(n,-1);std::function<bool(int,B&)>augment=[&](int p,B&seen){B z=d[p]&~seen;while(z){int v=first(z);z&=z-1;seen|=bit(v);if(owner[v]<0||augment(owner[v],seen)){owner[v]=p;return true;}}return false;};for(int p=0;p<n;p++){B seen=0;if(!augment(p,seen))return false;}}
  return true;
 }
 bool propagate(){bool change=true;int round=0;
  while(change){if(stop())return false;change=false;round++;checks++;
   for(int j=0;j<a;j++)if(dirty[j])project(j);
   for(auto [u,v]:copies){B z=x[u]&x[v];if(!put(x[u],z,change)||!put(x[v],z,change))return false;}
   if(!alldiff(q.data(),change,true))return false;
   for(size_t id=0;id<nd.size();id++)if(!alldiff(deck.data()+id*n,change,false))return false;
   // Every output ties its glyph origin to one reader card and prunes the cell letter.
   for(size_t id=1;id<nd.size();id++){
    B*before=deck.data()+nd[id].parent*n;B possible=0,newx=0;B xs=x[id];while(xs){int j=first(xs);xs&=xs-1;B d=before[readers[j]]&q[nd[id].y];if(d){newx|=bit(j);possible|=d;}}
    if(!put(x[id],newx,change)||!put(q[nd[id].y],possible,change))return false;
    if(pop(x[id])==1)if(!put(before[readers[first(x[id])]],q[nd[id].y],change))return false;
   }
   // A candidate endpoint must support every reused known-letter transition.
   auto allow=proj;
   for(size_t id=1;id<nd.size();id++)if(pop(x[id])==1){int j=first(x[id]);B*before=deck.data()+nd[id].parent*n,*after=deck.data()+id*n;
    for(int p=0;p<n;p++)if(after[p]!=full){B options=allow[j][p];while(options){int v=first(options);options&=options-1;if(!(after[p]&before[(v+1)%n]))allow[j][p]&=~bit(v);}if(!allow[j][p])return false;}
   }
   for(int j=0;j<a;j++)if(allow[j]!=proj[j]){
    VI required;for(int p=0;p<n;p++)if(!(allow[j][p]&bit(p)))required.push_back(p);if(required.size()>4)return false;
    size_t k=0,end=len[j];while(k<end){Cand c=unpack(act[j][k]);bool good=true;for(int p:required)if(!(allow[j][p]&bit(value(c,p)))){good=false;break;}if(good)for(int h=0;h<c.m;h++)if(!(allow[j][c.p[h]]&bit(c.v[h]))){good=false;break;}
     if(good)k++;else{std::swap(act[j][k],act[j][--end]);filters++;}}
    if(!end)return false;if(end!=len[j]){len[j]=end;dirty[j]=true;change=true;project(j);}if(stop())return false;
   }
   // Bidirectional card paths through union action relations; unknown letters stay disjunctive.
   for(size_t id=1;id<nd.size();id++){
    B*before=deck.data()+nd[id].parent*n,*after=deck.data()+id*n;std::array<B,83> relation{},back{};bool broad=true;
    B xs=x[id];while(xs){int j=first(xs);xs&=xs-1;for(int p=0;p<n;p++)relation[p]|=proj[j][p];}
    for(int p=0;p<n;p++)broad&=relation[p]==full;if(broad)continue;
    for(int p=0;p<n;p++){
     B uni=0,opts=relation[p];while(opts){int v=first(opts);opts&=opts-1;uni|=before[(v+1)%n];if(uni==full)break;}
     if(!put(after[p],uni,change))return false;
     opts=relation[p];while(opts){int v=first(opts);opts&=opts-1;back[(v+1)%n]|=after[p];}
    }
    for(int p=0;p<n;p++)if(!put(before[p],back[p],change))return false;
   }
  }
  return true;
 }
 void horizons(){VI h(ct.size());for(size_t b=0;b<body.size();b++){VI d(n);std::iota(d.begin(),d.end(),0);for(int id:body[b]){if(pop(x[id])!=1||pop(q[nd[id].y])!=1)break;int j=first(x[id]);if(d[readers[j]]!=first(q[nd[id].y]))break;h[b]++;if(len[j]!=1)break;Cand c=unpack(act[j][0]);VI v(n);for(int p=0;p<n;p++)v[p]=d[(value(c,p)+1)%n];d=v;}}
  bool improved=false;for(size_t b=0;b<h.size();b++)improved|=h[b]>besth[b];
  if(improved){
   VI owner(n,-1);std::function<bool(int,B&)> augment=[&](int y,B&seen){B opts=q[y]&~seen;while(opts){int v=first(opts);opts&=opts-1;seen|=bit(v);if(owner[v]<0||augment(owner[v],seen)){owner[v]=y;return true;}}return false;};for(int y=0;y<n;y++){B seen=0;if(!augment(y,seen))throw std::runtime_error("prefix naming matching");}
   VI naming(n);for(int v=0;v<n;v++)naming[owner[v]]=v;VV T(a,VI(n));for(int j=0;j<a;j++){Cand c=unpack(act[j][0]);for(int p=0;p<n;p++)T[j][p]=value(c,p);}
   if(prefixes.empty())for(size_t b=0;b<h.size();b++)prefixes.push_back(nullptr);
   for(size_t b=0;b<h.size();b++)if(h[b]>besth[b]){VI pt;for(int t=0;t<h[b];t++)pt.push_back(first(x[body[b][t]]));VI target(ct[b].begin(),ct[b].begin()+h[b]);prefixes[b]=J{{"body",b},{"horizon",h[b]},{"T",T},{"q",naming},{"plaintext",VV{pt}},{"ciphertext",VV{target}},{"scope","One physically replayable legal-key prefix, separately selected for this body; not a full packet witness."}};besth[b]=h[b];}
   std::ofstream(output+".prefixes.json")<<prefixes.dump(2)<<"\n";
  }
 }
 bool emit(){VV T(a,VI(n));for(int j=0;j<a;j++){Cand c=unpack(act[j][0]);for(int p=0;p<n;p++)T[j][p]=value(c,p);}VI naming(n);for(int y=0;y<n;y++)naming[y]=first(q[y]);VV pt;
  for(size_t b=0;b<ct.size();b++){VI d(n);std::iota(d.begin(),d.end(),0);VI row;for(size_t t=0;t<ct[b].size();t++){int card=naming[ct[b][t]],pos=std::find(d.begin(),d.end(),card)-d.begin();auto it=std::find(readers.begin(),readers.end(),pos);if(it==readers.end())return false;int j=it-readers.begin();int id=body[b][t];if(!(x[id]&bit(j)))return false;row.push_back(j);VI next(n);for(int p=0;p<n;p++)next[p]=d[(T[j][p]+1)%n];d=next;}pt.push_back(row);}
  keys.push_back(J{{"T",T},{"q",naming},{"plaintext",pt}});return true;
 }
 bool dfs(int depth,std::string path){nodes++;maxdepth=std::max(maxdepth,depth);if(stop())return false;if(nogoods.count(path))return false;
  if(!propagate()){if(!timed){failures++;if(nogoods.size()<100000)nogoods.insert(path);}return false;}horizons();
  // MRV over nontrivial action domains, cell letters and glyph names.
  int kind=-1,index=-1;size_t best=SIZE_MAX;
  auto consider=[&](size_t count,int k,int i){if(count>1&&count<best){best=count;kind=k;index=i;}};
  for(int j=0;j<a;j++)consider(len[j],0,j);
  // Chronological tie-breaking preserves the interleaved cell order.
  for(size_t id=1;id<nd.size();id++)consider(pop(x[id]),1,id);
  for(int y=0;y<n;y++)consider(pop(q[y]),2,y);
  if(kind<0){bool ok=emit();if(!ok)failures++;return ok&&!enumerate;}
  size_t mark=trail.size();auto old=len;bool found=false;
  if(kind==0&&len[index]>32){
    // Large complete-action guesses caused sparse-information branching walls.
    // Two disjoint endpoint subsets cover the parent exactly, and card paths
    // propagate after each split. Exact endpoint enumeration resumes at <=32.
    size_t count=len[index],middle=count/2;std::vector<uint32_t> parent(act[index].begin(),act[index].begin()+count);
    for(int half=0;half<2;half++){
      std::copy(parent.begin(),parent.end(),act[index].begin());size_t lo=half?middle:0,hi=half?count:middle;
      if(lo)std::rotate(act[index].begin(),act[index].begin()+lo,act[index].begin()+hi);
      len[index]=hi-lo;dirty[index]=true;
      bool done=dfs(depth+1,path+"s"+std::to_string(index)+"="+std::to_string(half)+";");restore(mark,old);if(done)return true;if(timed)return false;
    }
  }else if(kind==0){size_t count=len[index];std::vector<uint32_t> choices(act[index].begin(),act[index].begin()+count);for(uint32_t chosen:choices){auto selected=std::find(act[index].begin(),act[index].begin()+count,chosen);std::iter_swap(act[index].begin(),selected);len[index]=1;dirty[index]=true;
    bool done=dfs(depth+1,path+"a"+std::to_string(index)+"="+std::to_string(chosen)+";");restore(mark,old);if(done)return true;if(timed)return false;}
  }else{B&var=kind==1?x[index]:q[index];B opts=var;while(opts){int v=first(opts);opts&=opts-1;bool ch=false;put(var,bit(v),ch);bool done=dfs(depth+1,path+char(kind==1?'x':'q')+std::to_string(index)+"="+std::to_string(v)+";");restore(mark,old);if(done)return true;if(timed)return false;}}
  if(nogoods.size()<100000)nogoods.insert(path);return found;
 }

 void sample_tree(){
  std::mt19937_64 rng(req.value("sampling_seed",1168));int wanted=req.value("knuth_samples",16);
  if(!propagate())return;size_t rootmark=trail.size();auto rootlen=len;
  for(int draw=0;draw<wanted&&!timed;draw++){
   long double weight=1,estimate=1;int depth=0;bool complete=false;std::vector<size_t> arities;
   while(!stop()){
    nodes++;if(!propagate()){complete=!timed;break;}horizons();int kind=-1,index=-1;size_t best=SIZE_MAX;
    auto consider=[&](size_t count,int k,int i){if(count>1&&count<best){best=count;kind=k;index=i;}};
    for(int j=0;j<a;j++)consider(len[j],0,j);for(size_t id=1;id<nd.size();id++)consider(pop(x[id]),1,id);for(int y=0;y<n;y++)consider(pop(q[y]),2,y);
    if(kind<0){complete=true;break;}
    size_t arity=kind==0&&len[index]>32?2:best;arities.push_back(arity);weight*=arity;estimate+=weight;depth++;
    if(kind==0){size_t count=len[index];std::sort(act[index].begin(),act[index].begin()+count);if(count>32){size_t mid=count/2;if(rng()%2){std::rotate(act[index].begin(),act[index].begin()+mid,act[index].begin()+count);len[index]=count-mid;}else len[index]=mid;}else{size_t pick=rng()%count;std::swap(act[index][0],act[index][pick]);len[index]=1;}dirty[index]=true;
    }else{B&var=kind==1?x[index]:q[index];B opts=var;size_t pick=rng()%arity;while(pick--)opts&=opts-1;bool changed=false;put(var,bit(first(opts)),changed);}
   }
   samples.push_back(J{{"draw",draw},{"complete_root_to_leaf",complete},{"depth",depth},{"arities",arities},{"log10_node_estimate_or_truncated_partial",double(log10l(estimate))},{"tree","Canonical sorted endpoint subsets, MRV over action/cell/name; exact binary action split above32; uniform chosen child. This diagnostic tree is fixed by the root packet and ordered sets; not an unbiased completion-time estimate for differently ordered production traversal."}});
   restore(rootmark,rootlen);checkpoint("synthetic_Knuth_sampling");if(timed)break;
  }
 }

 void run(){std::string status,reason;bool complete=false;try{bool ok=setup();checkpoint("setup");if(timed){status="CAPPED";reason="ACTION_DOMAIN_CONSTRUCTION_CAP";}else if(!ok){status="UNSAT";reason="PROVED_MODEL_PRECHECK";complete=true;}else if(req.value("knuth_samples",0)>0){sample_tree();status=timed?"CAPPED":"SAMPLED";reason="SYNTHETIC_KNUTH_DIAGNOSTIC_ONLY";}else{dfs(0,"");if(timed){status="CAPPED";reason="NATIVE_SEARCH_CAP";}else{status=keys.empty()?"UNSAT":"SAT";reason=keys.empty()?"EXHAUSTED_NATIVE_CARD_PATH_TREE":"COMPLETE_PHYSICAL_REPLAY";complete=enumerate||keys.empty();}}}catch(const std::bad_alloc&){status="CAPPED";reason="MEMORY";}catch(const std::exception&e){status="ERROR";reason=e.what();}checkpoint("finished");J out={{"status",status},{"reason",reason},{"keys",keys},{"complete",complete},{"seconds",elapsed()},{"progress",progress}};std::ofstream(output)<<out.dump(2)<<"\n";std::cout<<status<<" "<<elapsed()<<" nodes="<<nodes<<" keys="<<keys.size()<<std::endl;}
};
int main(int argc,char**argv){if(argc!=3)return 2;if(const char*e=getenv("TC2_1165_CHILD_SELF_REPORT");e&&std::string(e)=="1"){fd=atoi(getenv("TC2_1165_REPORT_FD"));signal(SIGALRM,hb);itimerval t{};t.it_value.tv_usec=50000;t.it_interval.tv_sec=2;setitimer(ITIMER_REAL,&t,nullptr);}J p;std::ifstream(argv[1])>>p;Solver s(p,argv[2]);s.run();}
