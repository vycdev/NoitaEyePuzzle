// Exact known-prose feasibility diagnostic for the Noita H27 puzzle arm.
// Only the 27 source classes and a single free initial glyph naming vary.
#include <algorithm>
#include <array>
#include <chrono>
#include <functional>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int main(int argc,char**argv){double cap=atof(argv[1]);int n,A,K;cin>>n>>A>>K;vector<int>bank(A);for(int&v:bank)cin>>v;vector<vector<int>>U(K,vector<int>(n));for(auto&r:U)for(int&v:r)cin>>v;int B;cin>>B;vector<vector<int>>ct(B),pt(B);for(int b=0;b<B;b++){int l;cin>>l;ct[b].resize(l);pt[b].resize(l);for(int&v:ct[b])cin>>v;for(int&v:pt[b])cin>>v;}
 auto start=chrono::steady_clock::now();bool timeout=false,found=false;uint64_t nodes=0,conflicts=0;vector<int>answerH,answerD;struct S{vector<int>pos,inv,h,P;};S initial{vector<int>(n,-1),vector<int>(n,-1),vector<int>(A,-1),vector<int>(n)};iota(initial.P.begin(),initial.P.end(),0);
 function<void(int,int,S)>dfs=[&](int b,int t,S s){if(found||timeout)return;nodes++;if(nodes%1024==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap){timeout=true;return;}if(b==B){found=true;answerH=s.h;answerD=s.inv;return;}if(t==(int)ct[b].size()){iota(s.P.begin(),s.P.end(),0);dfs(b+1,0,s);return;}int a=pt[b][t],g=ct[b][t],x=s.P[bank[a]];if((s.pos[g]>=0&&s.pos[g]!=x)||(s.inv[x]>=0&&s.inv[x]!=g)){conflicts++;return;}s.pos[g]=x;s.inv[x]=g;
  for(int cl=0;cl<K&&!found&&!timeout;cl++){if(s.h[a]>=0&&s.h[a]!=cl)continue;S next=s;next.h[a]=cl;for(int j=0;j<n;j++)next.P[j]=s.P[U[cl][j]];dfs(b,t+1,next);}
 };dfs(0,0,initial);cout<<"{\"status\":\""<<(found?"SAT":timeout?"UNKNOWN":"EMPTY")<<"\",\"nodes\":"<<nodes<<",\"conflicts\":"<<conflicts<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
