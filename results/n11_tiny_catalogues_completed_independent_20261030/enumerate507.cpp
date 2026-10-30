// Step507 authored from the physical equations. Source-free complete support.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int main(){
 int n,a,b;if(!(cin>>n>>a>>b)||n<4||n>7||a<1||a>3)return 2;
 vector<vector<int>>ct(b);for(auto& row:ct){int l;cin>>l;row.resize(l);for(int& x:row){cin>>x;if(x<0||x>=n)return 2;}}
 if(ct.empty()||ct[0].empty())return 2;
 vector<array<int,2>>pairs;for(int x=0;x<n;x++)for(int y=x+1;y<n;y++)pairs.push_back({x,y});
 vector<int>S(n),R(a),T(a);iota(S.begin(),S.end(),0);uint64_t bases=0,keys=0,survivors=0,canonical_rejections=0,read_rejections=0,unused_rejections=0;
 do{
  vector<int>r(n);iota(r.begin(),r.end(),0);
  // Ordered reader tuples; the unused suffix is sorted only after decoding.
  auto readers=[&](auto&&self,int j)->void{
   if(j<a){for(int x=0;x<n;x++){if(j==0&&x!=ct[0][0])continue;bool seen=false;for(int k=0;k<j;k++)if(R[k]==x)seen=true;if(!seen){R[j]=x;self(self,j+1);}}return;}
   ++bases;vector<vector<int>>legal(a);vector<vector<array<int,7>>>U(a);
   for(int i=0;i<a;i++)for(int t=0;t<(int)pairs.size();t++){
    auto [x,y]=pairs[t];array<int,7>u{};for(int z=0;z<n;z++)u[z]=S[z==x?y:(z==y?x:z)];
    bool ok=true;for(int rb:R)if(u[rb]==R[i])ok=false;
    if(ok){legal[i].push_back(t);U[i].push_back(u);}
   }
   vector<int>choices(a);auto actions=[&](auto&&inner,int j)->void{
    if(j<a){for(int k=0;k<(int)legal[j].size();k++){choices[j]=k;T[j]=legal[j][k];inner(inner,j+1);}return;}
    ++keys;string flat;int high=-1;
    for(auto& row:ct){array<int,7>D{};iota(D.begin(),D.begin()+n,0);for(int c:row){
     int letter=0;while(letter<a&&D[R[letter]]!=c)++letter;
     if(letter==a){++read_rejections;return;}
     if(letter>high+1){++canonical_rejections;return;}
     high=max(high,letter);flat.push_back(char('0'+letter));array<int,7>next{};
     for(int x=0;x<n;x++)next[x]=D[U[letter][choices[letter]][x]];D=next;
    }}
    for(int j=high+2;j<a;j++)if(R[j-1]>R[j]){++unused_rejections;return;}
    ++survivors;cout<<flat<<'\t';for(int x:R)cout<<x;cout<<'\t';for(int x:S)cout<<x;cout<<'\t';
    for(int j=0;j<a;j++){if(j)cout<<',';cout<<T[j];}cout<<'\n';
   };actions(actions,0);
  };readers(readers,0);
 }while(next_permutation(S.begin(),S.end()));
 cerr<<"{\"complete\":true,\"bases\":"<<bases<<",\"legal_keys\":"<<keys<<",\"survivors\":"<<survivors<<",\"read_rejections\":"<<read_rejections<<",\"canonical_rejections\":"<<canonical_rejections<<",\"unused_rejections\":"<<unused_rejections<<"}\n";
}
