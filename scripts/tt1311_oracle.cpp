// Exact public puzzle copy closure, with removable-equality proof supports.
// A support is a sufficient conjunction, never an estimated edit location.
#include <vector>
#include <array>
#include <numeric>
#include <algorithm>
#include <bitset>
#include <sstream>
#include <string>
#include <map>
#include <set>
using B=std::bitset<4096>;
struct DSU{
 std::vector<int> p,sz;std::vector<B> why;
 DSU(int n):p(n),sz(n,1),why(n){std::iota(p.begin(),p.end(),0);}
 int root(int x)const{while(x!=p[x])x=p[x];return x;}
 B path(int x)const{B b;while(x!=p[x]){b|=why[x];x=p[x];}return b;}
 B proof(int a,int b)const{return path(a)|path(b);}
 void join(int a,int b,B z=B()){
  z|=path(a)|path(b);a=root(a);b=root(b);if(a==b)return;
  if(sz[a]<sz[b])std::swap(a,b);p[b]=a;sz[a]+=sz[b];why[b]=z;
 }
};
struct Run{int i,s,j,t,n;std::vector<B> eq;std::vector<int> f;};
static std::string answer;
// Same mode0 chart test without proof bitsets or JSON map materialization.
// Invalid candidates still use the original proof-producing oracle below.
struct PlainDSU {
 std::vector<int> p,sz;
 PlainDSU(int n):p(n),sz(n,1){std::iota(p.begin(),p.end(),0);}
 int root(int x){while(x!=p[x]){p[x]=p[p[x]];x=p[x];}return x;}
 void join(int a,int b){a=root(a);b=root(b);if(a==b)return;if(sz[a]<sz[b])std::swap(a,b);p[b]=a;sz[a]+=sz[b];}
};
extern "C" int tk1310_close(const int* ct,const int* lens,int nb,int N,const int* edges,int na,const int* base,int nz,const int* active){
 std::vector<int> off(nb),st(nb),body,clk;int n=0,ns=0;
 for(int b=0;b<nb;b++){off[b]=n;st[b]=ns;for(int k=0;k<lens[b];k++){body.push_back(b);clk.push_back(k);n++;}ns+=lens[b]+1;}
 PlainDSU src(n);
 for(int k=0;k<nz;k++)src.join(base[2*k],base[2*k+1]);
 for(int a=0;a<na;a++)if(active[a])src.join(edges[2*a],edges[2*a+1]);
 std::vector<std::vector<int>> groups(n);for(int x=0;x<n;x++)groups[src.root(x)].push_back(x);
 std::vector<char> pairs(n*n,0);for(auto&g:groups)for(int a:g)for(int b:g)if(a<b)pairs[a*n+b]=1;
 PlainDSU chart(ns*N);auto node=[&](int b,int t,int g){return (st[b]+t)*N+g;};
 for(int b=1;b<nb;b++)for(int g=0;g<N;g++)chart.join(node(0,0,g),node(b,0,g));
 for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)if(pairs[a*n+b]){
  int i=body[a],j=body[b],s=clk[a],t=clk[b];if(s&&t&&pairs[(a-1)*n+b-1])continue;
  int len=1;while(s+len<lens[i]&&t+len<lens[j]&&pairs[(a+len)*n+b+len])len++;
  std::set<std::pair<int,int>> arrows;
  for(int k=0;k<len;k++)arrows.insert({ct[off[i]+s+k],ct[off[j]+t+k]});
  for(int k=0;k<=len;k++)for(auto xy:arrows)chart.join(node(i,s+k,xy.first),node(j,t+k,xy.second));
 }
 std::vector<int> last(ns*N,-1);
 for(int q=0;q<ns;q++)for(int g=0;g<N;g++){
  int k=chart.root(q*N+g);if(last[k]==q)return 0;last[k]=q;
 }
 return 1;
}
extern "C" const char* ec1267_oracle(const int* ct,const int* lens,int nb,int N,const int* edges,int na,const int* base,int nz,const int* active,int mode){
 std::vector<int> off(nb),st(nb),body,clk;int n=0,ns=0;
 for(int b=0;b<nb;b++){off[b]=n;st[b]=ns;for(int k=0;k<lens[b];k++){body.push_back(b);clk.push_back(k);n++;}ns+=lens[b]+1;}
 DSU src(n);for(int k=0;k<nz;k++)src.join(base[2*k],base[2*k+1]);
 for(int a=0;a<na;a++)if(active[a]){B z;z.set(a);src.join(edges[2*a],edges[2*a+1],z);}
 std::vector<std::vector<int>> groups(n);for(int x=0;x<n;x++)groups[src.root(x)].push_back(x);
 std::vector<char> pairs(n*n,0);for(auto&g:groups)for(int a:g)for(int b:g)if(a<b)pairs[a*n+b]=1;
 std::vector<Run> runs;
 for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)if(pairs[a*n+b]){
  int i=body[a],j=body[b],s=clk[a],t=clk[b];if(s&&t&&pairs[(a-1)*n+b-1])continue;
  int len=1;while(s+len<lens[i]&&t+len<lens[j]&&pairs[(a+len)*n+b+len])len++;
  Run r{i,s,j,t,len,{},std::vector<int>(N,-1)};for(int q=0;q<len;q++)r.eq.push_back(src.proof(a+q,b+q));runs.push_back(r);
 }
 DSU chart(ns*N);auto node=[&](int b,int t,int g){return (st[b]+t)*N+g;};
 for(int b=1;b<nb;b++)for(int g=0;g<N;g++)chart.join(node(0,0,g),node(b,0,g));
 auto interval=[&](Run&r,int a,int b){B z;for(int q=a;q<b;q++)z|=r.eq[q];return z;};
 auto post=[&](Run&r,int x,int y,int at,B why){
  r.f[x]=y;for(int q=0;q<=r.n;q++)chart.join(node(r.i,r.s+q,x),node(r.j,r.t+q,y),why|interval(r,std::min(q,at),std::max(q,at)));
 };
 for(auto&r:runs)for(int k=0;k<r.n;k++)post(r,ct[off[r.i]+r.s+k],ct[off[r.j]+r.t+k],k,r.eq[k]);
 std::vector<B> cores;auto addcore=[&](B z){
  for(auto&v:cores)if((v&z)==v)return;
  cores.erase(std::remove_if(cores.begin(),cores.end(),[&](B v){return (v&z)==z;}),cores.end());
  if(cores.size()<256)cores.push_back(z);
 };
 int rounds=0;
 while(true){
  rounds++;std::vector<int> first(ns*N,-1),last(ns*N,-1);
  for(int q=0;q<ns;q++)for(int g=0;g<N;g++){
   int v=q*N+g,k=chart.root(v);if(last[k]==q)addcore(chart.proof(first[k],v));else{last[k]=q;first[k]=v;}
  }
  if(!cores.empty())break;
  if(!mode)break; //1251 exact chart closure, without extra closed-map propagation
  bool changed=false;
  for(auto&r:runs)for(int q=0;q<=r.n;q++){
   std::map<int,int> a;for(int x=0;x<N;x++)a[chart.root(node(r.i,r.s+q,x))]=x;
   for(int y=0;y<N;y++){
    auto it=a.find(chart.root(node(r.j,r.t+q,y)));if(it==a.end())continue;int x=it->second;
    if(r.f[x]==y)continue;
    B z=chart.proof(node(r.i,r.s+q,x),node(r.j,r.t+q,y));post(r,x,y,q,z);changed=true;
   }
  }
  if(!changed)break;
 }
 bool closeok=cores.empty();int failed=0;
 if(closeok&&mode>=2){
  std::vector<std::vector<B>> proof(runs.size(),std::vector<B>(N));
  for(int k=0;k<(int)runs.size();k++){auto&r=runs[k];for(int x=0;x<N;x++)if(r.f[x]>=0)proof[k][x]=chart.proof(node(r.i,r.s,x),node(r.j,r.t,r.f[x]))|r.eq[0];}
  for(int a=0;a<(int)runs.size();a++)for(int b=a+1;b<(int)runs.size();b++){
   auto&f=runs[a].f;auto&g=runs[b].f;
   for(int x=0;x<N;x++)if(f[x]>=0&&g[x]>=0&&f[g[x]]>=0&&g[f[x]]>=0&&f[g[x]]!=g[f[x]]){
    failed++;addcore(proof[a][x]|proof[b][f[x]]|proof[b][x]|proof[a][g[x]]);
   }
  }
 }
 // Necessary commuting rectangles, in both inverse directions. Every new
 // arrow carries the union of its three parent supports. This accelerates
 // the same sound propagation used by1252; only exact global(b) settles
 // extension existence when propagation does not contradict.
 if(closeok&&mode>=3&&cores.empty()){
  struct Map{std::vector<int> f;std::vector<B> why;};std::vector<Map> ff;
  std::vector<int> order(runs.size());std::iota(order.begin(),order.end(),0);
  std::sort(order.begin(),order.end(),[&](int a,int b){return std::count(runs[a].f.begin(),runs[a].f.end(),-1)<std::count(runs[b].f.begin(),runs[b].f.end(),-1);});
  for(int k:order){auto&r=runs[k];bool nonid=false;for(int x=0;x<N;x++)if(r.f[x]>=0&&r.f[x]!=x)nonid=true;if(!nonid)continue;
   bool subset=false;for(int j=0;j<(int)ff.size();j+=2){bool all=true;for(int x=0;x<N;x++)if(r.f[x]>=0&&ff[j].f[x]!=r.f[x]){all=false;break;}if(all){subset=true;break;}}if(subset)continue;
   Map a{r.f,std::vector<B>(N)},b{std::vector<int>(N,-1),std::vector<B>(N)};
   for(int x=0;x<N;x++)if(r.f[x]>=0){int y=r.f[x];a.why[x]=chart.proof(node(r.i,r.s,x),node(r.j,r.t,y))|r.eq[0];b.f[y]=x;b.why[y]=a.why[x];}ff.push_back(a);ff.push_back(b);
  }
  bool changed=true;
  while(changed&&cores.empty()){
   changed=false;
   for(int a=0;a<(int)ff.size();a++)for(int b=0;b<(int)ff.size();b++)if(a/2!=b/2){
    for(int x=0;x<N;x++){
     int ax=ff[a].f[x],bx=ff[b].f[x];if(ax<0||bx<0||ff[b].f[ax]<0)continue;int y=ff[b].f[ax];
     B z=ff[a].why[x]|ff[b].why[x]|ff[b].why[ax];
     if(ff[a].f[bx]>=0){if(ff[a].f[bx]!=y)addcore(z|ff[a].why[bx]);}
     else if(ff[a^1].f[y]>=0){if(ff[a^1].f[y]!=bx)addcore(z|ff[a^1].why[y]);}
     else{ff[a].f[bx]=y;ff[a].why[bx]=z;ff[a^1].f[y]=bx;ff[a^1].why[y]=z;changed=true;}
    }
   }
  }
 }
 std::ostringstream o;o<<"{\"close\":"<<(closeok?"true":"false")<<",\"rounds\":"<<rounds<<",\"failed_squares\":"<<failed<<",\"cores\":[";
 for(int k=0;k<(int)cores.size();k++){if(k)o<<',';o<<'[';bool comma=false;for(int a=0;a<na;a++)if(cores[k][a]){if(comma)o<<',';comma=true;o<<a;}o<<']';}o<<"],\"maps\":[";
 if(closeok&&(mode<4||cores.empty()))for(int k=0;k<(int)runs.size();k++){
  if(k)o<<',';auto&r=runs[k];o<<"{\"id\":"<<k<<",\"i\":"<<r.i<<",\"s\":"<<r.s<<",\"j\":"<<r.j<<",\"t\":"<<r.t<<",\"n\":"<<r.n<<",\"arrows\":[";bool comma=false;
  // mode0 still returns every chart-implied arrow at the start state.
  std::map<int,int> a;for(int x=0;x<N;x++)a[chart.root(node(r.i,r.s,x))]=x;
  for(int y=0;y<N;y++){auto it=a.find(chart.root(node(r.j,r.t,y)));if(it==a.end())continue;if(comma)o<<',';comma=true;o<<'['<<it->second<<','<<y<<']';}o<<"]}";
 }
 o<<"]}";answer=o.str();return answer.c_str();
}
