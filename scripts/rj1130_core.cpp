// Finite affine killing core; omitted glyph observations remain latent letters.
#include <algorithm>
#include <chrono>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;using V=vector<int>;using Acts=vector<V>;
struct Search{int n,A,H;double cap;Acts U;V cy,keep,pt,foundpt;long long nodes=0,queries=0;bool capped=false;int fu=-1,fv=-1;chrono::steady_clock::time_point start;
 bool timeout(){return chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap;}
 bool dfs(int t,const V&d){if((++nodes&1023)==0&&timeout()){capped=true;return false;}if(t==H){foundpt=pt;return true;}
  for(int a=0;a<A;a++){if(keep[t]&&d[a]!=cy[t])continue;V next(n);for(int x=0;x<n;x++)next[x]=d[U[a][x]];pt.push_back(a);bool ok=dfs(t+1,next);pt.pop_back();if(ok)return true;if(capped)return false;}return false;}
 bool find(){queries++;for(int u=1;u<n;u++){if(gcd(u,n)!=1)continue;for(int v=0;v<n;v++){V d(n);for(int x=0;x<n;x++)d[x]=(u*x+v)%n;pt.clear();if(dfs(0,d)){fu=u;fv=v;return true;}if(capped)return false;}}return false;}
};
int main(){Search s;int maxH;cin>>s.n>>s.A>>s.cap>>maxH;s.cy.resize(maxH);for(int&x:s.cy)cin>>x;s.U.assign(s.A,V(s.n));for(auto&r:s.U)for(int&x:r)cin>>x;s.start=chrono::steady_clock::now();bool dead=false;for(s.H=1;s.H<=maxH;s.H++){s.keep.assign(s.H,1);if(!s.find()){dead=!s.capped;break;}}if(!dead){cout<<"{\"status\":\""<<(s.capped?"CAPPED":"PREFIX_OPEN")<<"\"}\n";return 0;}
 struct W{int t,u,v;V pt;};vector<W>w;
 for(int t=0;t<s.H;t++){s.keep[t]=0;if(s.find()){s.keep[t]=1;w.push_back({t,s.fu,s.fv,s.foundpt});}if(s.capped)break;}
 cout<<"{\"status\":\""<<(s.capped?"CAPPED":"DELETION_MINIMAL")<<"\",\"horizon\":"<<s.H<<",\"core\":[";bool first=true;for(int t=0;t<s.H;t++)if(s.keep[t]){if(!first)cout<<',';first=false;cout<<t;}cout<<"],\"deletion_witnesses\":[";
 for(int i=0;i<(int)w.size();i++){if(i)cout<<',';auto&v=w[i];cout<<"{\"removed\":"<<v.t<<",\"u\":"<<v.u<<",\"v\":"<<v.v<<",\"plaintext\":[";for(int j=0;j<(int)v.pt.size();j++){if(j)cout<<',';cout<<v.pt[j];}cout<<"]}";}cout<<"],\"nodes\":"<<s.nodes<<",\"queries\":"<<s.queries<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-s.start).count()<<"}\n";
}
