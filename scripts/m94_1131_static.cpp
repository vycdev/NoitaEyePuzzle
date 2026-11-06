// Complete finite homophonic puzzle census. Source names are fixed A27 ranks.
#include <algorithm>
#include <chrono>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 int n,A,B,K;double cap;if(!(cin>>n>>A>>B>>K>>cap))return 2;
 vector<int>L(B);for(int&x:L)cin>>x;
 vector<vector<int>>ct(B);for(int b=0;b<B;b++){ct[b].resize(L[b]);for(int&x:ct[b])cin>>x;}
 vector<vector<vector<vector<int>>>> inv(K,vector<vector<vector<int>>>(B));
 for(int k=0;k<K;k++)for(int b=0;b<B;b++){inv[k][b].assign(L[b],vector<int>(n,-1));for(int t=0;t<L[b];t++)for(int a=0;a<A;a++){int s;cin>>s;if(s<0||s>=n||inv[k][b][t][s]>=0)return 3;inv[k][b][t][s]=a;}}
 auto start=chrono::steady_clock::now();long tested=0,keys=0;bool complete=true;cout<<"{\"solutions\":[";
 for(int k=0;k<K&&complete;k++)for(int u=1;u<n&&complete;u++)if(gcd(u,n)==1){int ui=0;for(int x=1;x<n;x++)if(u*x%n==1){ui=x;break;}
  for(int v=0;v<n;v++){
   if(tested%128==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){complete=false;break;}
   tested++;bool good=true;vector<vector<int>>pt(B);
   for(int b=0;b<B&&good;b++)for(int t=0;t<L[b];t++){
    int y=ct[b][t];if(y<0||y>=n){good=false;break;}int site=(ui*((y-v+n)%n))%n;int a=inv[k][b][t][site];if(a<0){good=false;break;}pt[b].push_back(a);
   }
   if(good){if(keys++)cout<<",";cout<<"{\"key\":["<<k<<","<<u<<","<<v<<"],\"plaintext\":[";for(int b=0;b<B;b++){if(b)cout<<",";cout<<"[";for(int t=0;t<L[b];t++){if(t)cout<<",";cout<<pt[b][t];}cout<<"]";}cout<<"]}";}
  }
 }
 cout<<"],\"status\":\""<<(complete?"COMPLETE":"CAPPED")<<"\",\"keys\":"<<keys<<",\"tested\":"<<tested<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
