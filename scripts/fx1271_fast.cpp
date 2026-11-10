// Task-local mode-0 copy/chart closure for public puzzle maps.
// Same connectivity as pinned1251/1267; explanation bitsets are unnecessary
// for this census. No decoder or key fitting.
#include <vector>
#include <numeric>
#include <algorithm>
#include <sstream>
#include <string>
#include <map>
struct DSU{std::vector<int> p,sz;DSU(int n):p(n),sz(n,1){std::iota(p.begin(),p.end(),0);}int root(int x){while(x!=p[x]){p[x]=p[p[x]];x=p[x];}return x;}void join(int a,int b){a=root(a);b=root(b);if(a==b)return;if(sz[a]<sz[b])std::swap(a,b);p[b]=a;sz[a]+=sz[b];}};
static std::string answer;
extern "C" const char* ms1269_oracle(const int*ct,const int*lens,int nb,int N,const int*edges,int na,const int*base,int nz,const int*active,int mode){
 if(mode)return "{}";
 std::vector<int>off(nb),st(nb),body,clk;int n=0,ns=0;
 for(int b=0;b<nb;b++){off[b]=n;st[b]=ns;for(int k=0;k<lens[b];k++){body.push_back(b);clk.push_back(k);n++;}ns+=lens[b]+1;}
 DSU src(n);for(int k=0;k<nz;k++)src.join(base[2*k],base[2*k+1]);for(int a=0;a<na;a++)if(active[a])src.join(edges[2*a],edges[2*a+1]);
 std::vector<std::vector<int>>groups(n);for(int x=0;x<n;x++)groups[src.root(x)].push_back(x);
 std::vector<char>pairs(n*n,0);for(auto&g:groups)for(int a:g)for(int b:g)if(a<b)pairs[a*n+b]=1;
 struct Run{int i,s,j,t,n;};std::vector<Run>runs;
 for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)if(pairs[a*n+b]){int i=body[a],j=body[b],s=clk[a],t=clk[b];if(s&&t&&pairs[(a-1)*n+b-1])continue;int len=1;while(s+len<lens[i]&&t+len<lens[j]&&pairs[(a+len)*n+b+len])len++;runs.push_back({i,s,j,t,len});}
 DSU chart(ns*N);auto node=[&](int b,int t,int g){return(st[b]+t)*N+g;};for(int b=1;b<nb;b++)for(int g=0;g<N;g++)chart.join(node(0,0,g),node(b,0,g));
 bool good=true;for(auto&r:runs){std::vector<int>f(N,-1);for(int k=0;k<r.n;k++){int x=ct[off[r.i]+r.s+k],y=ct[off[r.j]+r.t+k];if(f[x]>=0&&f[x]!=y)good=false;f[x]=y;}for(int x=0;x<N;x++)if(f[x]>=0)for(int k=0;k<=r.n;k++)chart.join(node(r.i,r.s+k,x),node(r.j,r.t+k,f[x]));}
 std::vector<int>first(ns*N,-1);for(int q=0;q<ns;q++)for(int g=0;g<N;g++){int k=chart.root(q*N+g);if(first[k]==q)good=false;first[k]=q;}
 std::ostringstream o;o<<"{\"close\":"<<(good?"true":"false")<<",\"cores\":"<<(good?"[]":"[[]]")<<",\"maps\":[";
 if(good)for(int k=0;k<(int)runs.size();k++){auto&r=runs[k];if(k)o<<',';o<<"{\"id\":"<<k<<",\"i\":"<<r.i<<",\"s\":"<<r.s<<",\"j\":"<<r.j<<",\"t\":"<<r.t<<",\"n\":"<<r.n<<",\"arrows\":[";std::map<int,int>a;for(int x=0;x<N;x++)a[chart.root(node(r.i,r.s,x))]=x;bool comma=false;for(int y=0;y<N;y++){auto it=a.find(chart.root(node(r.j,r.t,y)));if(it==a.end())continue;if(comma)o<<',';comma=true;o<<'['<<it->second<<','<<y<<']';}o<<"]}";}o<<"]}";answer=o.str();return answer.c_str();
}
