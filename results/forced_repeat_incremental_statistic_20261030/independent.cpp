// Independent quadratic restart-at-each-left implementation; no sliding maps.
#include <algorithm>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
struct H{int i,j,a,b,L,s;};
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);cout<<setprecision(17);
 const int O[9]={24,24,24,5,9,5,20,20,20};int n;
 while(cin>>n){
  if(n!=9)return 2;vector<vector<int>> S(n);for(auto &a:S){int z;cin>>z;a.resize(z);for(auto &x:a)cin>>x;}
  vector<H> Hs;long long co=0,so=0;
  for(int i=0;i<n;i++)for(int j=i;j<n;j++)for(int d=i==j?1:1-(int)S[i].size();d<(int)S[j].size();d++){
   int lo=max(O[i]+1,O[j]+1-d),hi=min((int)S[i].size(),(int)S[j].size()-d);if(hi-lo<24)continue;
   (i==j?so:co)+=hi-lo;int previous=-1;
   for(int a=lo;a<hi;a++){
    array<int,83> f,g;f.fill(-1);g.fill(-1);int b=a,k=0,eq=0;
    for(;b<hi;b++){int x=S[i][b],y=S[j][b+d];if((f[x]!=-1&&f[x]!=y)||(g[y]!=-1&&g[y]!=x))break;if(f[x]==-1)k++;f[x]=y;g[y]=x;eq+=x==y;}
    int L=b-a;if(b!=previous&&L>=24&&L-k>=3&&eq*4<=L)Hs.push_back({i,j,a,a+d,L,L-k});previous=b;
   }
  }
  vector<int> cross,same;vector<vector<int>> masks(5,vector<int>(1027));int offsets[9];offsets[0]=0;for(int i=1;i<9;i++)offsets[i]=offsets[i-1]+S[i-1].size();
  for(auto h:Hs){if(h.i==h.j){same.push_back(h.L*h.s);continue;}cross.push_back(h.L*h.s);
   bool keep[5]={h.L*h.s>=97,h.L*h.s>=300,h.L>=32&&h.L*h.s>=97,h.L>=40,h.L<32};
   for(int z=0;z<5;z++)if(keep[z])for(int t=0;t<h.L;t++){masks[z][offsets[h.i]+h.a+t]=1;masks[z][offsets[h.j]+h.b+t]=1;}
  }
  sort(cross.rbegin(),cross.rend());sort(same.rbegin(),same.rend());
  auto top=[](const vector<int>&a,int k){return accumulate(a.begin(),a.begin()+min(k,(int)a.size()),0.0);};
  double c[5];for(int z=0;z<5;z++)c[z]=accumulate(masks[z].begin(),masks[z].end(),0.0);
  // Unthresholded >=24 coverage separately, since score97 can reject L24,s3.
  vector<int> all(1027);for(auto h:Hs)if(h.i!=h.j)for(int t=0;t<h.L;t++){all[offsets[h.i]+h.a+t]=1;all[offsets[h.j]+h.b+t]=1;}
  double c24=accumulate(all.begin(),all.end(),0.0);
  cout<<c[0]<<' '<<c[1]<<' '<<c[2]<<' '<<top(cross,1)<<' '<<top(cross,8)<<' '<<top(cross,8)-(double)co/so*top(same,8)<<' '<<c[3]/max(1.,c24)<<' '<<c[3]-.5*c[4]<<'\n';
 }
}
