// Independent certificate replay by each origin's physical position, not deck faces.
#include <chrono>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;using V=vector<int>;
int n,A,H;vector<V>push;V cy,assigned,used;long long nodes,total=0;const long long LIMIT=1000000;
bool inconclusive=false;
bool compatible(int t,const V&pos){if(++nodes>LIMIT){inconclusive=true;return true;}if(t==H)return true;int g=cy[t];
 if(assigned[g]>=0){int a=pos[assigned[g]];if(a>=A)return false;V next(n);for(int o=0;o<n;o++)next[o]=push[a][pos[o]];return compatible(t+1,next);}
 for(int o=0;o<n;o++)if(!used[o]&&pos[o]<A){int a=pos[o];assigned[g]=o;used[o]=1;V next(n);for(int x=0;x<n;x++)next[x]=push[a][pos[x]];bool ok=compatible(t+1,next);assigned[g]=-1;used[o]=0;if(ok)return true;}return false;
}
int main(){int C;cin>>n>>A>>C;push.assign(A,V(n));for(int a=0;a<A;a++)for(int dst=0;dst<n;dst++){int src;cin>>src;push[a][src]=dst;}
 int checked=0;for(int c=0;c<C;c++){int F;cin>>H>>F;cy.resize(H);for(int&g:cy)cin>>g;assigned.assign(n,-1);used.assign(n,0);for(int j=0;j<F;j++){int g,o;cin>>g>>o;if(assigned[g]>=0||used[o])return 3;assigned[g]=o;used[o]=1;}V pos(n);iota(pos.begin(),pos.end(),0);nodes=0;if(compatible(0,pos)){cout<<"{\"status\":\""<<(inconclusive?"CAPPED":"INVALID")<<"\",\"clause\":"<<c<<",\"checked\":"<<checked<<",\"nodes\":"<<nodes<<"}\n";return 0;}checked++;total+=nodes;}
 cout<<"{\"status\":\"VALID\",\"checked\":"<<checked<<",\"nodes\":"<<total<<"}\n";
}
