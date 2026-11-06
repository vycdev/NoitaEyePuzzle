// Independent physical-card decrypt AND encrypt audit of NAMEBEAM puzzle outputs.
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;
int main(){
 int n,a,b;if(!(cin>>n>>a>>b))return 2;vector<vector<int>>u(2,vector<int>(n));for(auto&v:u)for(int&x:v)cin>>x;
 vector<int>inverse(n),initial(n,-1);for(int&x:inverse)cin>>x;
 for(int glyph=0;glyph<n;glyph++){int site=inverse[glyph];if(site<0||site>=n||initial[site]!=-1)return 3;initial[site]=glyph;}
 long long chars=0;
 for(int body=0;body<b;body++){
  int len;cin>>len;vector<int>cipher(len),plain(len);for(int&x:cipher)cin>>x;for(int&x:plain)cin>>x;
  vector<int>cards=initial;
  for(int t=0;t<len;t++){
   int rank=int(find(cards.begin(),cards.end(),cipher[t])-cards.begin());if(rank>=a||rank!=plain[t])return 4;
   vector<int>moved(n);for(int site=0;site<n;site++)moved[site]=cards[u[rank%2][site]];cards=moved;
  }
  cards=initial;
  for(int t=0;t<len;t++){
   int rank=plain[t];if(rank<0||rank>=a||cards[rank]!=cipher[t])return 5;
   vector<int>moved(n);for(int site=0;site<n;site++)moved[site]=cards[u[rank%2][site]];cards=moved;chars++;
  }
 }
 if(!cin)return 6;cout<<chars<<'\n';return 0;
}
