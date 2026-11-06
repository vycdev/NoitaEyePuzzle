// Exact incremental shared-map search for the public Noita deck puzzle.
// Circuit topology is immutable. Only contracted cells enter the undo trail.
#define main inherited_kt1110_main
#include "kt1110_native.cpp"
#undef main
#include <cmath>
#include <iomanip>
#include <random>
#include <stdexcept>
#include <functional>
struct Concrete {array<array<int,83>,9>deck{};array<int,9>pos{};array<int,83>name{};Bits used=0;Concrete(int n,int B){name.fill(-1);for(int b=0;b<B;b++)iota(deck[b].begin(),deck[b].begin()+n,0);}};
struct Choice{int kind,g,a,value;};
struct Prep{bool legal=false,leaf=false;vector<Choice>children;int consumed=0,known_names=0,known_h=0;};
struct Leaf{array<int,83>name;array<int,27>h;long double multiplicity;};
#include <deque>
#include <unordered_set>
struct Cell { Bits value,why; };
struct Incremental {
 Domain d; vector<Cell> cells; vector<vector<int>> depend; vector<pair<int,Cell>> trail;
 vector<int> vi,ni,hi,li,ai; deque<int> queue; vector<bool> queued; Bits conflict=0,active=0;
 uint64_t executions=0,changes=0,undos=0; int C;
 Incremental(const Model&m,const Packet&p):d(m,p){
  auto add=[&](Bits x){int i=cells.size();cells.push_back({x,0});return i;};
  for(auto x:d.v)vi.push_back(add(x));
  array<Bits,83>nm;auto c=tierA(m,p,&nm);if(c.tier){nm.fill((Bits(1)<<m.n)-1);nm[0]=0;}
  for(int g=0;g<m.n;g++)ni.push_back(add(nm[g]));
  for(int a=0;a<m.A;a++)hi.push_back(add((1<<m.K)-1));
  for(auto&o:d.obs){li.push_back(add(o.letters));ai.push_back(add(o.acts));}
  C=3*d.obs.size()+1;queued.resize(C);depend.resize(cells.size());
  auto watch=[&](int v,int c){depend[v].push_back(c);};
  for(int i=0;i<(int)d.obs.size();i++){
   int mapc=3*i,gatec=mapc+1,sourcec=mapc+2;auto&o=d.obs[i];auto&g=d.gates[i];
   watch(li[i],mapc);watch(ai[i],mapc);for(int v:hi)watch(v,mapc);
   watch(ai[i],gatec);for(int j=0;j<g.r;j++){watch(vi[g.src[j]],gatec);watch(vi[g.dst[j]],gatec);}
   watch(li[i],sourcec);watch(ni[o.g],sourcec);for(int a=0;a<m.A;a++)watch(vi[o.refs[a]],sourcec);
  }
  for(int v:ni)watch(v,C-1);
  for(auto&v:depend){sort(v.begin(),v.end());v.erase(unique(v.begin(),v.end()),v.end());}
  for(int c=0;c<C;c++)schedule(c);
 }
 Bits val(int i)const{return cells[i].value;} Bits reason(int i)const{return cells[i].why;}
 void schedule(int c){if(!queued[c]){queue.push_back(c);queued[c]=true;}}
 void clearq(){queue.clear();fill(queued.begin(),queued.end(),false);}
 size_t mark()const{return trail.size();}
 void undo(size_t m){clearq();while(trail.size()>m){auto [i,c]=trail.back();trail.pop_back();cells[i]=c;undos++;}conflict=0;}
 bool put(int i,Bits x,Bits why){x&=val(i);if(x!=val(i)){trail.push_back({i,cells[i]});cells[i]={x,reason(i)|why};changes++;for(int c:depend[i])schedule(c);}if(!x){conflict=reason(i);return false;}return true;}
 bool propagate(){
  const auto&M=d.M;
  while(!queue.empty()){
   int c=queue.front();queue.pop_front();queued[c]=false;executions++;
   if(c==C-1){array<Bits,83>nm;Bits why=0;for(int g=0;g<M.n;g++){nm[g]=val(ni[g]);why|=reason(ni[g]);}
    if(!matching(nm,M.n)){conflict=why;return false;}for(int g=0;g<M.n;g++)if(!put(ni[g],nm[g],why))return false;continue;}
   int i=c/3,kind=c%3;auto&o=d.obs[i];
   if(kind==0){uint32_t keep=0;int acts=0;Bits why=reason(li[i])|reason(ai[i]);for(int a=0;a<M.A;a++)why|=reason(hi[a]);
    for(int a=0;a<M.A;a++)if((val(li[i])&(1u<<a))&&(val(hi[a])&val(ai[i]))){keep|=1u<<a;acts|=(int)(val(hi[a])&val(ai[i]));}
    if(!put(li[i],keep,why)||!put(ai[i],acts,why))return false;
    if(!(keep&(keep-1))&&!put(hi[__builtin_ctz(keep)],acts,why))return false;
   }else if(kind==1){auto&g=d.gates[i];Bits why=reason(ai[i]);for(int j=0;j<g.r;j++)why|=reason(vi[g.src[j]])|reason(vi[g.dst[j]]);
    int al=0;for(int a=0;a<M.K;a++)if(val(ai[i])&(1<<a)){bool ok=true;for(int j=0;j<g.r;j++)if(!(val(vi[g.dst[j]])&val(vi[g.src[g.perm[a][j]]]))){ok=false;break;}if(ok)al|=1<<a;}
    if(!put(ai[i],al,why))return false;array<Bits,6>src{},dst{};
    for(int a=0;a<M.K;a++)if(al&(1<<a))for(int j=0;j<g.r;j++){int k=g.perm[a][j];Bits support=val(vi[g.dst[j]])&val(vi[g.src[k]]);dst[j]|=support;src[k]|=support;}
    for(int j=0;j<g.r;j++)if(!put(vi[g.src[j]],src[j],why)||!put(vi[g.dst[j]],dst[j],why))return false;
   }else{uint32_t keep=0,b=val(li[i]);Bits sites=0,why=reason(li[i])|reason(ni[o.g]);int only=-1;
    for(int a=0;a<M.A;a++)why|=reason(vi[o.refs[a]]);
    while(b){int a=__builtin_ctz(b);b&=b-1;int r=o.refs[a];Bits support=val(vi[r])&val(ni[o.g]);if(support){keep|=1u<<a;sites|=support;if(only==-1)only=r;else if(only!=r)only=-2;}}
    if(!put(li[i],keep,why)||!put(ni[o.g],sites,why))return false;
    if(only>=0&&!put(vi[only],sites,why))return false;
   }
  }return true;
 }
};
struct TrailSearch {
 Model M;Packet p;vector<vector<int>>oi,U,crib;uint64_t nodes=0,leaves=0,nodecap=0;double seconds=0;bool capped=false;int allflag=0,learning=1,stopfirst=0;
 vector<Leaf>found;long double keys=0;array<uint64_t,128>visits{},survived{},branch{},namebranch{},hbranch{};int maxconsumed=0;uint64_t domainfails=0,physicalfails=0;
 chrono::steady_clock::time_point start;vector<Choice>decisions;vector<int>lits;unordered_set<int>current;vector<vector<int>>nogoods;map<int,vector<int>>index;uint64_t learned=0,hits=0,total_literals=0;int max_ng=0;string last_conflict;
 TrailSearch(Model m,Packet pp):M(m),p(pp){vector<map<int,int>>trie(1);vector<int>obsindex(1,-1);oi.resize(p.rows.size());int obs=0;
  for(size_t b=0;b<p.rows.size();b++){int node=0;for(int g:p.rows[b]){auto it=trie[node].find(g);if(it==trie[node].end()){int ch=trie.size();trie[node][g]=ch;trie.emplace_back();obsindex.push_back(obs++);node=ch;}else node=it->second;oi[b].push_back(obsindex[node]);}}
  for(int c=0;c<M.K;c++){vector<int>u;for(int x=0;x<M.n;x++){int y=(x+1)%M.n;if(c){auto[a,b]=M.edges[c-1];y=y==a?b:y==b?a:y;}u.push_back(y);}U.push_back(u);}}
 int literal(const Choice&c)const{return c.kind?10000+c.a*4+c.value:c.g*83+c.value;}
 bool assign_name(Concrete&x,Incremental&r,int g,int s){if(x.name[g]>=0)return x.name[g]==s;if((x.used&(Bits(1)<<s))||!(r.val(r.ni[g])&(Bits(1)<<s)))return false;x.name[g]=s;x.used|=Bits(1)<<s;return r.put(r.ni[g],Bits(1)<<s,r.active);}
 Prep prepare(Concrete&x,Incremental&r){
  Prep out;bool change=true;while(change){change=false;if(!r.propagate()){domainfails++;last_conflict="domain";return out;}
   for(size_t b=0;b<p.rows.size();b++)while(x.pos[b]<(int)p.rows[b].size()){
    int t=x.pos[b],g=p.rows[b][t],i=oi[b][t];
    if(x.name[g]<0&&!crib.empty()&&crib[b][t]>=0){
     int a=crib[b][t];if(!assign_name(x,r,g,x.deck[b][M.bank[a]])){physicalfails++;r.conflict=r.active;last_conflict="crib_naming";return out;}change=true;
    }
    if(x.name[g]<0&&pop(r.val(r.ni[g]))==1){if(!assign_name(x,r,g,first(r.val(r.ni[g])))){physicalfails++;r.conflict=r.active;last_conflict="naming";return out;}change=true;}
    if(x.name[g]<0)break;
    int a=0;while(a<M.A&&x.deck[b][M.bank[a]]!=x.name[g])a++;
    if(a==M.A||!(r.val(r.li[i])&(1u<<a))){physicalfails++;r.conflict=r.active;last_conflict="read_bank";return out;}
    if(r.val(r.li[i])!=(1u<<a)){if(!r.put(r.li[i],1u<<a,r.active)){physicalfails++;return out;}change=true;}
    int hh=r.val(r.hi[a])&r.val(r.ai[i]);if(!hh){physicalfails++;r.conflict=r.active;last_conflict="action";return out;}
    if(hh!=r.val(r.hi[a])){r.put(r.hi[a],hh,r.active);change=true;}
    if(hh&(hh-1))break;
    if(r.val(r.ai[i])!=hh){r.put(r.ai[i],hh,r.active);change=true;}
    auto old=x.deck[b];int c=__builtin_ctz(hh);for(int s=0;s<M.n;s++)x.deck[b][s]=old[U[c][s]];x.pos[b]++;change=true;
   }
  }
  int best=100000,b=-1;for(size_t j=0;j<p.rows.size();j++){out.consumed+=x.pos[j];if(x.pos[j]<(int)p.rows[j].size()){int rank=x.pos[j]+((!crib.empty()&&crib[j][x.pos[j]]>=0)?0:(!crib.empty()?10000:0));if(rank<best){best=rank;b=j;}}}
  for(int g=0;g<M.n;g++)out.known_names+=x.name[g]>=0;for(int a=0;a<M.A;a++)out.known_h+=pop(r.val(r.hi[a]))==1;
  out.legal=true;if(b<0){out.leaf=true;return out;}int g=p.rows[b][x.pos[b]],i=oi[b][x.pos[b]];
  if(x.name[g]<0){for(int a=0;a<M.A;a++){int s=x.deck[b][M.bank[a]];if((r.val(r.li[i])&(1u<<a))&&!(x.used&(Bits(1)<<s))&&(r.val(r.ni[g])&(Bits(1)<<s)))out.children.push_back({0,g,a,s});}}
  else{int a=0;while(a<M.A&&x.deck[b][M.bank[a]]!=x.name[g])a++;if(a==M.A)throw runtime_error("prepare invariant");for(int c=0;c<M.K;c++)if(r.val(r.hi[a])&(1<<c))out.children.push_back({1,g,a,c});}
  if(out.children.empty()){out.legal=false;r.conflict=r.active;last_conflict="no_children";}return out;
 }
 void apply(Concrete&x,Incremental&r,const Choice&c){if(c.kind==0){if(!assign_name(x,r,c.g,c.value))throw runtime_error("invalid child");}else if(!r.put(r.hi[c.a],1<<c.value,r.active))throw runtime_error("invalid map");}
 void learn(Bits why){if(!learning||nogoods.size()>=50000)return;vector<int>ng;for(int j=0;j<(int)lits.size();j++)if(why&(Bits(1)<<j))ng.push_back(lits[j]);sort(ng.begin(),ng.end());ng.erase(unique(ng.begin(),ng.end()),ng.end());int id=nogoods.size();nogoods.push_back(ng);for(int x:ng)index[x].push_back(id);learned++;total_literals+=ng.size();max_ng=max(max_ng,(int)ng.size());}
 bool blocked(){if(!learning||lits.empty())return false;auto it=index.find(lits.back());if(it==index.end())return false;for(int id:it->second){bool all=true;for(int x:nogoods[id])if(!current.count(x)){all=false;break;}if(all){hits++;return true;}}return false;}
 void leaf(const Concrete&x,const Incremental&r){Leaf z;z.name=x.name;z.multiplicity=1;Bits used=x.used;int missing=0;for(int g=0;g<M.n;g++)if(z.name[g]<0){int s=first(((Bits(1)<<M.n)-1)&~used);z.name[g]=s;used|=Bits(1)<<s;missing++;}for(int k=2;k<=missing;k++)z.multiplicity*=k;for(int a=0;a<M.A;a++){z.h[a]=first(r.val(r.hi[a]));z.multiplicity*=pop(r.val(r.hi[a]));}leaves++;keys+=z.multiplicity;if(allflag||found.size()<8)found.push_back(z);}
 void dfs(Concrete x,Incremental&r,int depth){
  if(nodes>=nodecap||chrono::duration<double>(chrono::steady_clock::now()-start).count()>=seconds){capped=true;return;}if(depth>=127)throw runtime_error("depth limit");
  nodes++;visits[depth]++;if(blocked())return;Prep v=prepare(x,r);maxconsumed=max(maxconsumed,v.consumed);if(!v.legal){learn(r.conflict);return;}survived[depth]++;if(v.leaf){leaf(x,r);return;}branch[depth]+=v.children.size();if(v.children[0].kind==0)namebranch[depth]++;else hbranch[depth]++;
  for(auto c:v.children){size_t mark=r.mark();auto y=x;decisions.push_back(c);int lit=literal(c);lits.push_back(lit);current.insert(lit);r.active=(Bits(1)<<lits.size())-1;apply(y,r,c);dfs(y,r,depth+1);r.undo(mark);current.erase(lit);lits.pop_back();decisions.pop_back();r.active=(Bits(1)<<lits.size())-1;if(capped||(stopfirst&&leaves))return;}
 }
};
static void arr(ostream&o,const auto&a,int n){o<<'[';for(int i=0;i<n;i++){if(i)o<<',';o<<a[i];}o<<']';}
int main(int argc,char**argv){try{
 if(argc<3)throw runtime_error("usage input output [learning=1] [stopfirst=0]");ifstream in(argv[1]);Model m;int E,B,look,probes,allflag,supN,supH,supC;uint64_t cap,seed;double secs;in>>m.n>>m.A>>m.m>>m.s>>E>>B>>cap>>secs>>look>>probes>>seed>>allflag>>supN>>supH>>supC;for(int e=0;e<E;e++){int a,b;in>>a>>b;m.edges.push_back({a,b});}m.init();Packet p=load(in);if(m.n>83||m.A>27||B>9||m.K>4||int(p.rows.size())!=B)throw runtime_error("model bounds");TrailSearch S(m,p);S.nodecap=cap;S.seconds=secs;S.allflag=allflag;S.learning=argc>3?stoi(argv[3]):1;S.stopfirst=argc>4?stoi(argv[4]):0;Concrete root(m.n,B);Incremental rel(S.M,p);if(supN)for(int g=0;g<m.n;g++){int s;in>>s;if(s>=0&&!S.assign_name(root,rel,g,s))throw runtime_error("invalid supplied naming");}if(supH)for(int a=0;a<m.A;a++){int c;in>>c;if(c>=0)rel.put(rel.hi[a],1<<c,0);}if(supC){S.crib.resize(B);for(int b=0;b<B;b++){S.crib[b].resize(p.rows[b].size());for(int t=0;t<(int)p.rows[b].size();t++){int a;in>>a;if(a<-1||a>=m.A)throw runtime_error("invalid crib letter");S.crib[b][t]=a;if(a>=0)rel.put(rel.li[S.oi[b][t]],1u<<a,0);}}}if(!in)throw runtime_error("bad input");
 if(probes)throw runtime_error("CRIBSHARE probes must be zero");S.start=chrono::steady_clock::now();S.dfs(root,rel,0);auto end=chrono::steady_clock::now();double elapsed=chrono::duration<double>(end-S.start).count();auto df=S.domainfails,pf=S.physicalfails;mt19937_64 rng(seed);long double sum=0,ss=0;int hits=0,truncated=0;vector<long double>ests;vector<int>depths;
 // Probes use a fresh trail and no learned clauses: estimates concern the static tree.
 Incremental probe(S.M,p);Concrete proot(m.n,B); // supplied roots copied via input re-read below
 if(supN||supH){ifstream again(argv[1]);string line;getline(again,line);for(int e=0;e<E;e++)getline(again,line);auto ignored=load(again);if(supN)for(int g=0;g<m.n;g++){int s;again>>s;if(s>=0)S.assign_name(proot,probe,g,s);}if(supH)for(int a=0;a<m.A;a++){int c;again>>c;if(c>=0)probe.put(probe.hi[a],1<<c,0);}}
 for(int k=0;k<probes;k++){size_t mark=probe.mark();auto x=proot;long double weight=1,estimate=0;int depth=0;auto ps=chrono::steady_clock::now();bool trunc=false;for(;depth<127;depth++){estimate+=weight;auto q=S.prepare(x,probe);if(!q.legal)break;if(q.leaf){hits++;break;}weight*=q.children.size();auto c=q.children[uniform_int_distribution<size_t>(0,q.children.size()-1)(rng)];S.apply(x,probe,c);if(chrono::duration<double>(chrono::steady_clock::now()-ps).count()>2){trunc=true;break;}}probe.undo(mark);for(int c=0;c<probe.C;c++)probe.schedule(c);truncated+=trunc;sum+=estimate;ss+=estimate*estimate;ests.push_back(estimate);depths.push_back(depth);}
 ofstream out(argv[2]);out<<setprecision(17);string status=S.capped?"CAPPED":S.stopfirst&&S.leaves?"SAT":S.leaves?"COMPLETE":"EMPTY";
 out<<"{\"status\":\""<<status<<"\",\"nodes\":"<<S.nodes<<",\"complete_key_count\":"<<S.keys<<",\"canonical_leaves\":"<<S.leaves<<",\"seconds\":"<<elapsed<<",\"probe_seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-end).count()<<",\"max_consumed_cells\":"<<S.maxconsumed<<",\"domain_failures\":"<<df<<",\"physical_failures\":"<<pf<<",\"constraint_executions\":"<<rel.executions<<",\"domain_changes\":"<<rel.changes<<",\"trail_undos\":"<<rel.undos<<",\"learned_nogoods\":"<<S.learned<<",\"nogood_hits\":"<<S.hits<<",\"nogood_literals\":"<<S.total_literals<<",\"max_nogood_length\":"<<S.max_ng<<",\"learning\":"<<S.learning<<",\"circuit_copies_per_child\":0,\"knuth_probes\":"<<probes<<",\"knuth_leaf_hits\":"<<hits<<",\"knuth_truncated_paths\":"<<truncated<<",\"knuth_estimated_nodes\":"<<(probes?sum/probes:0)<<",\"knuth_standard_error\":"<<(probes>1?sqrt(max((long double)0,(ss-sum*sum/probes)/(probes-1)/probes)):0)<<",\"knuth_estimates\":";arr(out,ests,ests.size());out<<",\"knuth_depths\":";arr(out,depths,depths.size());out<<",\"profile\":[";bool comma=false;for(int d=0;d<128;d++)if(S.visits[d]){if(comma)out<<',';comma=true;out<<"{\"depth\":"<<d<<",\"visited\":"<<S.visits[d]<<",\"legal\":"<<S.survived[d]<<",\"children\":"<<S.branch[d]<<",\"naming_branches\":"<<S.namebranch[d]<<",\"map_branches\":"<<S.hbranch[d]<<'}';}out<<"],\"keys\":[";for(size_t i=0;i<S.found.size();i++){if(i)out<<',';auto&z=S.found[i];out<<"{\"inverse_naming\":";arr(out,z.name,m.n);out<<",\"h\":";arr(out,z.h,m.A);out<<",\"multiplicity\":"<<z.multiplicity<<'}';}out<<"]}\n";
 }catch(const exception&e){cerr<<e.what()<<'\n';return 2;}return 0;}
