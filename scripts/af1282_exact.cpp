// Exact propagation/backtracking for common affine names in the Noita puzzle.
#include <vector>
#include <algorithm>
#include <chrono>
#include <cstdint>
using namespace std;
struct Edge{int x,y;};
struct State{vector<int>v,a,b;};
static int P;static vector<vector<Edge>>maps;static vector<int>allow,solution,invv;
static uint64_t nodes;static chrono::steady_clock::time_point deadline;static bool capped;
static int mod(int x){x%=P;return x<0?x+P:x;}
static bool assign(State&s,int x,int y){
 if(s.v[x]>=0)return s.v[x]==y;
 if(find(s.v.begin(),s.v.end(),y)!=s.v.end())return false;
 s.v[x]=y;return true;
}
static bool search(State s){
 ++nodes;if((nodes&255)==0&&chrono::steady_clock::now()>=deadline){capped=true;return false;}
 bool change=true;
 while(change){change=false;
  for(int k=0;k<(int)maps.size();k++){
   int x0=-1,y0=-1;
   for(auto e:maps[k])if(s.v[e.x]>=0&&s.v[e.y]>=0){
    if(x0<0){x0=s.v[e.x];y0=s.v[e.y];}
    else if(s.v[e.x]!=x0){int a=mod(s.v[e.y]-y0)*invv[mod(s.v[e.x]-x0)]%P,b=mod(y0-a*x0);
     if(find(allow.begin(),allow.end(),a)==allow.end())return false;
     if(s.a[k]>=0&&(s.a[k]!=a||s.b[k]!=b))return false;
     if(s.a[k]<0){s.a[k]=a;s.b[k]=b;change=true;}
    }
   }
   if(s.a[k]<0)continue;int a=s.a[k],b=s.b[k];
   for(auto e:maps[k]){
    if(s.v[e.x]>=0){int z=(a*s.v[e.x]+b)%P;
     if(s.v[e.y]>=0){if(s.v[e.y]!=z)return false;}
     else{if(!assign(s,e.y,z))return false;change=true;}
    }else if(s.v[e.y]>=0){int z=mod(s.v[e.y]-b)*invv[a]%P;if(!assign(s,e.x,z))return false;change=true;}
   }
  }
 }
 // Once two points of a row are named, branching its multiplier propagates
 // every component touched by those points. This enumerates every possibility.
 int mk=-1,mx=-1,my=-1,score=-1;
 for(int k=0;k<(int)maps.size();k++)if(s.a[k]<0){
  int complete=0,touch=0,xx=-1,yy=-1;
  for(auto e:maps[k]){touch+=(s.v[e.x]>=0)+(s.v[e.y]>=0);if(s.v[e.x]>=0&&s.v[e.y]>=0){complete++;xx=e.x;yy=e.y;}}
  if(complete&&touch*100+(int)maps[k].size()>score){score=touch*100+maps[k].size();mk=k;mx=xx;my=yy;}
 }
 if(mk>=0){
  for(int a:allow){State t=s;t.a[mk]=a;t.b[mk]=mod(s.v[my]-a*s.v[mx]);if(search(t))return true;if(capped)return false;}
  return false;
 }
 int x=-1,best=-1;
 for(int z=0;z<P;z++)if(s.v[z]<0){int sc=0;
  for(int k=0;k<(int)maps.size();k++)for(auto e:maps[k])if(e.x==z||e.y==z){sc+=1;if(s.v[e.x]>=0||s.v[e.y]>=0)sc+=100;}
  if(sc>best){best=sc;x=z;}
 }
 if(x<0){solution=s.v;return true;}
 if(best==0){vector<int>used(P);for(int z:s.v)if(z>=0)used[z]=1;int j=0;for(int&i:s.v)if(i<0){while(used[j])j++;i=j;used[j]=1;}solution=s.v;return true;}
 for(int y=0;y<P;y++)if(find(s.v.begin(),s.v.end(),y)==s.v.end()){State t=s;t.v[x]=y;if(search(t))return true;if(capped)return false;}
 return false;
}
extern "C" int exact(int p,int nm,const int*lens,const int*edges,int na,const int*allowed,double seconds,int*out,uint64_t*nn){
 P=p;maps.clear();allow.assign(allowed,allowed+na);nodes=0;capped=false;solution.clear();invv.assign(P,0);
 for(int x=1;x<P;x++)for(int y=1;y<P;y++)if(x*y%P==1)invv[x]=y;
 int q=0,anchor=-1;State s;s.v.assign(P,-1);s.a.assign(nm,-1);s.b.assign(nm,-1);
 for(int k=0;k<nm;k++){vector<Edge>m;bool moved=false;for(int j=0;j<lens[k];j++){int x=edges[q++],y=edges[q++];m.push_back({x,y});moved|=x!=y;}maps.push_back(m);
  if(!moved){s.a[k]=1;s.b[k]=0;}else if(anchor<0||maps[k].size()>maps[anchor].size())anchor=k;
 }
 if(anchor>=0){for(auto e:maps[anchor])if(e.x!=e.y){s.v[e.x]=0;s.v[e.y]=1;break;}}
 else{s.v[0]=0;s.v[1]=1;}
 deadline=chrono::steady_clock::now()+chrono::duration_cast<chrono::steady_clock::duration>(chrono::duration<double>(seconds));
 bool ok=search(s);*nn=nodes;if(ok)copy(solution.begin(),solution.end(),out);return ok?1:capped?-1:0;
}
