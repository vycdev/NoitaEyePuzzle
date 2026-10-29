#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;
using P=array<int,83>;
int main(){
 int n,a; cin>>n>>a; P base,deck; for(int&i:base)cin>>i; for(int&i:deck)cin>>i;
 vector<int> read(n); for(int&i:read)cin>>i;
 vector<P> act(n); for(auto &p:act)for(int&i:p)cin>>i;
 vector<vector<pair<int,int>>> factors(n,vector<pair<int,int>>(16)); for(auto &f:factors)for(auto &p:f)cin>>p.first>>p.second;
 vector<vector<int>> pt(9), original(9); for(int i=0;i<9;i++){int len;cin>>len;pt[i].resize(len);original[i].resize(len);for(int &x:pt[i])cin>>x;for(int &x:original[i])cin>>x;}
 auto construct=[&](int x,int y){P u=base;for(int j=0;j<16;j++){auto [p,q]=j?factors[a][j]:pair<int,int>{x,y};swap(u[p],u[q]);}return u;};
 auto construct2=[&](int x,int y){P u;for(int k=0;k<83;k++){int v=k;for(int j=15;j>=0;j--){auto [p,q]=j?factors[a][j]:pair<int,int>{x,y};if(v==p)v=q;else if(v==q)v=p;}u[k]=base[v];}return u;};
 auto encode=[&](){vector<vector<int>> out(9);for(int i=0;i<9;i++){P d=deck; for(int z:pt[i]){out[i].push_back(d[read[z]]); P next;for(int j=0;j<83;j++)next[j]=d[act[z][j]];d=next;}}return out;};
 auto observe=[&](const vector<vector<int>>&out){string s;for(int i=0;i<9;i++)for(int j=i+1;j<9;j++){int t=0,lim=min(pt[i].size(),pt[j].size());while(t<lim&&pt[i][t]==pt[j][t])t++;for(int l=1;l<=32;l++)s+=t+l<lim?(out[i][t+l]==out[j][t+l]?'1':'0'):'-';}return s;};
 auto delta=[&](){string s;for(int i=0;i<9;i++)for(int j=i+1;j<9;j++){P d;for(int k=0;k<83;k++)d[k]=k;int lim=min(pt[i].size(),pt[j].size()),t=0;while(t<lim&&pt[i][t]==pt[j][t])t++;int end=min(lim,t+33);string bits(32,'-');for(int k=0;k<end;k++){int z=pt[i][k],w=pt[j][k];if(k>t)bits[k-t-1]=(d[read[z]]==read[w]?'1':'0');P inv,next;for(int p=0;p<83;p++)inv[act[w][p]]=p;for(int p=0;p<83;p++)next[p]=inv[d[act[z][p]]];d=next;}s+=bits;}return s;};
 P saved=act[a];auto op=factors[a][0];assert(construct(op.first,op.second)==saved);assert(encode()==original);string target=observe(original);assert(delta()==target);
 set<P> unique;int legal=0;for(int x=0;x<83;x++)for(int y=x+1;y<83;y++){P u=construct(x,y);if(u!=construct2(x,y))return 2;bool ok=true;for(int r:read)if(u[r]==read[a])ok=false;if(!ok)continue;if(!unique.insert(u).second)return 3;legal++;act[a]=u;auto out=encode();string r=observe(out),d=delta();if(r!=d)return 4;cout<<x<<' '<<y<<' '<<(out==original)<<' '<<r<<'\n';} cerr<<"legal "<<legal<<" distinct "<<unique.size()<<"\n";
}
