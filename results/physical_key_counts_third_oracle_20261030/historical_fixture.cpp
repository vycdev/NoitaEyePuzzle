// Fixture-only replication of step 362's seeded draw order. No count routines.
#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;using P=array<int,5>;using W=array<vector<int>,2>;struct M{array<int,2>r;P s;array<P,2>u;};
W produce(P deck,M m,W w,bool lf){W z;int q=0;while(q==m.r[0]||q==m.r[1])q++;for(int b=0;b<2;b++){P positions;for(int i=0;i<5;i++)positions[deck[i]]=i;int previous=-1;vector<int> history;for(int a:w[b]){int read=lf?(accumulate(history.begin(),history.end(),0)-a+4)%2:a;int site=m.r[read];if(lf&&previous>=0&&positions[previous]==site)site=q;int face=0;while(positions[face]!=site)face++;z[b].push_back(face);P inv;for(int i=0;i<5;i++)inv[m.u[a][i]]=i;for(int &p:positions)p=inv[p];previous=face;history.push_back(a);if(history.size()>3)history.erase(history.begin());}}return z;}
bool eq(W w){for(int i=0;i<5;i++)if(w[0][i+2]!=w[1][i+2])return false;return true;}
bool iso(W w){for(int i=0;i<5;i++)for(int j=0;j<5;j++)if((w[0][i+2]==w[0][j+2])!=(w[1][i+2]==w[1][j+2]))return false;return true;}
int main(){P p={0,1,2,3,4};vector<P>ps,ts;do{ps.push_back(p);}while(next_permutation(p.begin(),p.end()));for(int i=0;i<5;i++)for(int j=i+1;j<5;j++){P t={0,1,2,3,4};swap(t[i],t[j]);ts.push_back(t);}vector<M>ms;for(int x=0;x<5;x++)for(int y=0;y<5;y++)if(x!=y)for(P s:ps){int v=0;bool cyc=true;for(int i=0;i<5;i++){v=s[v];if(v==0&&i<4)cyc=false;}if(!cyc||v!=0||s[x]==x||s[x]==y||s[y]==x||s[y]==y)continue;vector<P>z[2];int r[]={x,y};for(int a=0;a<2;a++)for(P t:ts){P u;for(int i=0;i<5;i++)u[i]=s[t[i]];if(u[x]!=r[a]&&u[y]!=r[a])z[a].push_back(u);}for(P u:z[0])for(P v:z[1])ms.push_back({{x,y},s,{u,v}});}
 mt19937 rng(362000000);for(int lf=0;lf<2;lf++){P d;M m;W w,c,n,nc;do{d=ps[rng()%ps.size()];m=ms[rng()%ms.size()];for(auto &b:w){b.resize(8);for(auto &x:b)x=rng()%2;}if(w[0][0]==w[1][0]&&w[0][1]==w[1][1])continue;for(int i=2;i<7;i++)w[1][i]=w[0][i];c=produce(d,m,w,lf);if(iso(c))break;}while(true);do{n=w;for(int i=2;i<7;i++)n[1][i]=rng()%2;nc=produce(d,m,n,lf);}while(eq(n)||iso(nc));for(auto v:{c,nc}){cout<<lf;for(auto b:v)for(int x:b)cout<<' '<<x;cout<<'\n';}}}
