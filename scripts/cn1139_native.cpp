// ORIGINSET1139: fixed rank-parity deck puzzle naming circuit.
// Specialized from the pinned1129 forward/backward origin-set implementation.
#include <algorithm>
#include <array>
#include <bitset>
#include <stdexcept>
#include <iomanip>
#include <chrono>
#include <cstdint>
#include <deque>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Bits=__uint128_t;
int countb(Bits x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
int first(Bits x){return (uint64_t)x?__builtin_ctzll((uint64_t)x):64+__builtin_ctzll((uint64_t)(x>>64));}
Bits one(int x){return Bits(1)<<x;}
// Lever2: allocation-free ascending domain iteration.
struct BitRange{Bits bits;struct Iterator{Bits b;int operator*()const{return first(b);}Iterator&operator++(){b&=b-1;return *this;}bool operator!=(const Iterator&o)const{return b!=o.b;}};Iterator begin()const{return {bits};}Iterator end()const{return {0};}};
BitRange vals(Bits x){return {x};}
struct Observation{int glyph,letter,action;vector<int> refs,dest,inputs;vector<vector<int>> src;};
struct Change{int id;Bits old;};
struct Frame{vector<vector<int>> deck;vector<int> t;};
struct Key{vector<int> inv,h;long double mult;};
struct Engine{
 int n,A,K,B;vector<int> bank;vector<vector<int>> U,ct,pos;vector<Observation> obs;
 vector<Bits> d;vector<vector<int>> dep;vector<int> names,hm;vector<Change> trail;
 vector<pair<int,int>> tasks;deque<int> queue;vector<char> pending;bool baseok=true;
 uint64_t nodes=0,cap=0,events=0;bool stopped=false,active_timer=false;string reason;double seconds;chrono::steady_clock::time_point start;
 vector<Key> keys;
 int cell(Bits v){int id=d.size();d.push_back(v);dep.emplace_back();return id;}
 int task(int type,int oi,vector<int> ids){int id=tasks.size();tasks.push_back({type,oi});sort(ids.begin(),ids.end());ids.erase(unique(ids.begin(),ids.end()),ids.end());for(int x:ids)dep[x].push_back(id);return id;}
 void schedule(int i){if(!pending[i]){pending[i]=1;queue.push_back(i);}}
 bool put(int i,Bits v){v&=d[i];if(v==d[i])return v!=0;trail.push_back({i,d[i]});d[i]=v;for(int t:dep[i])schedule(t);return v!=0;}
 void clearq(){queue.clear();fill(pending.begin(),pending.end(),0);}
 void undo(size_t mark){clearq();while(trail.size()>mark){auto x=trail.back();trail.pop_back();d[x.id]=x.old;}}
 Engine(int nn,int aa,int kk,int bb,vector<int> bk,vector<vector<int>> uu,vector<vector<int>> pp):n(nn),A(aa),K(kk),B(bb),bank(bk),U(uu),ct(pp){
  for(int g=0;g<n;g++)names.push_back(cell((one(n)-1)));
  for(int a=0;a<A;a++)hm.push_back(cell(one(a%2)));
  vector<int> identity;for(int s=0;s<n;s++)identity.push_back(cell(one(s)));
  struct Trie{vector<int> state;map<int,int> child;};vector<Trie> trie(1);trie[0].state=identity;
  vector<int> affected;for(int s=0;s<n;s++){bool diff=false;for(int c=1;c<K;c++)diff|=U[c][s]!=U[0][s];if(diff)affected.push_back(s);}
  pos.resize(B);
  for(int b=0;b<B;b++){
   int node=0;
   for(int g:ct[b]){
    int oi;
    if(!trie[node].child.count(g)){
     auto old=trie[node].state;Observation o;o.glyph=g;o.letter=cell(one(A)-1);o.action=cell(one(K)-1);for(int s:bank)o.refs.push_back(old[s]);
     vector<int> next(n);for(int s=0;s<n;s++)next[s]=old[U[0][s]];
     for(int s:affected){vector<int> refs;Bits z=0;for(int c=0;c<K;c++){refs.push_back(old[U[c][s]]);z|=d[refs.back()];}int y=cell(z);o.dest.push_back(y);o.src.push_back(refs);next[s]=y;}
     for(auto &r:o.src)o.inputs.insert(o.inputs.end(),r.begin(),r.end());sort(o.inputs.begin(),o.inputs.end());o.inputs.erase(unique(o.inputs.begin(),o.inputs.end()),o.inputs.end());
     oi=obs.size();obs.push_back(o);int child=trie.size();trie[node].child[g]=child;trie.push_back({next,{}});
    }else{
     int child=trie[node].child[g]; // The observation number is recorded at each trie edge below.
     oi=-1;(void)child;
    }
    // Map edge to observation via creation order, independent of vector relocation.
    int child=trie[node].child[g];
    // Each nonroot node has one creation index; obs and trie nodes are in lockstep.
    oi=child-1;pos[b].push_back(oi);node=child;
   }
  }
  for(int oi=0;oi<(int)obs.size();oi++){
   auto &o=obs[oi];vector<int> ids={o.letter,names[o.glyph]};ids.insert(ids.end(),o.refs.begin(),o.refs.end());task(0,oi,ids);
   ids={o.letter,o.action};ids.insert(ids.end(),hm.begin(),hm.end());task(1,oi,ids);
   ids={o.action};ids.insert(ids.end(),o.dest.begin(),o.dest.end());for(auto &r:o.src)ids.insert(ids.end(),r.begin(),r.end());task(2,oi,ids);
  }
  task(3,0,names);pending.resize(tasks.size());for(int i=0;i<(int)tasks.size();i++)schedule(i);
  baseok=propagate();clearq();trail.clear();events=0;
 }
 // Lever1: same perfect-matching / alternating-cycle support, no heap recursion.
 bool matching(){
  array<int,128> own,order;own.fill(-1);array<Bits,128> dom{},reach{};
  for(int g=0;g<n;g++){dom[g]=d[names[g]];order[g]=g;}
  auto aug=[&](auto&&self,int g,Bits&seen)->bool{Bits bits=dom[g]&~seen;while(bits){int ss=first(bits);bits&=bits-1;if(seen&one(ss))continue;seen|=one(ss);if(own[ss]<0||self(self,own[ss],seen)){own[ss]=g;return true;}}return false;};
  stable_sort(order.begin(),order.begin()+n,[&](int a,int b){return countb(dom[a])<countb(dom[b]);});
  for(int i=0;i<n;i++){if(deadline())return false;Bits seen=0;if(!aug(aug,order[i],seen))return false;}
  for(int g=0;g<n;g++){reach[g]=one(g);for(int ss:vals(dom[g]))reach[g]|=one(own[ss]);}
  for(int k=0;k<n;k++){if(deadline())return false;for(int g=0;g<n;g++)if(reach[g]&one(k))reach[g]|=reach[k];}
  for(int g=0;g<n;g++){Bits z=0;for(int ss:vals(dom[g]))if(reach[own[ss]]&one(g))z|=one(ss);if(!put(names[g],z))return false;}return true;
 }
 bool propagate(){
  while(!queue.empty()){
   if((events&31)==0 && deadline())return false;
   int ti=queue.front();queue.pop_front();pending[ti]=0;events++;auto [type,oi]=tasks[ti];if(type==3){if(!matching())return false;continue;}auto &o=obs[oi];
   if(type==0){
    Bits letters=0,origins=0;for(int a:vals(d[o.letter])){Bits v=d[o.refs[a]]&d[names[o.glyph]];if(v){letters|=one(a);origins|=v;}}
    if(!put(o.letter,letters)||!put(names[o.glyph],origins))return false;
    if(countb(d[o.letter])==1&&!put(o.refs[first(d[o.letter])],d[names[o.glyph]]))return false;
   }else if(type==1){
    Bits letters=0,acts=0;for(int a:vals(d[o.letter])){Bits v=d[hm[a]]&d[o.action];if(v){letters|=one(a);acts|=v;}}
    if(!put(o.letter,letters)||!put(o.action,acts))return false;
    if(countb(d[o.letter])==1&&!put(hm[first(d[o.letter])],d[o.action]))return false;
   }else{
    Bits acts=0;for(int c:vals(d[o.action])){bool ok=true;for(int j=0;j<(int)o.dest.size();j++)if(!(d[o.dest[j]]&d[o.src[j][c]])){ok=false;break;}if(ok)acts|=one(c);}
    if(!put(o.action,acts))return false;
    for(int j=0;j<(int)o.dest.size();j++){Bits z=0;for(int c:vals(acts))z|=d[o.src[j][c]];if(!put(o.dest[j],z))return false;}

    for(int x:o.inputs){Bits z=0;for(int c:vals(acts)){Bits support=d[x];for(int j=0;j<(int)o.dest.size();j++)if(o.src[j][c]==x)support&=d[o.dest[j]];z|=support;}if(!put(x,z))return false;}
   }
  }return true;
 }
 bool deadline(){if(active_timer && chrono::duration<double>(chrono::steady_clock::now()-start).count()>=seconds){stopped=true;reason="TIME";return true;}return false;}
 bool timed(){if(nodes>=cap){stopped=true;reason="NODES";return true;}return deadline();}
 void leaf(){
  if(keys.size()>=100000){stopped=true;reason="KEY_STORAGE";return;}
  Key key;key.inv.resize(n,-1);key.h.resize(A);vector<char> used(n);long double mult=1;int free=0;
  // Every observed glyph was fixed by the physical walk. Unobserved origins are unconstrained.
  vector<char> seen(n);for(auto &r:ct)for(int g:r)seen[g]=1;
  for(int g=0;g<n;g++)if(seen[g]){if(countb(d[names[g]])!=1)throw runtime_error("unfixed observed glyph");key.inv[g]=first(d[names[g]]);used[key.inv[g]]=1;}
  for(int g=0;g<n;g++)if(key.inv[g]<0){int s=0;while(used[s])s++;key.inv[g]=s;used[s]=1;free++;mult*=free;}
  for(int a=0;a<A;a++){key.h[a]=first(d[hm[a]]);mult*=countb(d[hm[a]]);}key.mult=mult;keys.push_back(key);
 }
 void dfs(Frame state){
  if(stopped||timed())return;nodes++;size_t mark=trail.size();if(!propagate()){undo(mark);return;}
  int branch=-1;Bits choices=0;int best=1000000;
  bool progress=true;
  while(progress){
   progress=false;branch=-1;best=1000000;
   for(int b=0;b<B;b++){
    if(state.t[b]>=(int)ct[b].size())continue;
    int t=state.t[b],oi=pos[b][t];auto &o=obs[oi];Bits origins=0;
    for(int a:vals(d[o.letter])){int s=state.deck[b][bank[a]];if(d[names[o.glyph]]&one(s))origins|=one(s);}
    if(!put(names[o.glyph],origins)){undo(mark);return;}
    if(countb(origins)>1){int quality=countb(d[o.letter])==1?0:1000;quality+=countb(origins);if(quality<best){best=quality;branch=names[o.glyph];choices=origins;}continue;}
    int origin=first(origins),a=-1;for(int aa=0;aa<A;aa++)if(state.deck[b][bank[aa]]==origin){a=aa;break;}
    if(a<0||!put(o.letter,one(a))){undo(mark);return;}
    if(countb(d[hm[a]])>1){int quality=100+countb(d[hm[a]]);if(quality<best){best=quality;branch=hm[a];choices=d[hm[a]];}continue;}
    int c=first(d[hm[a]]);vector<int> next(n);for(int s=0;s<n;s++)next[s]=state.deck[b][U[c][s]];state.deck[b]=std::move(next);state.t[b]++;progress=true;
   }
   if(!propagate()){undo(mark);return;}
  }
  bool done=true;for(int b=0;b<B;b++)done&=state.t[b]==(int)ct[b].size();
  if(done){leaf();undo(mark);return;}
  if(branch<0)throw runtime_error("missing branch");
  for(int v:vals(choices)){size_t child=trail.size();if(put(branch,one(v)))dfs(state);undo(child);if(stopped)break;}
  undo(mark);
 }
 void run(const string &label,double secs,uint64_t lim,const vector<vector<int>> &crib,const vector<int>& fixedname,const vector<int>& fixedh){
  if(!trail.empty()||!queue.empty())throw runtime_error("state leak before crib");keys.clear();nodes=events=0;stopped=false;reason="";seconds=secs;cap=lim;active_timer=false;bool ok=baseok;
  for(int g=0;g<(int)fixedname.size() && ok;g++)if(fixedname[g]>=0)ok=put(names[g],one(fixedname[g]));
  for(int a=0;a<(int)fixedh.size() && ok;a++)if(fixedh[a]>=0)ok=put(hm[a],one(fixedh[a]));
  for(int b=0;b<B && ok;b++)for(int t=0;t<(int)crib[b].size();t++)if(crib[b][t]>=0 && !put(obs[pos[b][t]].letter,one(crib[b][t]))){ok=false;break;}
  start=chrono::steady_clock::now();active_timer=true;
  if(ok){Frame s;s.t.resize(B);s.deck.assign(B,vector<int>(n));for(auto &r:s.deck)iota(r.begin(),r.end(),0);dfs(std::move(s));}
  undo(0);double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();active_timer=false;
  cout.precision(17);cout<<"{\"label\":\""<<label<<"\",\"status\":\""<<(stopped?"CAPPED":keys.empty()?"EMPTY":"COMPLETE")<<"\",\"reason\":\""<<reason<<"\",\"nodes\":"<<nodes<<",\"seconds\":"<<elapsed<<",\"events\":"<<events<<",\"canonical_leaves\":"<<keys.size()<<",\"keys\":[";
  for(size_t j=0;j<keys.size();j++){if(j)cout<<',';auto &k=keys[j];cout<<"{\"inverse_naming\":[";for(int g=0;g<n;g++){if(g)cout<<',';cout<<k.inv[g];}cout<<"],\"h\":[";for(int a=0;a<A;a++){if(a)cout<<',';cout<<k.h[a];}cout<<"],\"multiplicity\":"<<k.mult<<'}';}cout<<"]}"<<'\n';cout.flush();
 }
};
int origin_main(){ios::sync_with_stdio(false);cin.tie(nullptr);int blocks;if(!(cin>>blocks))return 1;while(blocks--){int n,A,K,B;cin>>n>>A>>K>>B;vector<int> bank(A);for(auto &v:bank)cin>>v;vector<vector<int>> U(K,vector<int>(n));for(auto &r:U)for(auto &v:r)cin>>v;vector<vector<int>> ct(B);for(auto &r:ct){int len;cin>>len;r.resize(len);for(auto &v:r)cin>>v;}Engine E(n,A,K,B,bank,U,ct);int jobs;cin>>jobs;while(jobs--){string label;double seconds;uint64_t cap;cin>>label>>seconds>>cap;vector<vector<int>> crib(B);for(auto &r:crib){int len;cin>>len;r.resize(len);for(auto &v:r)cin>>v;}int nn,hh;cin>>nn;vector<int> fn(nn);for(auto &v:fn)cin>>v;cin>>hh;vector<int> fh(hh);for(auto &v:fh)cin>>v;E.run(label,seconds,cap,crib,fn,fh);}}return 0;}

// Origin propagation disabled: preserve the1134 chronological walk exactly.
namespace Legacy {
// Opening-crib puzzle naming consumer. Language never prunes.
using namespace std;
constexpr int N=83,B=9;
using Mask=bitset<N>;
struct Node{array<array<uint8_t,N>,B> deck{};array<int,B> pos{};array<int,N> name{};Mask used;};
struct Prepared{bool legal=false,leaf=false;int glyph=-1,body=-1;array<Mask,N> dom;vector<int> sites;};
int n,A,nb,look,act[2][N];vector<vector<int>>ct,crib;vector<array<int,N>>keys;
uint64_t nodes,leaves,hallfails,domainfails,cap;bool capped;string reason;
chrono::steady_clock::time_point began;double seconds;
bool stop(){if(capped)return true;if(chrono::duration<double>(chrono::steady_clock::now()-began).count()>=seconds){capped=true;reason="TIME";return true;}return false;}
void step(array<uint8_t,N>&d,int parity){auto old=d;for(int s=0;s<n;s++)d[s]=old[act[parity][s]];}
int supplied(int b,int t){return t<int(crib[b].size())?crib[b][t]:-1;}
bool advance(Node&x){for(int b=0;b<nb;b++)while(x.pos[b]<int(ct[b].size())){if((x.pos[b]&31)==0&&stop())return false;int g=ct[b][x.pos[b]];if(x.name[g]<0)break;int r=0;while(r<A&&x.deck[b][r]!=x.name[g])r++;if(r==A||(supplied(b,x.pos[b])>=0&&r!=supplied(b,x.pos[b])))return false;step(x.deck[b],r%2);x.pos[b]++;}return true;}
bool augment(int g,const array<Mask,N>&dom,array<int,N>&matched,Mask&seen){for(int s=0;s<n;s++)if(dom[g][s]&&!seen[s]){seen.set(s);if(matched[s]<0||augment(matched[s],dom,matched,seen)){matched[s]=g;return true;}}return false;}
bool hall(const Node&x,const array<Mask,N>&dom){array<int,N>matched;matched.fill(-1);vector<int>gs;for(int g=0;g<n;g++)if(x.name[g]<0)gs.push_back(g);sort(gs.begin(),gs.end(),[&](int g,int h){return dom[g].count()<dom[h].count();});for(int g:gs){if(stop())return false;Mask seen;if(!augment(g,dom,matched,seen))return false;}return true;}
Prepared prepare(Node&x){Prepared p;if(!advance(x))return p;Mask free;for(int s=0;s<n;s++)if(!x.used[s])free.set(s);for(int g=0;g<n;g++){if(x.name[g]<0)p.dom[g]=free;else p.dom[g].set(x.name[g]);}
 if(look){bool changed=true;while(changed){if(stop())return p;changed=false;for(int b=0;b<nb;b++){auto d=x.deck[b];for(int t=x.pos[b];t<int(ct[b].size());t++){if((t&31)==0&&stop())return p;int g=ct[b][t],c=supplied(b,t);Mask bank;int paritymask=0;if(c>=0)bank.set(d[c]);else for(int r=0;r<A;r++)bank.set(d[r]);Mask dd=p.dom[g]&bank;if(dd.none()){domainfails++;return p;}if(dd!=p.dom[g]){p.dom[g]=dd;changed=true;}for(int r=0;r<A;r++)if(dd[d[r]])paritymask|=1<<(r%2);if(paritymask==3)break;step(d,paritymask==1?0:1);}}}
 if(!hall(x,p.dom)){hallfails++;return p;}}
 int bestt=1000000;for(int b=0;b<nb;b++)if(x.pos[b]<int(ct[b].size())&&x.pos[b]<bestt){bestt=x.pos[b];p.body=b;p.glyph=ct[b][x.pos[b]];}
 p.legal=true;if(p.glyph<0){p.leaf=true;return p;}
 int b=p.body,g=p.glyph,c=supplied(b,x.pos[b]);for(int r=0;r<A;r++){int s=x.deck[b][r];if((c<0||r==c)&&!x.used[s]&&p.dom[g][s])p.sites.push_back(s);}if(p.sites.empty())p.legal=false;return p;
}
array<int,N> complete(array<int,N>a){Mask used;for(int g=0;g<n;g++)if(a[g]>=0)used.set(a[g]);int s=0;for(int g=0;g<n;g++)if(a[g]<0){while(used[s])s++;a[g]=s;used.set(s);}return a;}
void dfs(Node x){if(stop())return;if(nodes>=cap){capped=true;reason="NODES";return;}nodes++;auto p=prepare(x);if(!p.legal)return;if(p.leaf){if(keys.size()>=100000){capped=true;reason="KEY_STORAGE";return;}leaves++;keys.push_back(complete(x.name));return;}for(int s:p.sites){Node y=x;y.name[p.glyph]=s;y.used.set(s);dfs(y);if(capped)return;}}
bool apply_prefixes(Node&root){for(int b=0;b<nb;b++){array<uint8_t,N>d{};iota(d.begin(),d.begin()+n,0);for(int t=0;t<int(crib[b].size())&&crib[b][t]>=0;t++){int c=crib[b][t],g=ct[b][t],s=d[c];if(root.name[g]>=0){if(root.name[g]!=s)return false;}else{if(root.used[s])return false;root.name[g]=s;root.used.set(s);}step(d,c%2);}}return true;}
int legacy_main(){try{ios::sync_with_stdio(false);cin.tie(nullptr);int blocks;cin>>blocks;for(int block=0;block<blocks;block++){cin>>n>>A>>nb;if(!cin||n<1||n>N||A<1||A>27||A>n||nb<1||nb>B)throw runtime_error("bad model");for(auto&u:act){Mask seen;for(int s=0;s<n;s++){cin>>u[s];if(u[s]<0||u[s]>=n||seen[u[s]])throw runtime_error("bad action");seen.set(u[s]);}}
 ct.assign(nb,{});for(auto&row:ct){int l;cin>>l;row.resize(l);for(int&g:row){cin>>g;if(g<0||g>=n)throw runtime_error("bad glyph");}}
 int jobs;cin>>jobs;for(int job=0;job<jobs;job++){string label;int fixed;cin>>label>>seconds>>cap>>look>>fixed;crib.assign(nb,{});for(int b=0;b<nb;b++){int l;cin>>l;if(l<0||l>int(ct[b].size()))throw runtime_error("bad crib length");crib[b].resize(l);for(int&c:crib[b]){cin>>c;if(c< -1||c>=A)throw runtime_error("bad crib rank");}}
 Node root;root.name.fill(-1);for(int b=0;b<nb;b++)iota(root.deck[b].begin(),root.deck[b].begin()+n,0);if(fixed){for(int g=0;g<n;g++){int s;cin>>s;if(s<0||s>=n||root.used[s])throw runtime_error("bad fixed naming");root.name[g]=s;root.used.set(s);}}if(!cin)throw runtime_error("truncated input");
 keys.clear();nodes=leaves=hallfails=domainfails=0;capped=false;reason="";began=chrono::steady_clock::now();bool consistent=apply_prefixes(root);if(consistent)dfs(root);double elapsed=chrono::duration<double>(chrono::steady_clock::now()-began).count();
 cout<<setprecision(17)<<"{\"label\":\""<<label<<"\",\"status\":\""<<(capped?"CAPPED":leaves?"COMPLETE":"EMPTY")<<"\",\"reason\":\""<<reason<<"\",\"nodes\":"<<nodes<<",\"canonical_leaves\":"<<leaves<<",\"hall_failures\":"<<hallfails<<",\"domain_failures\":"<<domainfails<<",\"seconds\":"<<elapsed<<",\"keys\":[";
 for(size_t k=0;k<keys.size();k++){if(k)cout<<',';cout<<"{\"inverse_naming\":[";for(int g=0;g<n;g++){if(g)cout<<',';cout<<keys[k][g];}cout<<"]}";}cout<<"]}\n"<<flush;
 }}if(!cin)throw runtime_error("bad stream");}catch(const exception&e){cerr<<e.what()<<'\n';return 2;}return 0;}
}
int main(){ios::sync_with_stdio(false);cin.tie(nullptr);int mode;if(!(cin>>mode))return 1;return mode?origin_main():Legacy::legacy_main();}
