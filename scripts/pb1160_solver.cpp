// Exact finite puzzle solver. Bank-free sites are raw glyph minus active dial.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <queue>
#include <set>
#include <sys/resource.h>
#include <vector>
using namespace std;using U=unsigned __int128;using W=uint64_t;
int n,A,P,opening,mode,rung,injective,gauge,N; double cap; long long nodes,rounds;bool timed=false;chrono::steady_clock::time_point start;
struct Cell{int z,prev1,prev2,fixedp;};vector<Cell> cells;vector<vector<int>> body;
U full;W afull,pfull;vector<int> rankorder;vector<double> freq;
int pop(U x){return __builtin_popcountll((W)x)+__builtin_popcountll((W)(x>>64));}int first(U x){return (W)x?__builtin_ctzll((W)x):64+__builtin_ctzll((W)(x>>64));}
U bit(int x){return U(1)<<x;}W wb(int x){return W(1)<<x;}int mod(int x){x%=n;return x<0?x+n:x;}
U rot(U x,int s){s%=n;return s?((x<<s)|(x>>(n-s)))&full:x;}
U neg(U x){U out=0;while(x){int j=first(x);x&=x-1;out|=bit(j? n-j:0);}return out;}
U refl(U x,int z){return rot(neg(x),z);}int one(U x){return x && !(x&(x-1));}
bool stop(){if(timed)return true;if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){timed=true;return true;}struct rusage r;getrusage(RUSAGE_SELF,&r);if(r.ru_maxrss>6LL*1024*1024*1024){timed=true;return true;}return false;}
int phase(int x,int y){return (mode==1?x+2*y:x^y)%P;}
struct State{vector<U>B,K;vector<W>a,p;};State answer;
bool matching(const vector<U>&d){vector<int> owner(n,-1);function<bool(int,vector<int>&)>visit=[&](int a,vector<int>&seen){U m=d[a];while(m){int x=first(m);m&=m-1;if(seen[x])continue;seen[x]=1;if(owner[x]<0||visit(owner[x],seen)){owner[x]=a;return true;}}return false;};for(int a=0;a<(int)d.size();a++){vector<int>v(n);if(!visit(a,v))return false;}return true;}
// Exact modular graph elimination for already named equal-letter cells.
bool graph(State&s,bool&changed){int V=A+P;vector<vector<pair<int,int>>>adj(V);for(int i=0;i<N;i++)if(one(s.a[i])&&one(s.p[i])){int a=first(s.a[i]),p=first(s.p[i]);adj[a].push_back({A+p,-cells[i].z});adj[A+p].push_back({a,cells[i].z});}vector<int>seen(V),off(V);for(int root=0;root<V;root++){if(seen[root]||adj[root].empty())continue;vector<int>q{root};seen[root]=1;off[root]=0;U domain=full;for(size_t k=0;k<q.size();k++){int u=q[k];U dom=u<A?s.B[u]:neg(s.K[u-A]);domain &=rot(dom,mod(-off[u]));for(auto [v,d]:adj[u]){int want=mod(off[u]+d);if(seen[v]){if(off[v]!=want)return false;}else{seen[v]=1;off[v]=want;q.push_back(v);}}}if(!domain)return false;for(int u:q){U want=rot(domain,off[u]);if(u>=A)want=neg(want);U&v=u<A?s.B[u]:s.K[u-A];U old=v;v&=want;if(!v)return false;changed|=old!=v;}}return true;}
bool propagate(State&s){bool changed=true;int it=0;while(changed){if((++rounds%32)==0&&stop())return false;changed=false;it++;
 auto cut=[&](auto&v,auto m){auto old=v;v&=m;changed|=v!=old;return v!=0;};
 U taken=0;for(U d:s.B)if(one(d)){if(injective&&(taken&d))return false;taken|=d;}if(injective)for(U&d:s.B)if(!one(d)&&!cut(d,full^taken))return false;
 if(!graph(s,changed))return false;
 vector<U>nk(P);for(int p=0;p<P;p++)nk[p]=neg(s.K[p]);
 for(int i=0;i<N;i++)if(cells[i].fixedp<0){int i1=cells[i].prev1,i2=cells[i].prev2;W x=s.a[i1],y=s.a[i2],sx=0,sy=0,sp=0;while(x){int a=__builtin_ctzll(x);x&=x-1;W yy=y;while(yy){int b=__builtin_ctzll(yy);yy&=yy-1;W v=wb(phase(a,b));if(s.p[i]&v){sx|=wb(a);sy|=wb(b);sp|=v;}}}if(!cut(s.a[i1],sx)||!cut(s.a[i2],sy)||!cut(s.p[i],sp))return false;}
 // Equal recovered sites force equal named ranks; different sites are injective.
 vector<W>siteRanks(n,afull);U forced=0;
 for(int i=0;i<N;i++)if(one(s.p[i])){int p=first(s.p[i]);if(one(s.K[p])){int x=mod(cells[i].z-first(s.K[p]));forced|=bit(x);siteRanks[x]&=s.a[i];if(injective&&!siteRanks[x])return false;}}
 if(injective&&pop(forced)>A)return false;
 if(injective){U f=forced;while(f){int x=first(f);f&=f-1;W names=0;for(int a=0;a<A;a++)if((s.B[a]&bit(x))&&(siteRanks[x]&wb(a)))names|=wb(a);if(!names)return false;siteRanks[x]&=names;if(one(names)){int a=first(names);if(!cut(s.B[a],bit(x)))return false;}}if(pop(forced)==A)for(U&v:s.B)if(!cut(v,forced))return false;}
 for(int i=0;i<N;i++){
  int z=cells[i].z;W aa=s.a[i],pp=s.p[i],sa=0,sp=0;U unionSites=0;
  while(pp){int p=__builtin_ctzll(pp);pp&=pp-1;U sites=rot(nk[p],z);unionSites|=sites;W a=aa;while(a){int j=__builtin_ctzll(a);a&=a-1;if(s.B[j]&sites){sa|=wb(j);sp|=wb(p);}}}
  if(!cut(s.a[i],sa)||!cut(s.p[i],sp))return false;
  if(one(s.a[i])){int a=first(s.a[i]);if(!cut(s.B[a],unionSites))return false;}
  if(one(s.p[i])){int p=first(s.p[i]);U allowed=0;W a=s.a[i];while(a){int j=__builtin_ctzll(a);a&=a-1;allowed|=s.B[j];}if(!cut(s.K[p],refl(allowed,z)))return false;if(one(s.K[p])){int x=mod(z-first(s.K[p]));if(injective&&!cut(s.a[i],siteRanks[x]))return false;}}
 }
 if(injective&&!matching(s.B))return false;
 // A known phase emits at most A raw glyphs, independent of the bank and naming.
 for(int p=0;p<P;p++){U glyphs=0;for(int i=0;i<N;i++)if(s.p[i]==wb(p))glyphs|=bit(cells[i].z);if(pop(glyphs)>A)return false;}
 }return true;}
bool dfs(State s,int depth=0){nodes++;if((nodes%64)==0&&stop())return false;if(!propagate(s))return false;
 int typ=-1,idx=-1,best=10000;auto consider=[&](int t,int i,int size,int penalty){if(size>1&&size+penalty<best){best=size+penalty;typ=t;idx=i;}};
 for(int a:rankorder)consider(0,a,pop(s.B[a]),0);for(int p=0;p<P;p++)consider(1,p,pop(s.K[p]),1);
 // Branching named ranks is useful when all site variables are still free.
 for(int i=0;i<N;i++)consider(2,i,pop(s.a[i]),8);
 if(typ<0){for(int i=0;i<N;i++)if(!one(s.a[i]))return false;answer=s;return true;}
 U domain=typ==0?s.B[idx]:typ==1?s.K[idx]:U(s.a[idx]);vector<int> vals;while(domain){int v=first(domain);domain&=domain-1;vals.push_back(v);}
 if(typ==2)stable_sort(vals.begin(),vals.end(),[](int a,int b){return freq[a]>freq[b];});
 if(typ==0){vector<double>counts(n);double total=0,fs=0;for(double f:freq)fs+=f;for(int i=0;i<N;i++)if(one(s.p[i])&&one(s.K[first(s.p[i])])){counts[mod(cells[i].z-first(s.K[first(s.p[i])]))]++;total++;}double target=total*freq[idx]/fs;stable_sort(vals.begin(),vals.end(),[&](int x,int y){return abs(counts[x]-target)<abs(counts[y]-target);});}
 for(int v:vals){State next=s;if(typ==0)next.B[idx]=bit(v);else if(typ==1)next.K[idx]=bit(v);else next.a[idx]=wb(v);if(dfs(move(next),depth+1))return true;if(timed)return false;}return false;}
// Opening-only support elimination. A selected dial translates one glyph set;
// their union must fit in the A-site bank. R2's common translation is gauged.
vector<U>cols;vector<vector<U>> shifts;long long support_nodes=0,support_leaves=0;
bool supportdfs(U sites,vector<int>k,State base,int depth){support_nodes++;if((support_nodes%32)==0&&stop())return false;
 int choose=-1;vector<pair<int,int>> candidates;int best=10000;for(int p=0;p<P;p++)if(k[p]<0&&cols[p]){vector<pair<int,int>>cand;for(int v=0;v<n;v++){int size=pop(sites|shifts[p][v]);if(size<=A)cand.push_back({size,v});}if(cand.empty())return false;if((int)cand.size()<best){best=cand.size();choose=p;candidates=move(cand);}}
 if(choose<0){support_leaves++;for(int p=0;p<P;p++)if(k[p]>=0)base.K[p]=bit(k[p]);for(U&b:base.B)if(pop(sites)==A)b&=sites;return dfs(move(base));}
 sort(candidates.begin(),candidates.end());for(auto [size,v]:candidates){k[choose]=v;if(supportdfs(sites|shifts[choose][v],k,base,depth+1))return true;if(timed)return false;}return false;}
int main(){ios::sync_with_stdio(false);cin.tie(nullptr);int queries;cin>>queries;for(int qq=0;qq<queries;qq++){
 int nb,support;cin>>n>>A>>P>>opening>>mode>>rung>>injective>>gauge>>cap>>nb>>support;full=(bit(n)-1);afull=wb(A)-1;pfull=wb(P)-1;State s;s.B.assign(A,full);s.K.assign(P,full);vector<int>publicbank(A);for(int&a:publicbank)cin>>a;if(rung==1){U sites=0;for(int a:publicbank)sites|=bit(a);s.B.assign(A,sites);}if(rung==0)for(int a=0;a<A;a++)s.B[a]=bit(publicbank[a]);if(gauge&&rung==2)s.B[0]=1;
 int nd;cin>>nd;for(int i=0;i<nd;i++){int p,k;cin>>p>>k;s.K[p]=bit(k);}int nfixB;cin>>nfixB;for(int i=0;i<nfixB;i++){int a,x;cin>>a>>x;s.B[a]=bit(x);}freq.assign(A,0);rankorder.resize(A);iota(rankorder.begin(),rankorder.end(),0);for(double&v:freq)cin>>v;stable_sort(rankorder.begin(),rankorder.end(),[](int a,int b){return freq[a]>freq[b];});
 cells.clear();body.clear();for(int b=0;b<nb;b++){int len;cin>>len;vector<int>row;for(int t=0;t<len;t++){int z,crib;cin>>z>>crib;int id=cells.size();row.push_back(id);cells.push_back({z,t>=opening+2?id-1:-1,t>=opening+2?id-2:-1,t<opening?t%P:t<opening+2?0:-1});s.a.push_back(crib<0?afull:wb(crib));s.p.push_back(cells.back().fixedp<0?pfull:wb(cells.back().fixedp));}body.push_back(row);}N=cells.size();nodes=rounds=support_nodes=support_leaves=0;timed=false;start=chrono::steady_clock::now();bool ok;
 if(support&&rung==2&&nd==0&&nfixB==0){
  cols.assign(P,0);for(auto row:body)for(int t=0;t<(int)row.size()&&t<opening;t++)cols[t%P]|=bit(cells[row[t]].z);
  shifts.assign(P,vector<U>(n));int anchor=-1;for(int p=0;p<P;p++){for(int k=0;k<n;k++)shifts[p][k]=rot(cols[p],mod(-k));if(cols[p]&&(anchor<0||pop(cols[p])>pop(cols[anchor])))anchor=p;}
  // Support gauge differs from B[0]=0. Disable the latter, complete a legal
  // raw key, then canonicalize it in the Python verifier.
  s.B.assign(A,full);vector<int>k(P,-1);if(anchor>=0){k[anchor]=0;ok=supportdfs(cols[anchor],k,s,1);}else ok=dfs(s);
 }else ok=dfs(s);
 double seconds=chrono::duration<double>(chrono::steady_clock::now()-start).count();struct rusage ru;getrusage(RUSAGE_SELF,&ru);
 cout<<"{\"status\":\""<<(ok?"SAT":timed?"CAPPED":"UNSAT")<<"\",\"seconds\":"<<seconds<<",\"nodes\":"<<nodes<<",\"rounds\":"<<rounds<<",\"support_nodes\":"<<support_nodes<<",\"support_leaves\":"<<support_leaves<<",\"peak_rss_bytes\":"<<ru.ru_maxrss;
 if(ok){cout<<",\"key\":{\"bank\":[";for(int a=0;a<A;a++){if(a)cout<<',';cout<<first(answer.B[a]);}cout<<"],\"dials\":[";for(int p=0;p<P;p++){if(p)cout<<',';cout<<first(answer.K[p]);}cout<<"]},\"plaintext\":[";for(int b=0;b<nb;b++){if(b)cout<<',';cout<<'[';for(int t=0;t<(int)body[b].size();t++){if(t)cout<<',';cout<<first(answer.a[body[b][t]]);}cout<<']';}cout<<']';}cout<<"}\n"<<flush;
 }}
