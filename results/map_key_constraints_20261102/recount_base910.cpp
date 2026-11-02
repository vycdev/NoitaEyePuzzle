#include <algorithm>
#include <cstring>
#include <string>
#include <vector>
using namespace std;using U=__uint128_t;
static string dec(U n){if(!n)return "0";string s;while(n){s+=char('0'+n%10);n/=10;}reverse(s.begin(),s.end());return s;}
// Positive site-type DP, without signed partitions, union-mask recurrence,
// or any call to production signed908.
extern "C" int recount908(int ns,const int*types,const int*pos,const int*neg,int m,char*out){
 if(m>14)return 1;int full=1<<m;vector<int>bits(full);for(int s=1;s<full;s++)bits[s]=bits[s&(s-1)]+1;
 for(int r=0;r<ns;r++){
  vector<U>dp(full);dp[0]=1;
  for(int z=0;z<32;z++){
   int n=types[r*32+z],allow=0;if(!n)continue;
   for(int j=0;j<m;j++)if((z&pos[j])==pos[j]&&!(z&neg[j]))allow|=1<<j;
   if(!allow)continue;vector<U>next=dp;U fall[15];fall[0]=1;for(int j=1;j<=m;j++)fall[j]=j<=n?fall[j-1]*(n-j+1):0;
   for(int assigned=0;assigned<full;assigned++)if(dp[assigned]){
    int avail=allow&~assigned;
    for(int sub=avail;sub;sub=(sub-1)&avail)if(fall[bits[sub]])next[assigned|sub]+=dp[assigned]*fall[bits[sub]];
   }dp.swap(next);
  }
  string s=dec(dp.back());if(s.size()>=48)return 2;memset(out+r*48,0,48);memcpy(out+r*48,s.data(),s.size());
 }return 0;
}
