// Independent exhaustive naming oracle for small Noita puzzle card sets.
#include <vector>
#include <algorithm>
#include <chrono>
#include <cstdint>
using namespace std;
struct Edge {int x,y;};
static int P; static vector<vector<Edge>> M; static vector<int> order;
static uint64_t nodes;
static int inv(int x) {for(int k=1;k<P;k++)if(k*x%P==1)return k;return 0;}
static bool dfs(vector<int> v) {
 ++nodes;bool changed=true;
 while(changed){changed=false;
  for(auto &m:M){int aa=-1,bb=-1,x0=-1,y0=-1;
   for(auto e:m)if(v[e.x]>=0&&v[e.y]>=0){
    if(x0<0){x0=v[e.x];y0=v[e.y];}
    else if(v[e.x]!=x0){int a=(v[e.y]-y0+P)*inv((v[e.x]-x0+P)%P)%P;
     int b=(y0-a*x0%P+P)%P;if(!a)return false;
     if(aa>=0&&(a!=aa||b!=bb))return false;aa=a;bb=b;}
   }
   if(aa<0)continue;
   for(auto e:m){int x=v[e.x],y=v[e.y];
    if(x>=0&&y>=0){if((aa*x+bb)%P!=y)return false;}
    else if(x>=0||y>=0){int target=x>=0?(aa*x+bb)%P:((y-bb+P)*inv(aa))%P;
     if(find(v.begin(),v.end(),target)!=v.end())return false;
     v[x>=0?e.y:e.x]=target;changed=true;}
   }
  }
 }
 int x=-1;for(int z:order)if(v[z]<0){x=z;break;}
 if(x<0)return true;
 for(int z=0;z<P;z++)if(find(v.begin(),v.end(),z)==v.end()){auto w=v;w[x]=z;if(dfs(w))return true;}
 return false;
}
extern "C" int brute(int p,int nm,const int* lens,const int* edges,uint64_t* nn){
 P=p;M.clear();nodes=0;int q=0;vector<int>degree(P);
 for(int j=0;j<nm;j++){vector<Edge>m;for(int k=0;k<lens[j];k++){int x=edges[q++],y=edges[q++];m.push_back({x,y});degree[x]++;degree[y]++;}M.push_back(m);}
 order.clear();for(int i=0;i<P;i++)order.push_back(i);
 stable_sort(order.begin(),order.end(),[&](int a,int b){return degree[a]>degree[b];});
 vector<int>v(P,-1);v[order[0]]=0;v[order[1]]=1;
 bool ok=dfs(v);*nn=nodes;return ok;
}
