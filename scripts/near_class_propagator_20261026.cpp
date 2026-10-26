// Synthetic near-class inverse-action CSP. No file discovery or external inputs.
// D=id spends the single slot gauge. Q=S^-1; pos'=T_a(Q(pos)).
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <deque>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>
#include <vector>
#ifdef _WIN32
#include <windows.h>
#endif
using namespace std;
double awake(){
#ifdef _WIN32
 ULONGLONG t; if(!QueryUnbiasedInterruptTime(&t))throw runtime_error("awake clock");return t/1e7;
#else
 return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();
#endif
}
struct Wake {Wake(){
#ifdef _WIN32
 if(!SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED))throw runtime_error("wake request");
#endif
}~Wake(){
#ifdef _WIN32
 SetThreadExecutionState(ES_CONTINUOUS);
#endif
}};
struct Mask {
 uint64_t lo=0,hi=0;
 bool operator==(Mask b)const{return lo==b.lo&&hi==b.hi;}
 bool operator!=(Mask b)const{return !(*this==b);}
 Mask operator&(Mask b)const{return {lo&b.lo,hi&b.hi};}
 Mask operator|(Mask b)const{return {lo|b.lo,hi|b.hi};}
 Mask operator~()const{return {~lo,~hi};}
 bool any()const{return lo||hi;}
 int count()const{return __builtin_popcountll(lo)+__builtin_popcountll(hi);}
 int first()const{return lo?__builtin_ctzll(lo):64+__builtin_ctzll(hi);}
 bool has(int x)const{return x<64?((lo>>x)&1):((hi>>(x-64))&1);}
 void add(int x){if(x<64)lo|=1ULL<<x;else hi|=1ULL<<(x-64);}
};
Mask bit(int x){Mask m;m.add(x);return m;}
struct DSU {
 vector<int> p;int add(){int i=p.size();p.push_back(i);return i;}
 int find(int x){return p[x]==x?x:p[x]=find(p[x]);}
 void join(int x,int y){x=find(x);y=find(y);if(x!=y)p[y]=x;}
};
struct Element {int table,x,y;};
struct Constraint {int kind,id;}; // 0 element,1 allDifferent,2 transpose,3 unequal
struct Input {int n,a,m;vector<vector<int>> ct,known;};
Input read_input(string path){
 ifstream f(path);Input p;if(!(f>>p.n>>p.a>>p.m))throw runtime_error("packet header");
 if(p.n<2||p.n>83||p.a<1||p.a*2>p.n||p.m<1||p.m>20)throw runtime_error("packet bounds");
 for(int i=0;i<p.m;i++){int l,k;f>>l>>k;if(k<0||k>l||l>1000)throw runtime_error("length");vector<int> c(l),s(k);for(int&x:c){f>>x;if(x<0||x>=p.n)throw runtime_error("card");}for(int&x:s){f>>x;if(x<0||x>=p.a)throw runtime_error("letter");}p.ct.push_back(c);p.known.push_back(s);}
 if(!f)throw runtime_error("packet truncation");return p;
}
struct Solver {
 Input p;int n,a;Mask full;double start,deadline;bool expired=false;
 vector<Mask> d;vector<vector<int>> watch;vector<Constraint> cs;vector<char> queued;deque<int> work;
 vector<vector<int>> tables,groups;vector<pair<int,int>> nes;vector<Element> els;
 vector<pair<int,Mask>> trail;vector<int> reads;vector<int> keyvars;
 long long calls=0,changes=0,conflicts=0,nodes=0,leaves=0,invalid_leaves=0,solutions=0;
 int maxdepth=0;vector<int> foundQ,foundR;vector<pair<int,int>> foundT;vector<vector<int>> foundText;
 size_t initial_edges=0;bool initial_ok=true;int oracle_mask=0;
 Solver(Input pp,double seconds,string oracle):p(pp),n(p.n),a(p.a){
  start=awake();deadline=start+seconds;for(int i=0;i<n;i++)full.add(i);
  // Build only paths required by known prefixes. Shared prefix/card cells memoize.
  DSU u;vector<pair<int,int>> fixed;vector<tuple<int,int,int>> edges;
  vector<int> roots(n),rr(a);for(int c=0;c<n;c++){roots[c]=u.add();fixed.push_back({roots[c],c});}for(int&v:rr)v=u.add();
  vector<int> parent(1,-1),letter(1,-1);map<pair<int,int>,int> children;map<pair<int,int>,int> pos;
  for(int c=0;c<n;c++)pos[{0,c}]=roots[c];
  auto position=[&](int node,int c){
   vector<int> stack;int at=node;while(!pos.count({at,c})){stack.push_back(at);at=parent[at];}
   int v=pos[{at,c}];for(auto it=stack.rbegin();it!=stack.rend();++it){int w=u.add();edges.emplace_back(letter[*it],v,w);pos[{*it,c}]=w;v=w;}return v;
  };
  for(int m=0;m<p.m;m++){int node=0;for(int t=0;t<(int)p.known[m].size();t++){int b=p.known[m][t],c=p.ct[m][t];u.join(rr[b],position(node,c));auto k=make_pair(node,b);if(!children.count(k)){children[k]=parent.size();parent.push_back(node);letter.push_back(b);}node=children[k];}}
  map<int,int> compact;auto cv=[&](int v){v=u.find(v);if(!compact.count(v)){compact[v]=d.size();d.push_back(full);}return compact[v];};
  for(int v=0;v<(int)u.p.size();v++)cv(v);
  reads.resize(a);for(int b=0;b<a;b++)reads[b]=cv(rr[b]);
  for(auto [v,x]:fixed){int z=cv(v);d[z]=d[z]&bit(x);if(!d[z].any())initial_ok=false;}
  tables.resize(a+1);for(auto&t:tables)for(int i=0;i<n;i++){t.push_back(d.size());d.push_back(full);}
  for(auto [b,x,y]:edges){int z=d.size();d.push_back(full);els.push_back({0,cv(x),z});els.push_back({b+1,z,cv(y)});}
  initial_edges=edges.size();
  groups.push_back(tables[0]);groups.push_back(reads);
  // A shared state is a permutation: tracked distinct cards have distinct slots.
  vector<vector<int>> ng(parent.size());for(auto [k,v]:pos)ng[k.first].push_back(cv(v));
  for(auto&g:ng)if(g.size()>1)groups.push_back(g);
  // Q(read bank) and T_b(Q(read_b)) are both outside the whole read bank.
  for(int b=0;b<a;b++){
   int v=d.size();d.push_back(full);int w=d.size();d.push_back(full);
   els.push_back({0,reads[b],v});els.push_back({b+1,v,w});
   for(int r:reads){nes.push_back({v,r});nes.push_back({w,r});}
  }
  keyvars=tables[0];keyvars.insert(keyvars.end(),reads.begin(),reads.end());for(int b=1;b<=a;b++)keyvars.insert(keyvars.end(),tables[b].begin(),tables[b].end());
  watch.resize(d.size());
  auto add=[&](int kind,int id,vector<int> vs){int k=cs.size();cs.push_back({kind,id});sort(vs.begin(),vs.end());vs.erase(unique(vs.begin(),vs.end()),vs.end());for(int v:vs)watch[v].push_back(k);};
  for(int i=0;i<(int)els.size();i++){auto e=els[i];vector<int> vs=tables[e.table];vs.push_back(e.x);vs.push_back(e.y);add(0,i,vs);}
  for(int i=0;i<(int)groups.size();i++)add(1,i,groups[i]);
  for(int b=1;b<=a;b++)add(2,b,tables[b]);
  for(int i=0;i<(int)nes.size();i++)add(3,i,{nes[i].first,nes[i].second});
  queued.resize(cs.size());
  if(!oracle.empty()){
   ifstream f(oracle);f>>oracle_mask;vector<int> q(n),r(a);vector<pair<int,int>> ts(a);for(int&v:q)f>>v;for(int&v:r)f>>v;for(auto&[x,y]:ts)f>>x>>y;if(!f)throw runtime_error("oracle file");
   if(oracle_mask&1)for(int i=0;i<n;i++)d[tables[0][i]]=d[tables[0][i]]&bit(q[i]);
   if(oracle_mask&2)for(int b=0;b<a;b++)d[reads[b]]=d[reads[b]]&bit(r[b]);
   if(oracle_mask&4)for(int b=0;b<a;b++)for(int i=0;i<n;i++){auto[x,y]=ts[b];int v=i==x?y:i==y?x:i;d[tables[b+1][i]]=bit(v);}
  }
  for(auto m:d)if(!m.any())initial_ok=false;
  for(int i=0;i<(int)cs.size();i++)schedule(i);
 }
 void schedule(int c){if(!queued[c]){queued[c]=1;work.push_back(c);}}
 bool narrow(int v,Mask keep){Mask next=d[v]&keep;if(next==d[v])return true;if(!next.any())return false;trail.push_back({v,d[v]});d[v]=next;changes++;for(int c:watch[v])schedule(c);return true;}
 bool element(int id){
  auto e=els[id];auto&t=tables[e.table];Mask x=d[e.x],y=d[e.y],sx,sy;
  // General element supports, with reverse filtering when the output is forced.
  Mask rem=x;while(rem.any()){int i=rem.first();rem=rem&~bit(i);Mask s=d[t[i]]&y;if(s.any()){sx.add(i);sy=sy|s;}}
  if(!narrow(e.x,sx)||!narrow(e.y,sy))return false;
  if(d[e.x].count()==1)return narrow(t[d[e.x].first()],d[e.y]);
  // Every table is a permutation. A forced target has no preimage outside X.
  if(d[e.y].count()==1)for(int i=0;i<n;i++)if(!d[e.x].has(i)&&!narrow(t[i],~d[e.y]))return false;
  return true;
 }
 bool distinct(int id){
  auto&g=groups[id];Mask singles;for(int v:g)if(d[v].count()==1){if((singles&d[v]).any())return false;singles=singles|d[v];}
  for(int v:g)if(d[v].count()>1&&!narrow(v,~singles))return false;
  // Hidden single is sound only for a complete n-cell permutation.
  if((int)g.size()==n){array<int,83> count{},where{};for(int v:g){Mask rem=d[v];while(rem.any()){int x=rem.first();rem=rem&~bit(x);count[x]++;where[x]=v;}}for(int x=0;x<n;x++){if(!count[x])return false;if(count[x]==1&&!narrow(where[x],bit(x)))return false;}}
  return true;
 }
 bool transpose(int b){
  auto&t=tables[b];vector<int> no;for(int i=0;i<n;i++)if(!d[t[i]].has(i))no.push_back(i);if(no.size()>2)return false;
  vector<Mask> out(n);vector<int> degree(n);int pairs=0;bool identity=no.empty();
  for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
   if((!no.empty()&&no[0]!=i&&no[0]!=j)||(no.size()==2&&no[1]!=i&&no[1]!=j))continue;
   if(d[t[i]].has(j)&&d[t[j]].has(i)){out[i].add(j);out[j].add(i);degree[i]++;degree[j]++;pairs++;}
  }
  if(!identity&&!pairs)return false;
  for(int i=0;i<n;i++){if(identity||pairs>degree[i])out[i].add(i);if(!narrow(t[i],out[i]))return false;}return true;
 }
 bool propagate(){
  if(!initial_ok)return false;
  while(!work.empty()){
   if((calls++&4095)==0&&awake()>=deadline){expired=true;return false;}
   int k=work.front();work.pop_front();queued[k]=0;auto c=cs[k];bool ok;
   if(c.kind==0)ok=element(c.id);else if(c.kind==1)ok=distinct(c.id);else if(c.kind==2)ok=transpose(c.id);else {auto[x,y]=nes[c.id];ok=x!=y;if(ok&&d[x].count()==1)ok=narrow(y,~d[x]);if(ok&&d[y].count()==1)ok=narrow(x,~d[y]);}
   if(!ok){conflicts++;return false;}
  }return true;
 }
 void undo(size_t mark){while(trail.size()>mark){auto[v,m]=trail.back();trail.pop_back();d[v]=m;}work.clear();fill(queued.begin(),queued.end(),0);}
 bool leaf(){
  leaves++;vector<int>q(n),r(a);vector<pair<int,int>>ts(a,{-1,-1});for(int i=0;i<n;i++)q[i]=d[tables[0][i]].first();for(int b=0;b<a;b++){r[b]=d[reads[b]].first();for(int i=0;i<n;i++)if(d[tables[b+1][i]].first()!=i){ts[b]={i,d[tables[b+1][i]].first()};break;}}
  vector<vector<int>> text;for(int m=0;m<p.m;m++){
   vector<int>pos(n);iota(pos.begin(),pos.end(),0);vector<int>s;for(int t=0;t<(int)p.ct[m].size();t++){
    int at=pos[p.ct[m][t]],b=-1;for(int j=0;j<a;j++)if(r[j]==at){b=j;break;}if(b<0||(t<(int)p.known[m].size()&&b!=p.known[m][t])){invalid_leaves++;return false;}s.push_back(b);auto[x,y]=ts[b];for(int&v:pos){v=q[v];if(v==x)v=y;else if(v==y)v=x;}
   }text.push_back(s);
  }
  solutions++;foundQ=q;foundR=r;foundT=ts;foundText=text;return true;
 }
 bool search(int depth=0){
  nodes++;maxdepth=max(maxdepth,depth);if(awake()>=deadline){expired=true;return false;}if(!propagate())return false;
  int best=-1,bc=100000;size_t bd=0;for(int v:keyvars){int k=d[v].count();if(k>1&&(k<bc||(k==bc&&watch[v].size()>bd))){best=v;bc=k;bd=watch[v].size();}}
  if(best<0)return leaf();
  // Most constrained key cell; degree breaks ties. Binary value/exclusion trail.
  int value=d[best].first();size_t mark=trail.size();if(narrow(best,bit(value))&&search(depth+1))return true;undo(mark);if(expired)return false;
  if(narrow(best,~bit(value))&&search(depth+1))return true;undo(mark);return false;
 }
 void output(string path,bool sat){
  ofstream o(path);if(!o)throw runtime_error("output path");o.precision(12);o<<"{\"status\":\""<<(sat?"SAT":expired?"UNKNOWN":"UNSAT")<<"\",\"awake_seconds\":"<<awake()-start<<",\"nodes\":"<<nodes<<",\"propagator_calls\":"<<calls<<",\"domain_changes\":"<<changes<<",\"conflicts\":"<<conflicts<<",\"leaf_keys\":"<<leaves<<",\"invalid_full_decodes\":"<<invalid_leaves<<",\"solutions_found\":"<<solutions<<",\"max_depth\":"<<maxdepth<<",\"variables\":"<<d.size()<<",\"path_edges\":"<<initial_edges<<",\"constraints\":"<<cs.size()<<",\"oracle_mask\":"<<oracle_mask;
  auto arr=[&](auto&v){o<<'[';bool first=true;for(auto x:v){if(!first)o<<',';first=false;o<<x;}o<<']';};
  if(sat){o<<",\"key\":{\"S\":";vector<int>s(n);for(int i=0;i<n;i++)s[foundQ[i]]=i;arr(s);o<<",\"read\":";arr(foundR);o<<",\"transpositions\":[";for(int b=0;b<a;b++){if(b)o<<',';o<<'['<<foundT[b].first<<','<<foundT[b].second<<']';}o<<"]},\"plaintext\":[";for(int m=0;m<p.m;m++){if(m)o<<',';arr(foundText[m]);}o<<']';}o<<"}\n";
 }
};
int main(int argc,char**argv){try{if(argc<4)throw runtime_error("packet output seconds [oracle]");Wake wake;Solver s(read_input(argv[1]),stod(argv[3]),argc>4?argv[4]:"");bool sat=s.search();s.output(argv[2],sat);cout<<(sat?"SAT":s.expired?"UNKNOWN":"UNSAT")<<" "<<awake()-s.start<<" seconds, "<<s.nodes<<" nodes\n";return 0;}catch(const exception&e){cerr<<e.what()<<'\n';return 2;}}
