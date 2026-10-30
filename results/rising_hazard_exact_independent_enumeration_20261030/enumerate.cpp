#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int main(int argc,char**){
 cout<<"N,cls,T0,T1"; for(auto s:{"o","r","f"})for(int i=1;i<=8;i++)cout<<','<<s<<i; cout<<'\n';
 for(int n=7;n<=9;n++) for(int cls=0;cls<2;cls++){
 if(argc>1 && (n!=7 || cls!=0)) continue;
 int m=(n-1)/2; vector<int> p(m),q(m); iota(p.begin(),p.end(),0); vector<array<int,9>> actions;
 do {iota(q.begin(),q.end(),0); do {array<int,9> t{}; iota(t.begin(),t.end(),0); int supp=0,inv=0; for(int i=0;i<m;i++){t[2*i]=2*p[i];t[2*i+1]=2*q[i]+1; supp+=(p[i]!=i)+(q[i]!=i);for(int j=i+1;j<m;j++)inv+=(p[i]>p[j])+(q[i]>q[j]);} if((cls==0&&supp<=4)||(cls==1&&inv%2==0))actions.push_back(t);}while(next_permutation(q.begin(),q.end()));}while(next_permutation(p.begin(),p.end()));
 sort(actions.begin(),actions.end());
 for(auto t0:actions)for(auto t1:actions){array<array<int,9>,2> u,iv;for(int i=0;i<n;i++){u[0][i]=(t0[i]+1)%n;u[1][i]=(t1[i]+1)%n;}for(int a=0;a<2;a++)for(int i=0;i<n;i++)iv[a][u[a][i]]=i;
 int o[8]={},r[8]={},f[8]={};
 // Traverse the complete binary suffix tree, weighting a prefix by its completions.
 array<int,9> d{};for(int i=0;i<n;i++)d[i]=iv[0][u[1][i]];
 auto visit=[&](auto&& self, array<int,9> x,int depth,bool live)->void {if(depth==8)return; for(int c=0;c<2;c++){int weight=1<<(7-depth);bool hit=x[2*c]==2*c;o[depth]+=weight*hit;r[depth]+=weight*live;f[depth]+=weight*(live&&hit);array<int,9> y{};for(int i=0;i<n;i++)y[i]=iv[c][x[u[c][i]]];self(self,y,depth+1,live&&!hit);}};visit(visit,d,0,true);
 cout<<n<<','<<(cls?"TC8":"support4")<<',';for(int i=0;i<n;i++)cout<<(i?"|":"")<<t0[i];cout<<',';for(int i=0;i<n;i++)cout<<(i?"|":"")<<t1[i];for(auto v:o)cout<<','<<v;for(auto v:r)cout<<','<<v;for(auto v:f)cout<<','<<v;cout<<'\n';
 }
 }
}
