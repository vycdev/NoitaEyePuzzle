// Synthetic-only composed permutation CSP. D=id is the only slot gauge.
// F_b=T_b Q = Q U_b, where U_b is identity or one ROW transposition.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <deque>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>
#ifdef _WIN32
#include <windows.h>
#endif
using namespace std;
double awake(){
#ifdef _WIN32
 ULONGLONG t;if(!QueryUnbiasedInterruptTime(&t))throw runtime_error("awake clock");return t/1e7;
#else
 return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();
#endif
}
struct Wake{Wake(){
#ifdef _WIN32
 if(!SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED))throw runtime_error("wake request");
#endif
}~Wake(){
#ifdef _WIN32
 SetThreadExecutionState(ES_CONTINUOUS);
#endif
}};
struct Mask{uint64_t lo=0,hi=0;bool operator==(Mask b)const{return lo==b.lo&&hi==b.hi;}bool operator!=(Mask b)const{return !(*this==b);}Mask operator&(Mask b)const{return {lo&b.lo,hi&b.hi};}Mask operator|(Mask b)const{return {lo|b.lo,hi|b.hi};}Mask operator~()const{return {~lo,~hi};}bool any()const{return lo||hi;}int count()const{return __builtin_popcountll(lo)+__builtin_popcountll(hi);}int first()const{return lo?__builtin_ctzll(lo):64+__builtin_ctzll(hi);}bool has(int x)const{return x<64?(lo>>x)&1:(hi>>(x-64))&1;}void add(int x){if(x<64)lo|=1ULL<<x;else hi|=1ULL<<(x-64);}};
Mask bit(int x){Mask m;m.add(x);return m;}
struct DSU{vector<int>p;int add(){int x=p.size();p.push_back(x);return x;}int find(int x){return p[x]==x?x:p[x]=find(p[x]);}void join(int x,int y){x=find(x);y=find(y);if(x!=y)p[y]=x;}};
struct Input{int n,a,m;vector<vector<int>>ct,known;};
Input read_input(string path){ifstream f(path);Input p;if(!(f>>p.n>>p.a>>p.m))throw runtime_error("header");if(p.n<2||p.n>83||p.a<1||2*p.a>p.n||p.m<1||p.m>20)throw runtime_error("bounds");for(int i=0;i<p.m;i++){int l,k;f>>l>>k;if(k<0||k>l||l>1000)throw runtime_error("length");vector<int>c(l),s(k);for(int&x:c){f>>x;if(x<0||x>=p.n)throw runtime_error("card");}for(int&x:s){f>>x;if(x<0||x>=p.a)throw runtime_error("letter");}p.ct.push_back(c);p.known.push_back(s);}if(!f)throw runtime_error("truncated");return p;}
struct Element{int table,x,y;};
struct Constraint{int kind,id;vector<int>scope;};
struct Change{int v;Mask old;uint64_t reason;};
struct Literal{int v,x;bool equal;};
struct Solver{
 Input p;int n,a;double start,deadline;Mask full;bool initial_ok=true,expired=false,restarting=false;
 vector<Mask>d;vector<uint64_t>reason;uint64_t cause=0,failreason=0;
 vector<vector<int>>watch,tables,groups;vector<Constraint>cs;vector<Element>els;vector<pair<int,int>>nes;
 vector<char>queued;deque<int>work;vector<Change>trail;vector<int>reads,keyvars,kind;
 vector<vector<Literal>>learned;vector<Literal>decisions;vector<double>activity;
 vector<vector<int>>words;map<vector<int>,int>wordid;vector<int>powerids;vector<pair<vector<int>,int>>conditional;
 vector<vector<int>>groupmatch;vector<pair<int,int>>modes;vector<int>modevar;
 long long orbit_calls=0,orbit_prunes=0,isomorph_runs=0,isomorph_failures=0;
 long long nodes=0,calls=0,changes=0,conflicts=0,matching_calls=0,matching_removed=0,nogood_units=0,learned_literals=0,restarts=0,leaves=0,invalid_leaves=0,word_edges=0,power_equalities=0;
 int maxdepth=0,oracle_mask=0;long long restart_at=64;vector<int>foundQ,foundR;vector<pair<int,int>>foundT;vector<vector<int>>foundText;
 mt19937 rng{20261026};
 int var(Mask m,int k=0){int z=d.size();d.push_back(m);kind.push_back(k);return z;}
 int table(vector<int>w){int t=tables.size();vector<int>vs;for(int i=0;i<n;i++)vs.push_back(var(full,1));tables.push_back(vs);words.push_back(w);wordid[w]=t;groups.push_back(vs);return t;}
 int compose(vector<int>w){if(wordid.count(w))return wordid[w];vector<int>prefix(w.begin(),w.end()-1);int left=compose(prefix),right=wordid[{w.back()}],t=table(w);for(int i=0;i<n;i++){els.push_back({right,tables[left][i],tables[t][i]});word_edges++;}return t;}
 void add(int kind0,int id,vector<int>scope){sort(scope.begin(),scope.end());scope.erase(unique(scope.begin(),scope.end()),scope.end());int c=cs.size();cs.push_back({kind0,id,scope});for(int v:scope)watch[v].push_back(c);}
 Solver(Input pp,double seconds,string oracle):p(pp),n(pp.n),a(pp.a){
  start=awake();deadline=start+seconds;for(int i=0;i<n;i++)full.add(i);
  // For a fixed known word, its output sequence is transformed between
  // starting decks by one label permutation. Equality patterns must agree.
  map<vector<int>,vector<int>>patterns;
  for(int msg=0;msg<p.m;msg++)for(int len=2;len<=32;len++)for(int at=0;at+len<=(int)p.known[msg].size();at++){
   vector<int>w(p.known[msg].begin()+at,p.known[msg].begin()+at+len),pattern;map<int,int>rename;
   for(int j=0;j<len;j++){int c=p.ct[msg][at+j];if(!rename.count(c))rename[c]=rename.size();pattern.push_back(rename[c]);}
   if(patterns.count(w)){isomorph_runs++;if(patterns[w]!=pattern){initial_ok=false;isomorph_failures++;}}else patterns[w]=pattern;
  }
  table({});for(int b=0;b<a;b++)table({b});
  // Select repeated words without answers: longest first, bounded table bank.
  map<vector<int>,int>counts;for(auto&s:p.known)for(int len=2;len<=12;len++)for(int i=0;i+len<=(int)s.size();i++)counts[vector<int>(s.begin()+i,s.begin()+i+len)]++;
  vector<pair<long long,vector<int>>>rank;for(auto&[w,c]:counts)if(c>=2)rank.push_back({(long long)(c-1)*(w.size()-1),w});sort(rank.rbegin(),rank.rend());
  for(auto&[score,w]:rank){if(tables.size()>size_t(a+1+40))break;compose(w);}
  // Powers of Q are permutation variables. A word is Q^length only after
  // EVERY involved letter is proved inactive. Never assume the planted prior.
  vector<int>powers(13,-1);powers[1]=0;for(int len=2;len<=12;len++){int t=table(vector<int>(len,-2));powers[len]=t;for(int i=0;i<n;i++)els.push_back({0,tables[powers[len-1]][i],tables[t][i]});}
  powerids=powers;
  for(int t=a+1;t<(int)tables.size()-11;t++)conditional.push_back({words[t],powers[words[t].size()]});
  DSU u;vector<pair<int,int>>fixed;vector<tuple<int,int,int>>edges;vector<int>roots(n),rr(a);for(int c=0;c<n;c++){roots[c]=u.add();fixed.push_back({roots[c],c});}for(int&v:rr)v=u.add();
  vector<int>parent(1,-1),letter(1,-1);map<pair<int,int>,int>children,pos;for(int c=0;c<n;c++)pos[{0,c}]=roots[c];
  auto position=[&](int node,int c){vector<int>stack;int at=node;while(!pos.count({at,c})){stack.push_back(at);at=parent[at];}int v=pos[{at,c}];for(auto it=stack.rbegin();it!=stack.rend();++it){int w=u.add();edges.emplace_back(letter[*it],v,w);pos[{*it,c}]=w;v=w;}return v;};
  for(int m=0;m<p.m;m++){int node=0;for(int t=0;t<(int)p.known[m].size();t++){int b=p.known[m][t];u.join(rr[b],position(node,p.ct[m][t]));auto k=make_pair(node,b);if(!children.count(k)){children[k]=parent.size();parent.push_back(node);letter.push_back(b);}node=children[k];}}
  map<int,int>compact;auto cv=[&](int v){v=u.find(v);if(!compact.count(v))compact[v]=var(full,2);return compact[v];};for(int v=0;v<(int)u.p.size();v++)cv(v);for(int v:rr)reads.push_back(cv(v));for(auto[v,x]:fixed){int z=cv(v);d[z]=d[z]&bit(x);if(!d[z].any())initial_ok=false;}
  for(auto[b,x,y]:edges)els.push_back({b+1,cv(x),cv(y)});
  // Every existing path segment whose word has a composed table receives a
  // redundant direct edge. Equal words share ONE full permutation table.
  for(auto[k,v]:pos){int node=k.first,c=k.second,at=node;vector<int>w;for(int len=1;len<=12&&at;len++){w.insert(w.begin(),letter[at]);at=parent[at];if(len>=2&&wordid.count(w)&&pos.count({at,c})){els.push_back({wordid[w],cv(pos[{at,c}]),cv(v)});word_edges++;}}}
  groups.push_back(reads);vector<vector<int>>ng(parent.size());for(auto[k,v]:pos)ng[k.first].push_back(cv(v));for(auto&g:ng)if(g.size()>1)groups.push_back(g);
  for(int b=0;b<a;b++){int v=var(full),w=var(full);els.push_back({0,reads[b],v});els.push_back({b+1,reads[b],w});for(int r:reads){nes.push_back({v,r});nes.push_back({w,r});}modevar.push_back(var(bit(0)|bit(1),3));}
  keyvars=tables[0];keyvars.insert(keyvars.end(),reads.begin(),reads.end());for(int b=1;b<=a;b++)keyvars.insert(keyvars.end(),tables[b].begin(),tables[b].end());
  watch.resize(d.size());reason.resize(d.size());activity.resize(d.size());
  for(int i=0;i<(int)els.size();i++){auto e=els[i];auto scope=tables[e.table];scope.push_back(e.x);scope.push_back(e.y);add(0,i,scope);}
  for(int i=0;i<(int)groups.size();i++)add(1,i,groups[i]);
  for(int b=0;b<a;b++){auto scope=tables[0];scope.insert(scope.end(),tables[b+1].begin(),tables[b+1].end());scope.push_back(modevar[b]);add(2,b,scope);}
  for(int i=0;i<(int)nes.size();i++)add(3,i,{nes[i].first,nes[i].second});
  for(int i=0;i<(int)conditional.size();i++){auto[w,pow]=conditional[i];auto scope=tables[wordid[w]];scope.insert(scope.end(),tables[pow].begin(),tables[pow].end());for(int b:w)scope.push_back(modevar[b]);add(4,i,scope);}
  {vector<int>scope;for(int t:powerids)if(t>=0)scope.insert(scope.end(),tables[t].begin(),tables[t].end());add(5,0,scope);}
  queued.resize(cs.size());groupmatch.resize(groups.size(),vector<int>(n,-1));
  if(!oracle.empty()){ifstream f(oracle);f>>oracle_mask;vector<int>q(n),r(a);vector<pair<int,int>>ts(a);for(int&x:q)f>>x;for(int&x:r)f>>x;for(auto&[x,y]:ts)f>>x>>y;if(!f)throw runtime_error("oracle");if(oracle_mask&1)for(int i=0;i<n;i++)d[tables[0][i]]=d[tables[0][i]]&bit(q[i]);if(oracle_mask&2)for(int b=0;b<a;b++)d[reads[b]]=d[reads[b]]&bit(r[b]);if(oracle_mask&4)for(int b=0;b<a;b++)for(int i=0;i<n;i++){auto[x,y]=ts[b];int z=q[i];if(z==x)z=y;else if(z==y)z=x;d[tables[b+1][i]]=bit(z);}}
  for(auto m:d)if(!m.any())initial_ok=false;for(int i=0;i<(int)cs.size();i++)schedule(i);
 }
 void schedule(int c){if(!queued[c]){queued[c]=1;work.push_back(c);}}
 bool narrow(int v,Mask keep){Mask next=d[v]&keep;if(next==d[v])return true;if(!next.any()){failreason=cause|reason[v];return false;}trail.push_back({v,d[v],reason[v]});d[v]=next;reason[v]|=cause;changes++;for(int c:watch[v])schedule(c);return true;}
 bool equal(int x,int y){Mask m=d[x]&d[y];return narrow(x,m)&&narrow(y,m);}
 bool element(int id){auto e=els[id];auto&t=tables[e.table];Mask sx,sy,rem=d[e.x];while(rem.any()){int i=rem.first();rem=rem&~bit(i);Mask s=d[t[i]]&d[e.y];if(s.any()){sx.add(i);sy=sy|s;}}if(!narrow(e.x,sx)||!narrow(e.y,sy))return false;if(d[e.x].count()==1)return narrow(t[d[e.x].first()],d[e.y]);if(d[e.y].count()==1)for(int i=0;i<n;i++)if(!d[e.x].has(i)&&!narrow(t[i],~d[e.y]))return false;return true;}
 bool distinct(int id){auto&g=groups[id];Mask singles;int total=0;for(int v:g){total+=d[v].count();if(d[v].count()==1){if((singles&d[v]).any()){failreason=cause;return false;}singles=singles|d[v];}}for(int v:g)if(d[v].count()>1&&!narrow(v,~singles))return false;
  if((int)g.size()==n){array<int,83>cnt{},where{};for(int v:g){Mask rem=d[v];while(rem.any()){int x=rem.first();rem=rem&~bit(x);cnt[x]++;where[x]=v;}}for(int x=0;x<n;x++){if(!cnt[x]){failreason=cause;return false;}if(cnt[x]==1&&!narrow(where[x],bit(x)))return false;}}
  // Exact Hall/matching filtering when domains are informative; dummy rows
  // turn rectangular state groups into square permutation matchings.
  if(g.size()<2||total>(int)g.size()*n*3/4)return true;
  matching_calls++;auto&match=groupmatch[id];vector<int>owner(n,-1);auto domain=[&](int row){return row<(int)g.size()?d[g[row]]:full;};
  for(int i=0;i<n;i++)if(match[i]>=0&&domain(i).has(match[i])&&owner[match[i]]<0)owner[match[i]]=i;else match[i]=-1;
  function<bool(int,vector<char>&)>augment=[&](int row,vector<char>&seen){Mask rem=domain(row);while(rem.any()){int v=rem.first();rem=rem&~bit(v);if(seen[v])continue;seen[v]=1;if(owner[v]<0||augment(owner[v],seen)){match[row]=v;owner[v]=row;return true;}}return false;};
  for(int i=0;i<n;i++)if(match[i]<0){vector<char>seen(n);if(!augment(i,seen)){failreason=cause;return false;}}
  vector<vector<int>>adj(2*n);for(int i=0;i<n;i++){Mask rem=domain(i);while(rem.any()){int v=rem.first();rem=rem&~bit(v);if(match[i]==v)adj[n+v].push_back(i);else adj[i].push_back(n+v);}}
  vector<int>idx(2*n,-1),low(2*n),comp(2*n),stack;vector<char>on(2*n);int seq=0,co=0;function<void(int)>visit=[&](int v){idx[v]=low[v]=seq++;stack.push_back(v);on[v]=1;for(int w:adj[v]){if(idx[w]<0){visit(w);low[v]=min(low[v],low[w]);}else if(on[w])low[v]=min(low[v],idx[w]);}if(low[v]==idx[v]){while(true){int w=stack.back();stack.pop_back();on[w]=0;comp[w]=co;if(w==v)break;}co++;}};for(int i=0;i<2*n;i++)if(idx[i]<0)visit(i);
  for(int i=0;i<(int)g.size();i++){Mask keep=bit(match[i]),rem=d[g[i]];while(rem.any()){int v=rem.first();rem=rem&~bit(v);if(comp[i]==comp[n+v])keep.add(v);}matching_removed+=d[g[i]].count()-(d[g[i]]&keep).count();if(!narrow(g[i],keep))return false;}return true;
 }
 bool near_action(int b){auto&q=tables[0];auto&f=tables[b+1];int mv=modevar[b];vector<int>no;for(int i=0;i<n;i++)if(!(d[q[i]]&d[f[i]]).any())no.push_back(i);if(no.size()>2){failreason=cause;return false;}
  vector<Mask>sq(n),sf(n);vector<int>degree(n);int pairs=0;bool identity=no.empty()&&d[mv].has(0);
  if(d[mv].has(1))for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){if((!no.empty()&&no[0]!=i&&no[0]!=j)||(no.size()==2&&no[1]!=i&&no[1]!=j))continue;Mask x=d[f[i]]&d[q[j]],y=d[f[j]]&d[q[i]];if(!x.any()||!y.any())continue;sf[i]=sf[i]|x;sq[j]=sq[j]|x;sf[j]=sf[j]|y;sq[i]=sq[i]|y;degree[i]++;degree[j]++;pairs++;}
  Mask mode;if(identity)mode.add(0);if(pairs)mode.add(1);if(!narrow(mv,mode))return false;
  for(int i=0;i<n;i++){if(identity||pairs>degree[i]){Mask eq=d[q[i]]&d[f[i]];sq[i]=sq[i]|eq;sf[i]=sf[i]|eq;}if(!narrow(q[i],sq[i])||!narrow(f[i],sf[i]))return false;}return true;
 }
 bool power(int id){auto[w,pow]=conditional[id];for(int b:w)if(d[modevar[b]]!=bit(0))return true;int t=wordid[w];for(int i=0;i<n;i++){if(d[tables[t][i]]!=d[tables[pow][i]])power_equalities++;if(!equal(tables[t][i],tables[pow][i]))return false;}return true;}
 bool orbit(){orbit_calls++;for(int i=0;i<n;i++){
  int period=0;for(int k=1;k<=12;k++)if(d[tables[powerids[k]][i]]==bit(i))period=gcd(period,k);
  if(period)for(int k=period;k<=12;k+=period){int v=tables[powerids[k]][i];if(d[v]!=bit(i))orbit_prunes++;if(!narrow(v,bit(i)))return false;}
  if(d[tables[0][i]].count()==1){int j=d[tables[0][i]].first();for(int k=1;k<=12;k++){
   int x=tables[powerids[k]][i],y=tables[powerids[k]][j];
   if(d[x]==bit(i)&&!narrow(y,bit(j)))return false;if(!d[x].has(i)&&!narrow(y,~bit(j)))return false;
   if(d[y]==bit(j)&&!narrow(x,bit(i)))return false;if(!d[y].has(j)&&!narrow(x,~bit(i)))return false;
  }}
 }return true;}
 int truth(Literal l){if(!d[l.v].has(l.x))return l.equal?-1:1;if(d[l.v].count()==1)return l.equal?1:-1;return 0;}
 bool clauses(){for(auto&cl:learned){int undec=0;Literal last{};bool inactive=false;uint64_t deps=0;for(auto l:cl){int t=truth(l);if(t<0){inactive=true;break;}if(!t){undec++;last=l;}else deps|=reason[l.v];}if(inactive)continue;if(!undec){failreason=deps;return false;}if(undec==1){cause=deps;nogood_units++;if(!narrow(last.v,last.equal?~bit(last.x):bit(last.x)))return false;}}return true;}
 void learn(){conflicts++;vector<Literal>cl;for(int i=0;i<(int)decisions.size();i++)if(failreason&(1ULL<<(i%64)))cl.push_back(decisions[i]);if(cl.empty()&&!decisions.empty()){ // Root-derived conflict really is unconditional.
   learned.push_back({});return;
  }for(auto l:cl)activity[l.v]+=1.;learned_literals+=cl.size();learned.push_back(std::move(cl));if(learned.size()>4096)learned.erase(learned.begin(),learned.begin()+1024);}
 bool propagate(){if(!initial_ok){failreason=0;return false;}while(true){if(!clauses())return false;while(!work.empty()){if((calls++&1023)==0&&awake()>=deadline){expired=true;return false;}int k=work.front();work.pop_front();queued[k]=0;auto&c=cs[k];cause=0;for(int v:c.scope)cause|=reason[v];bool ok=true;if(c.kind==0)ok=element(c.id);else if(c.kind==1)ok=distinct(c.id);else if(c.kind==2)ok=near_action(c.id);else if(c.kind==4)ok=power(c.id);else if(c.kind==5)ok=orbit();else{auto[x,y]=nes[c.id];if(x==y){failreason=cause;ok=false;}if(ok&&d[x].count()==1)ok=narrow(y,~d[x]);if(ok&&d[y].count()==1)ok=narrow(x,~d[y]);}if(!ok)return false;}long long old=changes;if(!clauses())return false;if(changes==old)return true;}}
 void undo(size_t mark){while(trail.size()>mark){auto z=trail.back();trail.pop_back();d[z.v]=z.old;reason[z.v]=z.reason;}work.clear();fill(queued.begin(),queued.end(),0);}
 bool leaf(){leaves++;vector<int>q(n),r(a);vector<pair<int,int>>ts(a,{-1,-1});for(int i=0;i<n;i++)q[i]=d[tables[0][i]].first();for(int b=0;b<a;b++){r[b]=d[reads[b]].first();for(int i=0;i<n;i++)if(d[tables[b+1][i]].first()!=q[i]){ts[b]=minmax(q[i],d[tables[b+1][i]].first());break;}}
  vector<vector<int>>text;for(int m=0;m<p.m;m++){vector<int>pos(n);iota(pos.begin(),pos.end(),0);vector<int>s;for(int t=0;t<(int)p.ct[m].size();t++){int at=pos[p.ct[m][t]],b=-1;for(int j=0;j<a;j++)if(r[j]==at){b=j;break;}if(b<0||(t<(int)p.known[m].size()&&b!=p.known[m][t])){invalid_leaves++;failreason=0;for(auto z:reason)failreason|=z;return false;}s.push_back(b);auto[x,y]=ts[b];for(int&v:pos){v=q[v];if(v==x)v=y;else if(v==y)v=x;}}text.push_back(s);}foundQ=q;foundR=r;foundT=ts;foundText=text;return true;
 }
 bool search(int depth=0){nodes++;maxdepth=max(maxdepth,depth);if(awake()>=deadline){expired=true;return false;}if(!propagate()){if(!expired)learn();return false;}if(conflicts>=restart_at){restarting=true;return false;}
  int best=-1;double score=-1;bool complete=true;for(int v:keyvars)if(d[v].count()>1){complete=false;break;}if(complete){if(leaf())return true;learn();return false;}
  // Branch on constrained state-label correspondences as well as key cells.
  for(int v=0;v<(int)d.size();v++){int count=d[v].count();if(count<2||watch[v].empty())continue;double s=(1.+activity[v]+.03*watch[v].size())/((count-1.)*(count-1.));if(kind[v]==3)s*=.12;if(s>score){score=s;best=v;}}
  if(best<0)throw runtime_error("missing branch");int value=d[best].first();if(kind[best]!=3&&restarts%3&&d[best].count()>2){int skip=rng()%d[best].count();Mask rem=d[best];while(skip--){int x=rem.first();rem=rem&~bit(x);}value=rem.first();}
  size_t mark=trail.size();for(bool eq:{true,false}){decisions.push_back({best,value,eq});cause=1ULL<<(depth%64);if(narrow(best,eq?bit(value):~bit(value))){if(search(depth+1))return true;}else learn();decisions.pop_back();undo(mark);if(expired||restarting)return false;}return false;
 }
 bool solve(){while(true){bool sat=search();if(sat)return true;if(!restarting)return false;undo(0);restarting=false;restarts++;restart_at=conflicts+64*(1+(restarts%8));for(auto&x:activity)x*=.95;for(int i=0;i<(int)cs.size();i++)schedule(i);}}
 void output(string path,bool sat){ofstream o(path);if(!o)throw runtime_error("output");o.precision(12);o<<"{\"status\":\""<<(sat?"SAT":expired?"UNKNOWN":"UNSAT")<<"\",\"awake_seconds\":"<<awake()-start<<",\"isomorph_runs\":"<<isomorph_runs<<",\"isomorph_failures\":"<<isomorph_failures<<",\"orbit_calls\":"<<orbit_calls<<",\"orbit_prunes\":"<<orbit_prunes<<",\"nodes\":"<<nodes<<",\"propagator_calls\":"<<calls<<",\"domain_changes\":"<<changes<<",\"conflicts\":"<<conflicts<<",\"restarts\":"<<restarts<<",\"nogoods\":"<<learned.size()<<",\"learned_literals\":"<<learned_literals<<",\"nogood_units\":"<<nogood_units<<",\"matching_calls\":"<<matching_calls<<",\"matching_removed\":"<<matching_removed<<",\"power_equalities\":"<<power_equalities<<",\"composed_path_edges\":"<<word_edges<<",\"permutation_tables\":"<<tables.size()<<",\"leaf_keys\":"<<leaves<<",\"invalid_full_decodes\":"<<invalid_leaves<<",\"max_depth\":"<<maxdepth<<",\"variables\":"<<d.size()<<",\"constraints\":"<<cs.size()<<",\"oracle_mask\":"<<oracle_mask;
  auto arr=[&](auto&v){o<<'[';bool first=true;for(auto x:v){if(!first)o<<',';first=false;o<<x;}o<<']';};if(sat){vector<int>s(n);for(int i=0;i<n;i++)s[foundQ[i]]=i;o<<",\"key\":{\"S\":";arr(s);o<<",\"read\":";arr(foundR);o<<",\"transpositions\":[";for(int b=0;b<a;b++){if(b)o<<',';o<<'['<<foundT[b].first<<','<<foundT[b].second<<']';}o<<"]},\"plaintext\":[";for(int m=0;m<p.m;m++){if(m)o<<',';arr(foundText[m]);}o<<']';}o<<"}\n";
 }
};
int main(int argc,char**argv){try{if(argc<4)throw runtime_error("packet output seconds [oracle]");Wake wake;Solver s(read_input(argv[1]),stod(argv[3]),argc>4?argv[4]:"");bool sat=s.solve();s.output(argv[2],sat);cout<<(sat?"SAT":s.expired?"UNKNOWN":"UNSAT")<<" "<<awake()-s.start<<" seconds, "<<s.nodes<<" nodes\n";return 0;}catch(const exception&e){cerr<<e.what()<<'\n';return 2;}}
