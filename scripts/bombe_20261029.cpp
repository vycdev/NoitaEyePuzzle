// Necessary-condition crib rejection, never a decoder. See REPRODUCE.md and proof.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <sstream>
#include <string>
#include <vector>
#ifdef __APPLE__
#include <pthread.h>
#endif
using namespace std;using Bits=unsigned __int128;
const Bits MASK=(Bits(1)<<83)-1;
int mod(int x){x%=83;return x<0?x+83:x;}
Bits rot(Bits x,int d){d=mod(d);return d?((x<<d)|(x>>(83-d)))&MASK:x;}
struct Meta{Bits phi=0,read=0,bank=0,dest=0;};
struct Eq{int lhs,rhs,d;};
struct Rule{vector<Eq>options;int body,time,previous;};
struct Undo{int child,root,oldsize;Meta oldmeta;};
// Partial permutations are stored as modular potentials plus disjoint occupied-site bitsets.
struct Store{
 int A,law,N;vector<int>parent,size,off;vector<Meta>meta;vector<Undo>trail;int maxphi=0;
 Store(int a,int l):A(a),law(l),N(83+(l?3:2)*a),parent(N),size(N,1),off(N),meta(N){
  iota(parent.begin(),parent.end(),0);for(int c=0;c<83;c++)meta[c].phi=1;
  for(int a=0;a<A;a++){meta[83+a].read=1;meta[83+a].bank=3;if(!law)meta[83+A+a].dest=1;}
 }
 pair<int,int>find(int x)const{int d=0;while(parent[x]!=x){d=mod(d+off[x]);x=parent[x];}return {x,d};}
 // Returns 1 if already proved, 0 if admissible, -1 if forbidden by a legal-key axiom.
 int relation(Eq e,int *reason=nullptr)const{
  auto [u,du]=find(e.lhs);auto [v,dv]=find(e.rhs);int d=mod(dv+e.d-du); // root u = root v + d
  if(u==v){if(reason)*reason=1;return d==0?1:-1;}
  Meta x=meta[u],y=meta[v];Bits pp=rot(x.phi,d),rr=rot(x.read,d),bb=rot(x.bank,d),zz=rot(x.dest,d);
  int why=0;
  if(pp&y.phi)why=2;else if(bb&y.bank)why=3;else if((rr&y.dest)||(zz&y.read))why=4;
  if(!why && (law || (x.read && y.dest) || (x.dest && y.read))){
   // Legal anchor z[a] != r[a]+1; general transposition endpoints differ.
   for(int a=0;a<A;a++){
    int q=law?83+A+a:83+a,z=law?83+2*A+a:83+A+a;
    auto [qr,qd]=find(q);auto [zr,zd]=find(z);
    if(qr==u){qr=v;qd=mod(qd+d);}if(zr==u){zr=v;zd=mod(zd+d);}
    if(qr==zr&&mod(zd-qd)==(law?0:1)){why=5;break;}
   }
  }
  if(reason)*reason=why;return why?-1:0;
 }
 void join(Eq e){
  auto [u,du]=find(e.lhs);auto [v,dv]=find(e.rhs);int d=mod(dv+e.d-du);if(u==v)return;
  if(size[u]>size[v]){swap(u,v);d=mod(-d);}
  trail.push_back({u,v,size[v],meta[v]});parent[u]=v;off[u]=d;size[v]+=size[u];
  meta[v].phi|=rot(meta[u].phi,d);meta[v].read|=rot(meta[u].read,d);meta[v].bank|=rot(meta[u].bank,d);meta[v].dest|=rot(meta[u].dest,d);
 }
 void undo(size_t mark){while(trail.size()>mark){auto t=trail.back();trail.pop_back();parent[t.child]=t.child;off[t.child]=0;size[t.root]=t.oldsize;meta[t.root]=t.oldmeta;}}
 int relative_phi()const{int root=find(0).first,n=0;for(int c=0;c<83;c++)n+=find(c).first==root;return n;}
};
struct Law{
 virtual Rule event(int A,int j,int t,int prev,const vector<int>&p,const vector<int>&c)const=0;
 virtual ~Law()=default;
};
struct Anchor:Law{
 Rule event(int A,int j,int t,int prev,const vector<int>&p,const vector<int>&c)const override{
  Rule r{{},j,t,prev};int x=83+p[t];
  if(prev<0)r.options.push_back({x,c[t],mod(t)});
  else r.options.push_back({x,83+A+p[prev],mod(t-prev-1)});
  for(int s=max(0,prev+1);s<=t-2;s++)r.options.push_back({x,83+p[s],mod(t-s)});
  return r;
 }
};
struct Swap:Law{
 Rule event(int A,int j,int t,int prev,const vector<int>&p,const vector<int>&c)const override{
  Rule r{{{83+p[t],c[t],mod(t)}},j,t,prev};
  for(int s=0;s<t;s++){r.options.push_back({83+p[t],83+A+p[s],mod(t-s-1)});r.options.push_back({83+p[t],83+2*A+p[s],mod(t-s-1)});}
  return r;
 }
};
struct Result{bool rejected=false;vector<int>trace;int unions=0,phi=0,phi_max=0,phi_equalities=0,rule=-1;uint64_t tested=0;double us=0;};
struct Engine{
 int A,law;vector<vector<int>>ct;Anchor anchor;Swap sw;
 Engine(int a,int l,vector<vector<int>>cc):A(a),law(l),ct(std::move(cc)){}
 Result run(const vector<vector<int>>&p){
  auto begin=chrono::steady_clock::now();Store s(A,law);vector<Rule>rules;
  const Law&model=law?static_cast<const Law&>(sw):static_cast<const Law&>(anchor);
  for(int j=0;j<(int)p.size();j++){array<int,83>last;last.fill(-1);for(int t=0;t<(int)p[j].size();t++){int c=ct[j][t];rules.push_back(model.event(A,j,t,last[c],p[j],ct[j]));last[c]=t;}}
  // Smallest menus first; stable rule IDs are original body/time order.
  vector<int>order(rules.size());iota(order.begin(),order.end(),0);stable_sort(order.begin(),order.end(),[&](int a,int b){return rules[a].options.size()<rules[b].options.size();});
  Result out;bool change=true;vector<char>done(rules.size());
  while(change&&!out.rejected){change=false;
   for(int i:order){if(done[i])continue;int possible=0;Eq only{};bool satisfied=false;
    for(Eq e:rules[i].options){out.tested++;int q=s.relation(e);if(q==1){satisfied=true;break;}if(q==0){possible++;only=e;if(possible==2)break;}}
    if(satisfied){done[i]=1;continue;}
    if(possible==0){out.rejected=true;out.rule=i;out.trace.push_back(i);break;}
    if(possible==1){s.join(only);out.unions++;out.trace.push_back(i);done[i]=1;change=true;}
   }
  }
  out.phi=s.relative_phi();array<int,173> counts{};for(int c=0;c<83;c++)counts[s.find(c).first]++;for(int n:counts){out.phi_max=max(out.phi_max,n);if(n)out.phi_equalities+=n-1;}s.undo(0);for(int i=0;i<s.N;i++)if(s.parent[i]!=i||s.off[i])throw runtime_error("trail undo failed");
  out.us=chrono::duration<double,micro>(chrono::steady_clock::now()-begin).count();return out;
 }
};
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 if(argc<3){cerr<<"bombe input output [repeat]\n";return 2;}
 ifstream in(argv[1]);ofstream out(argv[2]);int A,M,law,Q;in>>A>>M>>law;vector<vector<int>>ct(M);for(auto &r:ct){int n;in>>n;r.resize(n);for(int&c:r)in>>c;}in>>Q;Engine e(A,law,ct);
 int repeat=argc>3?atoi(argv[3]):1;
 for(int id=0;id<Q;id++){
  vector<vector<int>>p(M);for(auto &r:p){int n;in>>n;r.resize(n);for(int&a:r)in>>a;}
  if(!in){cerr<<"bad packet\n";return 3;}
  Result r;double total=0;for(int k=0;k<repeat;k++){r=e.run(p);total+=r.us;}
  out<<"{\"id\":"<<id<<",\"status\":\""<<(r.rejected?"REJECTED":"NOT_REFUTED")<<"\",\"us\":"<<total/repeat<<",\"unions\":"<<r.unions<<",\"phi_relative_to_0\":"<<r.phi<<",\"phi_max_component\":"<<r.phi_max<<",\"phi_equalities\":"<<r.phi_equalities<<",\"tested\":"<<r.tested<<",\"trace\":[";
  if(r.rejected)for(size_t i=0;i<r.trace.size();i++){if(i)out<<',';out<<r.trace[i];}out<<"]}\n";
 }
}
