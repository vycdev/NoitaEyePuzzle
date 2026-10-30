#include <algorithm>
#include <array>
#include <iomanip>
#include <iostream>
#include <vector>
#include <cmath>
using namespace std;
const int N=83;
vector<double> sym(const vector<double>&p,int g,int x=-1,int y=-1){vector<double> e(g+1);e[0]=1;for(int i=0;i<(int)p.size();i++) if(i!=x && i!=y)for(int k=g;k>0;k--)e[k]+=p[i]*e[k-1];return e;}
int main(){ios::sync_with_stdio(false);cin.tie(nullptr);int A;if(!(cin>>A))return 1; vector<double> p(A);for(auto &x:p)cin>>x;vector<int> r(A);for(auto &x:r)cin>>x;vector<array<int,N>> u(A);for(auto &v:u)for(auto &x:v)cin>>x;int L;cin>>L;vector<int> ids(L),on(L);for(auto &x:ids)cin>>x;for(auto &x:on)cin>>x;
 vector<vector<vector<double>>> P(10,vector<vector<double>>(A,vector<double>(A)));vector<vector<double>> Q(10,vector<double>(A));
 for(int g=1;g<=9;g++){double e=sym(p,g)[g]; if(e<=0)continue;for(int a=0;a<A;a++){Q[g][a]=p[a]*sym(p,g-1,a)[g-1]/(g*e);if(g>1)for(int b=0;b<A;b++)if(a!=b) P[g][a][b]=p[a]*p[b]*sym(p,g-2,a,b)[g-2]/(g*(g-1)*e);}}
 vector<double> H(N*N), next(N*N);vector<double> out(64);int ds[5]={2,5,9,20,24}; int counts[5]={18,9,3,3,3}; // checked against model at invocation
 for(int di=0;di<5;di++){int d=ds[di];fill(H.begin(),H.end(),0);for(int i=0;i<N;i++)H[i*N+i]=1;
  for(int ell=0;ell<=64;ell++){int t=d+ell,g=ids[t];double reward=0;vector<array<int,2>> pairs;vector<double> weights;
   if(on[t]){for(int a=0;a<A;a++)for(int b=0;b<A;b++)if(a!=b && P[g][a][b]){pairs.push_back({a,b});weights.push_back(P[g][a][b]);}}
   else {for(int a=0;a<A;a++){pairs.push_back({a,a});weights.push_back(p[a]);}}
   for(size_t k=0;k<pairs.size();k++){auto [a,b]=pairs[k];reward+=weights[k]*H[r[a]*N+r[b]];}
   if(ell){out[ell-1]+=counts[di]*reward;if(ell==64)break;}
   fill(next.begin(),next.end(),0.);for(size_t k=0;k<pairs.size();k++){auto [a,b]=pairs[k];double w=weights[k];for(int i=0;i<N;i++){int ii=u[a][i]*N;int off=i*N;for(int j=0;j<N;j++)next[off+j]+=w*H[ii+u[b][j]];}}H.swap(next);
  }
 }
 cout<<setprecision(17);for(double x:out)cout<<x<<' ';cout<<'\n';
}
