// Independent exhaustive physical-key loops. No producer solver or search code.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int main(){
 int n;if(!(cin>>n)||n<3||n>7)return 2; int c[9][11];for(auto &row:c)for(int &v:row)if(!(cin>>v))return 2;
 vector<array<int,2>> swaps;for(int x=0;x<n;x++)for(int y=x+1;y<n;y++)swaps.push_back({x,y});
 vector<int>S(n);iota(S.begin(),S.end(),0); uint64_t bases=0,triples=0,decoded=0,treepass=0;
 const int pref[36]={5,5,1,1,1,1,1,1,5,1,1,1,1,1,1,1,1,1,1,1,1,2,2,2,2,2,2,3,3,3,2,2,2,4,4,4};
 do { for(int r1=0;r1<n;r1++)for(int r2=0;r2<n;r2++) {int R[3]={c[0][0],r1,r2}; if(R[0]==r1||R[0]==r2||r1==r2)continue; ++bases;
 vector<int> legal[3];for(int a=0;a<3;a++)for(int t=0;t<(int)swaps.size();t++){auto [x,y]=swaps[t];bool ok=true;for(int b=0;b<3;b++){int z=R[b];if(z==x)z=y;else if(z==y)z=x;if(S[z]==R[a])ok=false;}if(ok)legal[a].push_back(t);}
 for(int t0:legal[0])for(int t1:legal[1])for(int t2:legal[2]) {++triples;int T[3]={t0,t1,t2};int text[9][11];bool ok=true;int high=-1;
 for(int b=0;b<9&&ok;b++){int D[7];iota(D,D+n,0);for(int k=0;k<11;k++){int a=0;while(a<3&&D[R[a]]!=c[b][k])++a;if(a==3||a>high+1){ok=false;break;}high=max(high,a);text[b][k]=a;int x=swaps[T[a]][0],y=swaps[T[a]][1],nd[7];for(int j=0;j<n;j++){int z=j;if(z==x)z=y;else if(z==y)z=x;nd[j]=D[S[z]];}copy(nd,nd+n,D);}}
 if(!ok)continue; ++decoded;int ix=0;for(int b=0;b<9&&ok;b++)for(int d=b+1;d<9;d++){int l=0;while(l<11&&text[b][l]==text[d][l])l++;if(l!=pref[ix++]){ok=false;break;}}if(!ok)continue; ++treepass;
 // All recorded witnesses are independently re-encrypted by reverse lookup.
 for(int b=0;b<9;b++){int D[7];iota(D,D+n,0);for(int k=0;k<11;k++){int a=text[b][k];if(D[R[a]]!=c[b][k])return 3;int x=swaps[T[a]][0],y=swaps[T[a]][1],nd[7];for(int j=0;j<n;j++){int z=j;if(z==x)z=y;else if(z==y)z=x;nd[j]=D[S[z]];}copy(nd,nd+n,D);}}
 for(int v:R)cout<<v<<' ';for(int v:S)cout<<v<<' ';for(int v:T)cout<<v<<' ';for(auto &row:text)for(int v:row)cout<<v;cout<<'\n';
 }
 }}while(next_permutation(S.begin(),S.end()));
 cerr<<"bases "<<bases<<" triples "<<triples<<" decoded "<<decoded<<" tree "<<treepass<<" complete 1\n";
}
