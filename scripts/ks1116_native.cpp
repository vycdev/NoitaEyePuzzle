// Exact shared-letter-map search for the public Noita deck puzzle.
// The inherited circuit is used read-only; caps never certify impossibility.
#define main inherited_kt1110_main
#include "kt1110_native.cpp"
#undef main
#include <cmath>
#include <iomanip>
#include <random>
#include <stdexcept>
#include <functional>
struct Shared {
 Domain d; array<int,27> h{};
 Shared(const Model&m,const Packet&p):d(m,p){h.fill((1<<m.K)-1);array<Bits,83> nm;auto c=tierA(m,p,&nm);if(c.tier){d.names[0]=0;}else d.names=nm;}
 bool propagate(){
  const Model&M=d.M;bool changed=true;auto put=[&](int i,Bits z){z&=d.v[i];if(z!=d.v[i]){d.v[i]=z;changed=true;}return bool(z);};
  while(changed){changed=false;d.rounds++;
   for(auto&o:d.obs){uint32_t keep=0;int acts=0;for(int a=0;a<M.A;a++)if((o.letters&(1u<<a))&&(h[a]&o.acts)){keep|=1u<<a;acts|=h[a]&o.acts;}if(!keep||!acts)return false;if(keep!=o.letters){o.letters=keep;changed=true;}if(acts!=o.acts){o.acts=acts;changed=true;}if((keep&(keep-1))==0){int a=__builtin_ctz(keep),hh=h[a]&acts;if(hh!=h[a]){h[a]=hh;changed=true;}if(!hh)return false;}}
   for(auto&gate:d.gates){auto&o=d.obs[gate.oi];int al=0;for(int c=0;c<M.K;c++)if(o.acts&(1<<c)){bool ok=true;for(int j=0;j<gate.r;j++)if(!(d.v[gate.dst[j]]&d.v[gate.src[gate.perm[c][j]]])){ok=false;break;}if(ok)al|=1<<c;}if(!al)return false;if(al!=o.acts){o.acts=al;changed=true;}array<Bits,6>src{},dst{};for(int c=0;c<M.K;c++)if(al&(1<<c))for(int j=0;j<gate.r;j++){int k=gate.perm[c][j];Bits support=d.v[gate.dst[j]]&d.v[gate.src[k]];dst[j]|=support;src[k]|=support;}for(int j=0;j<gate.r;j++)if(!put(gate.src[j],src[j])||!put(gate.dst[j],dst[j]))return false;}
   for(auto&o:d.obs){uint32_t keep=0,b=o.letters;Bits sites=0;int only=-1;while(b){int a=__builtin_ctz(b);b&=b-1;int r=o.refs[a];Bits support=d.v[r]&d.names[o.g];if(support){keep|=1u<<a;sites|=support;if(only==-1)only=r;else if(only!=r)only=-2;}}if(!keep)return false;if(keep!=o.letters){o.letters=keep;changed=true;}if(sites!=d.names[o.g]){d.names[o.g]=sites;changed=true;}if(only>=0&&!put(only,sites))return false;}
   auto old=d.names;if(!matching(d.names,M.n))return false;if(old!=d.names)changed=true;
  }return true;
 }
};
struct Concrete {array<array<int,83>,9>deck{};array<int,9>pos{};array<int,83>name{};Bits used=0;Concrete(int n,int B){name.fill(-1);for(int b=0;b<B;b++)iota(deck[b].begin(),deck[b].begin()+n,0);}};
struct Choice{int kind,g,a,value;};
struct Prep{bool legal=false,leaf=false;vector<Choice>children;int consumed=0,known_names=0,known_h=0;};
struct Leaf{array<int,83>name;array<int,27>h;long double multiplicity;};
struct Search {
 Model M;Packet p;vector<vector<int>>oi;vector<vector<int>>U;uint64_t nodes=0,leaves=0,nodecap=0;double seconds=0;bool capped=false;int look=1,allflag=0;vector<Leaf>found;long double keys=0;array<uint64_t,128>visits{},survived{},branch{},namebranch{},hbranch{};int maxconsumed=0;uint64_t domainfails=0,physicalfails=0;
 chrono::steady_clock::time_point start;
 Search(Model m,Packet pp):M(m),p(pp){
  vector<map<int,int>>trie(1);vector<int>obsindex(1,-1);oi.resize(p.rows.size());int obs=0;
  for(size_t b=0;b<p.rows.size();b++){int node=0;for(int g:p.rows[b]){auto it=trie[node].find(g);if(it==trie[node].end()){int ch=trie.size();trie[node][g]=ch;trie.emplace_back();obsindex.push_back(obs++);node=ch;}else node=it->second;oi[b].push_back(obsindex[node]);}}
  for(int c=0;c<M.K;c++){vector<int>u;for(int x=0;x<M.n;x++){int y=(x+1)%M.n;if(c){auto[a,b]=M.edges[c-1];y=y==a?b:y==b?a:y;}u.push_back(y);}U.push_back(u);}
 }
 bool assign_name(Concrete&x,Shared&r,int g,int s){if(x.name[g]>=0)return x.name[g]==s;if((x.used&(Bits(1)<<s))||!(r.d.names[g]&(Bits(1)<<s)))return false;x.name[g]=s;x.used|=Bits(1)<<s;r.d.names[g]=Bits(1)<<s;return true;}
 Prep prepare(Concrete&x,Shared&r){
  Prep out;bool change=true;
  while(change){change=false;if(look&&!r.propagate()){domainfails++;return out;}
   for(size_t b=0;b<p.rows.size();b++)while(x.pos[b]<int(p.rows[b].size())){
    int t=x.pos[b],g=p.rows[b][t];auto&o=r.d.obs[oi[b][t]];
    if(x.name[g]<0&&pop(r.d.names[g])==1){if(!assign_name(x,r,g,first(r.d.names[g]))){physicalfails++;return out;}change=true;}
    if(x.name[g]<0)break;
    int a=0;while(a<M.A&&x.deck[b][M.bank[a]]!=x.name[g])a++;if(a==M.A||!(o.letters&(1u<<a))){physicalfails++;return out;}
    if(o.letters!=(1u<<a)){o.letters=1u<<a;change=true;}
    int hh=r.h[a]&o.acts;if(!hh){physicalfails++;return out;}if(hh!=r.h[a]){r.h[a]=hh;change=true;}
    if((hh&(hh-1))!=0)break;int c=__builtin_ctz(hh);if(o.acts!=hh){o.acts=hh;change=true;}
    auto old=x.deck[b];for(int s=0;s<M.n;s++)x.deck[b][s]=old[U[c][s]];x.pos[b]++;change=true;
   }
  }
  int best=100000,b=-1;for(size_t j=0;j<p.rows.size();j++){out.consumed+=x.pos[j];if(x.pos[j]<int(p.rows[j].size())&&x.pos[j]<best){best=x.pos[j];b=j;}}
  for(int g=0;g<M.n;g++)out.known_names+=x.name[g]>=0;for(int a=0;a<M.A;a++)out.known_h+=__builtin_popcount(r.h[a])==1;
  out.legal=true;if(b<0){out.leaf=true;return out;}int g=p.rows[b][x.pos[b]];auto&o=r.d.obs[oi[b][x.pos[b]]];
  if(x.name[g]<0){for(int a=0;a<M.A;a++){int s=x.deck[b][M.bank[a]];if((o.letters&(1u<<a))&&!(x.used&(Bits(1)<<s))&&(r.d.names[g]&(Bits(1)<<s)))out.children.push_back({0,g,a,s});}}
  else{int a=0;while(a<M.A&&x.deck[b][M.bank[a]]!=x.name[g])a++;if(a==M.A)throw runtime_error("prepare invariant");for(int c=0;c<M.K;c++)if(r.h[a]&(1<<c))out.children.push_back({1,g,a,c});}
  if(out.children.empty())out.legal=false;return out;
 }
 void apply(Concrete&x,Shared&r,const Choice&c){if(c.kind==0){if(!assign_name(x,r,c.g,c.value))throw runtime_error("invalid child");}else r.h[c.a]=1<<c.value;}
 void leaf(const Concrete&x,const Shared&r){Leaf z;z.name=x.name;z.multiplicity=1;Bits used=x.used;int missing=0;for(int g=0;g<M.n;g++)if(z.name[g]<0){int s=first(((Bits(1)<<M.n)-1)&~used);z.name[g]=s;used|=Bits(1)<<s;missing++;}for(int k=2;k<=missing;k++)z.multiplicity*=k;for(int a=0;a<M.A;a++){z.h[a]=__builtin_ctz(r.h[a]);z.multiplicity*=__builtin_popcount(r.h[a]);}leaves++;keys+=z.multiplicity;if(allflag||found.size()<8)found.push_back(z);}
 void dfs(Concrete x,Shared r,int depth){
  if(nodes>=nodecap||chrono::duration<double>(chrono::steady_clock::now()-start).count()>=seconds){capped=true;return;}nodes++;visits.at(depth)++;Prep v=prepare(x,r);maxconsumed=max(maxconsumed,v.consumed);if(!v.legal)return;survived[depth]++;if(v.leaf){leaf(x,r);return;}branch[depth]+=v.children.size();if(v.children[0].kind==0)namebranch[depth]++;else hbranch[depth]++;
  for(auto c:v.children){auto y=x;auto rr=r;apply(y,rr,c);dfs(y,rr,depth+1);if(capped)return;}
 }
};
static void arr(ostream&o,const auto&a,int n){o<<'[';for(int i=0;i<n;i++){if(i)o<<',';o<<a[i];}o<<']';}
int main(int argc,char**argv){try{
 if(argc!=3)throw runtime_error("usage input output");ifstream in(argv[1]);Model m;int E,B,look,probes,allflag,supN,supH;uint64_t cap,seed;double secs;in>>m.n>>m.A>>m.m>>m.s>>E>>B>>cap>>secs>>look>>probes>>seed>>allflag>>supN>>supH;for(int e=0;e<E;e++){int a,b;in>>a>>b;m.edges.push_back({a,b});}m.init();if(m.n>83||m.A>27||B>9||m.K>4)throw runtime_error("model bounds");Packet p=load(in);if(int(p.rows.size())!=B)throw runtime_error("body count");Search S(m,p);S.nodecap=cap;S.seconds=secs;S.look=look;S.allflag=allflag;Concrete root(m.n,B);Shared rel(m,p);if(supN)for(int g=0;g<m.n;g++){int s;in>>s;if(s>=0&&!S.assign_name(root,rel,g,s))throw runtime_error("invalid supplied naming");}if(supH)for(int a=0;a<m.A;a++){int c;in>>c;if(c>=0)rel.h[a]=1<<c;}if(!in)throw runtime_error("bad input");
 if(look==-1){auto c=check(m,p,2);ofstream out(argv[2]);out<<"{\"status\":\""<<(c.tier?"DEAD":"OPEN")<<"\",\"tier\":"<<c.tier<<"}\n";return 0;}
 S.start=chrono::steady_clock::now();S.dfs(root,rel,0);auto end=chrono::steady_clock::now();double elapsed=chrono::duration<double>(end-S.start).count();auto df=S.domainfails,pf=S.physicalfails;mt19937_64 rng(seed);long double sum=0,ss=0;int hits=0,truncated=0;vector<long double>ests;vector<int>depths;double probecap=10;
 for(int k=0;k<probes;k++){auto x=root;auto r=rel;long double weight=1,estimate=0;int depth=0;auto ps=chrono::steady_clock::now();bool trunc=false;for(;depth<128;depth++){estimate+=weight;auto q=S.prepare(x,r);if(!q.legal)break;if(q.leaf){hits++;break;}weight*=q.children.size();auto c=q.children[uniform_int_distribution<size_t>(0,q.children.size()-1)(rng)];S.apply(x,r,c);if(chrono::duration<double>(chrono::steady_clock::now()-ps).count()>probecap){trunc=true;break;}}truncated+=trunc;sum+=estimate;ss+=estimate*estimate;ests.push_back(estimate);depths.push_back(depth);}
 ofstream out(argv[2]);out<<setprecision(17);out<<"{\"status\":\""<<(S.capped?"CAPPED":S.leaves?"COMPLETE":"EMPTY")<<"\",\"nodes\":"<<S.nodes<<",\"complete_key_count\":"<<S.keys<<",\"canonical_leaves\":"<<S.leaves<<",\"seconds\":"<<elapsed<<",\"probe_seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-end).count()<<",\"max_consumed_cells\":"<<S.maxconsumed<<",\"domain_failures\":"<<df<<",\"physical_failures\":"<<pf<<",\"knuth_probes\":"<<probes<<",\"knuth_leaf_hits\":"<<hits<<",\"knuth_truncated_paths\":"<<truncated<<",\"knuth_estimated_nodes\":"<<(probes?sum/probes:0)<<",\"knuth_standard_error\":"<<(probes>1?sqrt(max((long double)0,(ss-sum*sum/probes)/(probes-1)/probes)):0)<<",\"knuth_estimates\":";arr(out,ests,ests.size());out<<",\"knuth_depths\":";arr(out,depths,depths.size());out<<",\"profile\":[";bool comma=false;for(int d=0;d<128;d++)if(S.visits[d]){if(comma)out<<',';comma=true;out<<"{\"depth\":"<<d<<",\"visited\":"<<S.visits[d]<<",\"legal\":"<<S.survived[d]<<",\"children\":"<<S.branch[d]<<",\"naming_branches\":"<<S.namebranch[d]<<",\"map_branches\":"<<S.hbranch[d]<<'}';}out<<"],\"keys\":[";for(size_t i=0;i<S.found.size();i++){if(i)out<<',';auto&z=S.found[i];out<<"{\"inverse_naming\":";arr(out,z.name,m.n);out<<",\"h\":";arr(out,z.h,m.A);out<<",\"multiplicity\":"<<z.multiplicity<<'}';}out<<"]}\n";
 }catch(const exception&e){cerr<<e.what()<<'\n';return 2;}return 0;}
