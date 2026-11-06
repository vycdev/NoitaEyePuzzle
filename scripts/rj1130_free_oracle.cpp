// Exact decoder theory oracle for the puzzle's bijective naming SAT solver.
#include <algorithm>
#include <cstdint>
#include <numeric>
#include <vector>
using namespace std;using V=vector<int>;
struct Partial{
 int n,A,H,limit,nodes=0;const int* cy;const int*push;V mapping,used;
 bool go(int t,const V&d){if(++nodes>limit)return true; // inconclusive: never shrink a clause
  if(t==H)return true;int g=cy[t],o=mapping[g];
  for(int a=0;a<A;a++){
   int origin=d[a];if(o>=0&&origin!=o)continue;if(o<0&&used[origin])continue;
   bool fresh=o<0;if(fresh){mapping[g]=origin;used[origin]=1;}
   V z(n);for(int src=0;src<n;src++)z[push[a*n+src]]=d[src];bool sat=go(t+1,z);
   if(fresh){mapping[g]=-1;used[origin]=0;}if(sat)return true;
  }return false;
 }
};
extern "C" int oracle1130(int n,int A,int B,const int*lengths,const int*cy,const int*pull,const int*mapping,int*faildepth,int*clauses,int shrink,int limit){
 vector<int>push(A*n);for(int a=0;a<A;a++)for(int dst=0;dst<n;dst++)push[a*n+pull[a*n+dst]]=dst;
 int offset=0,bad=0;for(int b=0;b<B;b++){
  V pos(n);iota(pos.begin(),pos.end(),0);V seen(n,0);int t=0;
  for(;t<lengths[b];t++){int g=cy[offset+t];seen[g]=1;int a=pos[mapping[g]];if(a>=A)break;for(int o=0;o<n;o++)pos[o]=push[a*n+pos[o]];}
  faildepth[b]=t;for(int g=0;g<n;g++)clauses[b*n+g]=0;
  if(t<lengths[b]){
   bad++;V fixed(n,-1);for(int g=0;g<n;g++)if(seen[g])fixed[g]=mapping[g];
   if(shrink)for(int g=0;g<n;g++)if(fixed[g]>=0){int old=fixed[g];fixed[g]=-1;Partial p{n,A,t+1,limit,0,cy+offset,push.data(),fixed,V(n,0)};for(int x:fixed)if(x>=0)p.used[x]=1;V d(n);iota(d.begin(),d.end(),0);if(p.go(0,d))fixed[g]=old;}
   for(int g=0;g<n;g++)if(fixed[g]>=0)clauses[b*n+g]=1;
  }offset+=lengths[b];
 }return bad;
}
