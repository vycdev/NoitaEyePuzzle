#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
using V=vector<int>; using W=vector<V>;
struct M { V r,s,u,v; bool operator<(M const& x) const {return tie(r,s,u,v)<tie(x.r,x.s,x.u,x.v);} };
#include <tuple>
struct F {int lf; W c; vector<array<int,5>> e;};
V id(int n){V p(n);iota(p.begin(),p.end(),0);return p;}
vector<V> perms(int n){vector<V> out;auto p=id(n);do{out.push_back(p);}while(next_permutation(p.begin(),p.end()));return out;}
bool cyc(V const&s){int x=0;for(int i=0;i<(int)s.size();i++){x=s[x];if(!x)return i+1==(int)s.size();}return false;}
V conjug(V const&p,V const&g){V q(p.size());for(int i=0;i<(int)p.size();i++)q[g[i]]=g[p[i]];return q;}
vector<M> support(int n,int restricted,vector<V> const&ps){
 vector<M> all;
 if(!restricted){for(int x=0;x<n;x++)for(int y=0;y<n;y++)if(x!=y)for(auto s:ps)if(cyc(s)&&s[x]!=x&&s[x]!=y&&s[y]!=x&&s[y]!=y){
  vector<V> a[2];for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){auto t=id(n);swap(t[i],t[j]);V u(n);for(int k=0;k<n;k++)u[k]=s[t[k]];for(int b=0;b<2;b++)if(u[x]!=(b?y:x)&&u[y]!=(b?y:x))a[b].push_back(u);}
  for(auto u:a[0])for(auto v:a[1])all.push_back({{x,y},s,u,v});
 }}else{
 // Twelve explicitly defined seeds are the first twelve relabellings of this mechanical seed.
 V s(n);for(int i=0;i<n;i++)s[i]=(i+1)%n; V r={0,2}; vector<V> legal[2];
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){auto t=id(n);swap(t[i],t[j]);V u(n);for(int k=0;k<n;k++)u[k]=s[t[k]];for(int b=0;b<2;b++)if(u[r[0]]!=r[b]&&u[r[1]]!=r[b])legal[b].push_back(u);}
 M seed{r,s,legal[0][0],legal[1][0]};set<M> uniq;
 for(auto g:ps){M m{{g[r[0]],g[r[1]]},conjug(s,g),conjug(seed.u,g),conjug(seed.v,g)};uniq.insert(m);} all.assign(uniq.begin(),uniq.end());
 }
 return all;
}
bool eq(W const&p,F const&f){for(auto e:f.e)for(int k=0;k<e[4];k++)if(p[e[0]][e[1]+k]!=p[e[2]][e[3]+k])return false;return true;}
int spare(V const&r,int n){for(int i=0;i<n;i++)if(i!=r[0]&&i!=r[1])return i;return -1;}
bool inverse(M const&m,V const&d,F const&f,W &p){int n=d.size(),z=spare(m.r,n);V iu(n),iv(n);for(int i=0;i<n;i++){iu[m.u[i]]=i;iv[m.v[i]]=i;} p.clear();
 for(auto const&body:f.c){V pos(n),text;for(int i=0;i<n;i++)pos[d[i]]=i;int prev=-1;
  for(int face:body){int guard=prev<0?-1:pos[prev];if(!f.lf||(guard!=m.r[0]&&guard!=m.r[1]))guard=-1;int h=-1;for(int j=0;j<2;j++)if((m.r[j]==guard?z:m.r[j])==pos[face])h=j;if(h<0)return false;
   int sum=0;for(int k=max(0,(int)text.size()-3);k<(int)text.size();k++)sum+=text[k];int a=f.lf?(sum-h+8)%2:h;text.push_back(a);auto &inv=a?iv:iu;for(int &x:pos)x=inv[x];prev=face;
  }p.push_back(text);
 }return true;}
struct Counter {M const&m;F const&f;int n,z;V bind;W p;uint64_t c0=0,ce=0;
 Counter(M const&mm,F const&ff):m(mm),f(ff),n(mm.s.size()),z(spare(mm.r,n)),bind(n,-1),p(ff.c.size()){for(int b=0;b<(int)p.size();b++)p[b].resize(f.c[b].size());}
 void walk(int b,int t,V chart,int prev){if(b==(int)p.size()){uint64_t fac=1;int left=count(bind.begin(),bind.end(),-1);for(int i=2;i<=left;i++)fac*=i;c0+=fac;if(eq(p,f))ce+=fac;return;}
  if(t==(int)p[b].size()){walk(b+1,0,id(n),-1);return;}auto eff=chart;
  if(f.lf&&prev>=0){int original=find(bind.begin(),bind.end(),prev)-bind.begin();int site=find(chart.begin(),chart.end(),original)-chart.begin();if(site==m.r[0]||site==m.r[1])swap(eff[site],eff[z]);}
  int sum=0;for(int k=max(0,t-3);k<t;k++)sum+=p[b][k];int face=f.c[b][t];for(int a=0;a<2;a++){int h=f.lf?(sum-a+8)%2:a;int k=eff[m.r[h]],old=bind[k];if(old>=0&&old!=face)continue;if(old<0&&find(bind.begin(),bind.end(),face)!=bind.end())continue;bind[k]=face;p[b][t]=a;V next(n);auto &u=a?m.v:m.u;for(int i=0;i<n;i++)next[i]=chart[u[i]];walk(b,t+1,next,face);bind[k]=old;}
 }
};
int main(int argc,char**argv){int n,restricted,nf;cin>>n>>restricted>>nf;auto ps=perms(n);auto ms=support(n,restricted,ps);cout<<"support "<<ms.size()<<" "<<(uint64_t)ms.size()*ps.size()<<"\n";for(int fi=0;fi<nf;fi++){F f;int bodies,edges;cin>>f.lf>>bodies;for(int b=0;b<bodies;b++){int l;cin>>l;V c(l);for(int &x:c)cin>>x;f.c.push_back(c);}cin>>edges;for(int i=0;i<edges;i++){array<int,5>e;for(int &x:e)cin>>x;f.e.push_back(e);}uint64_t c0=0,ce=0;if(argv[1][0]=='s'){W p;for(auto const&m:ms)for(auto const&d:ps)if(inverse(m,d,f,p)){c0++;if(eq(p,f))ce++;}}else for(auto const&m:ms){Counter q(m,f);q.walk(0,0,id(n),-1);c0+=q.c0;ce+=q.ce;}cout<<c0<<" "<<ce<<endl;}}
