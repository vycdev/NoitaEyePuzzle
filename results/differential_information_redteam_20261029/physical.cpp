#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
using V=vector<int>;
using Clock=chrono::steady_clock;
Clock::time_point started; uint64_t work=0; bool capped=false; int n,m; const uint64_t limit=100000000;
bool tick(){++work;if(work>=limit || ((work%4096)==0 && chrono::duration<double>(Clock::now()-started).count()>=180)){capped=true;return false;}return true;}
V ident(){V v(n);iota(v.begin(),v.end(),0);return v;}
V compose(const V&a,const V&b){V c(n);for(int i=0;i<n;i++)c[i]=a[b[i]];return c;}
struct Pair {array<int,4>x,y; int bits,mask;};
int emit(const array<V,3>&u,const array<int,4>&x,const array<int,4>&y,V d,V e){int bits=0;for(int t=0;t<4;t++){if(t && d[x[t]]==e[y[t]])bits|=1<<(t-1);d=compose(d,u[x[t]]);e=compose(e,u[y[t]]);}return bits;}
bool exists(const array<V,3>&u,int bits,int mask,int t,V d,V e){if(!tick())return false; if(t==4)return true;for(int x=0;x<3;x++)for(int y=0;y<3;y++){if(t==0&&x==y)continue;if(t && mask>=0&&((x==y)!=bool(mask&(1<<(t-1)))))continue;if(t && ((d[x]==e[y])!=bool(bits&(1<<(t-1)))))continue;if(exists(u,bits,mask,t+1,compose(d,u[x]),compose(e,u[y])))return true;if(capped)return false;}return false;}
int main(int argc,char**argv){started=Clock::now();ifstream f(argv[1]);int typ;f>>n>>m>>typ;V fixed(n);for(int &x:fixed)f>>x;array<Pair,8> p;for(auto &q:p){for(int &x:q.x)f>>x;for(int &x:q.y)f>>x;f>>q.bits>>q.mask;}
set<V> unique; vector<pair<int,int>> edges;for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)edges.emplace_back(a,b);for(auto [a,b]:edges){if(!tick())break;V t=ident();swap(t[a],t[b]);if(m==1)unique.insert(t);else for(auto [c,d]:edges){if(!tick())break;V v=t;swap(v[c],v[d]);unique.insert(v);}}
uint64_t prior=0, counts[3][4]={},keys=0;V s=typ==2?ident():fixed;
do{array<vector<V>,3> domain;for(const auto&t:unique)for(int a=0;a<3;a++){if(!tick())break; V u=compose(s,t);bool legal=true;for(int b=0;b<3;b++)if(u[b]==a)legal=false;if(legal)domain[a].push_back(u);}if(capped)break;prior+=(uint64_t)domain[0].size()*domain[1].size()*domain[2].size();for(auto &a:domain[0])for(auto &b:domain[1])for(auto &c:domain[2]){if(!tick())break;keys++;array<V,3> u={a,b,c};int cache[9][8];for(auto &row:cache)fill(begin(row),end(row),-1);for(int mode=0;mode<3&&!capped;mode++)for(int i=0;i<8;i++){bool ok;if(!mode)ok=emit(u,p[i].x,p[i].y,ident(),ident())==p[i].bits;else {int e=mode==1?p[i].mask:-1;int &z=cache[e+1][p[i].bits];if(z<0)z=exists(u,p[i].bits,e,0,ident(),ident());ok=z;}if(capped||!ok)break;if(i==0||i==1||i==3||i==7)counts[mode][i==0?0:i==1?1:i==3?2:3]++;}if(capped)break;}if(capped||typ!=2)break;}while(next_permutation(s.begin(),s.end()));
cout<<"{\"status\":\""<<(capped?"UNKNOWN_cap":"EXACT")<<"\",\"prior\":"<<prior<<",\"keys\":"<<keys<<",\"work\":"<<work<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-started).count()<<",\"consistent\":{";for(int mode=0;mode<3;mode++){if(mode)cout<<",";cout<<"\""<<"KEU"[mode]<<"\":[";for(int j=0;j<4;j++){if(j)cout<<",";cout<<counts[mode][j];}cout<<"]";}cout<<"}}\n";
}
