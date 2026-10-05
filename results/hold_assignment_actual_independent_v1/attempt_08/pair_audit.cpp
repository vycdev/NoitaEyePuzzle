#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <tuple>
#include <vector>
using namespace std;
struct Item { int hold,n,target; vector<int> labels; vector<vector<int>> times; };
static int popcount_u(unsigned x){return __builtin_popcount(x);}
int solve(const Item& in, vector<int>& designated){
  int n=in.n, k=min(8,n), full=(1<<k)-1;
  vector<int> order(n); iota(order.begin(),order.end(),0);
  sort(order.begin(),order.end(),[&](int a,int b){
    if(in.times[a].size()!=in.times[b].size())return in.times[a].size()>in.times[b].size();
    return in.labels[a]<in.labels[b];
  });
  designated.clear(); for(int i=0;i<k;i++)designated.push_back(in.labels[order[i]]);
  vector<vector<int>> costs(n+1,vector<int>(1<<k,-1));
  vector<vector<int>> residueSize(n+1,vector<int>(n));
  for(int L=1;L<=n;L++){
    vector<vector<unsigned char>> sets(k,vector<unsigned char>(L));
    vector<int> sizes(k);
    for(int i=0;i<n;i++){
      vector<unsigned char> seen(L);
      for(int t:in.times[i])seen[t%L]=1;
      residueSize[L][i]=accumulate(seen.begin(),seen.end(),0);
    }
    for(int i=0;i<k;i++){
      int idx=order[i];
      for(int t:in.times[idx])sets[i][t%L]=1;
      sizes[i]=accumulate(sets[i].begin(),sets[i].end(),0);
    }
    vector<vector<int>> pairmax(k,vector<int>(k));
    for(int i=0;i<k;i++)for(int j=i+1;j<k;j++){
      int best=0;
      for(int d=1;d<L;d++){
        int common=0;
        for(int r=0;r<L;r++)if(sets[i][r]&&sets[j][(r+d)%L])common++;
        best=max(best,common);
      }
      pairmax[i][j]=pairmax[j][i]=best;
    }
    vector<int> incidence(1<<k), pairSum(1<<k), largest(1<<k), floor(1<<k);
    for(int mask=1;mask<=full;mask++){
      int bit=mask&-mask, i=__builtin_ctz((unsigned)bit), prev=mask^bit;
      incidence[mask]=incidence[prev]+sizes[i];
      largest[mask]=max(largest[prev],sizes[i]);
      int add=0;for(int j=0;j<k;j++)if(prev>>j&1)add+=pairmax[i][j];
      pairSum[mask]=pairSum[prev]+add;
      int I=incidence[mask];
      if(I){int den=I+2*pairSum[mask];floor[mask]=max(largest[mask],(I*I+den-1)/den);}
    }
    vector<int> rest;
    for(int i=k;i<n;i++)rest.push_back(residueSize[L][order[i]]);
    sort(rest.begin(),rest.end());
    for(int mask=0;mask<=full;mask++){
      int h=popcount_u((unsigned)mask), q=L-h;
      if(h>L||q>(int)rest.size())continue;
      int restCost=q?rest[q-1]:0;
      costs[L][mask]=max(floor[mask],restCost);
    }
  }
  int target=in.target, inf=target;
  vector<vector<int>> dp(n+1,vector<int>(1<<k,inf)); dp[0][0]=0;
  for(int covered=0;covered<n;covered++)for(int mask=0;mask<=full;mask++){
    int val=dp[covered][mask];if(val>=target)continue;
    int avail=full^mask;
    for(int sub=avail;;sub=(sub-1)&avail){
      int h=popcount_u((unsigned)sub);
      for(int L=max(1,h);L<=n-covered;L++){
        int c=costs[L][sub];if(c<0)continue;
        int cand=min(target,val+c);int& slot=dp[covered+L][mask|sub];if(cand<slot)slot=cand;
      }
      if(sub==0)break;
    }
  }
  return dp[n][full];
}
int main(){ios::sync_with_stdio(false);cin.tie(nullptr);int count;if(!(cin>>count))return 2;
  for(int z=0;z<count;z++){
    Item x;cin>>x.hold>>x.n>>x.target; x.labels.resize(x.n);x.times.resize(x.n);
    for(int i=0;i<x.n;i++){int m;cin>>x.labels[i]>>m;x.times[i].resize(m);for(int& t:x.times[i])cin>>t;}
    vector<int> des;int value=solve(x,des);cout<<x.hold<<' '<<value<<' '<<des.size();for(int q:des)cout<<' '<<q;cout<<'\n';
  }
}
