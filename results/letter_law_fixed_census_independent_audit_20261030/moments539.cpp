// Independent finite marginal transport, reward before applying each tick.
#include <vector>
#include <iostream>
#include <iomanip>
using namespace std;
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr); cout<<setprecision(17);
 int jobs;if(!(cin>>jobs))return 1;
 for(int job=0;job<jobs;job++){
  int n,a,G,T;cin>>n>>a>>G>>T;
  vector<int> r(a),u(a*n);for(auto &v:r)cin>>v;for(auto &v:u)cin>>v;
  vector<vector<double>> one(G+1,vector<double>(a)),two(G+1,vector<double>(a*a));
  for(int g=1;g<=G;g++){for(auto &x:one[g])cin>>x;for(auto &x:two[g])cin>>x;}
  vector<double> h(n*n),next(n*n);for(int i=0;i<n;i++)h[i*n+i]=1.;
  for(int t=0;t<=T;t++){
   int g,diff;cin>>g>>diff;
   if(t){double hit=0.; for(int x=0;x<a;x++) for(int y=0;y<a;y++){
      double w=diff?two[g][x*a+y]:(x==y?one[g][x]:0.);
      hit+=w*h[r[x]*n+r[y]];
    } cout<<hit<<(t==T?'\n':' ');
   }
   if(t==T)continue;
   fill(next.begin(),next.end(),0.);
   for(int x=0;x<a;x++)for(int y=0;y<a;y++){
    double w=diff?two[g][x*a+y]:(x==y?one[g][x]:0.);if(!w)continue;
    const int* ux=&u[x*n];const int* uy=&u[y*n];
    for(int i=0;i<n;i++){double *dst=&next[i*n];const double *src=&h[ux[i]*n];for(int j=0;j<n;j++)dst[j]+=w*src[uy[j]];}
   }h.swap(next);
  }
 }
 return cin.fail()?2:0;
}
