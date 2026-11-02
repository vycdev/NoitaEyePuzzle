#include <algorithm>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
using namespace std;
using I=__int128_t;
static string dec908(I n){if(!n)return "0";string s;while(n){s+=char('0'+n%10);n/=10;}reverse(s.begin(),s.end());return s;}
extern "C" int signed908(int ns,const int*types,const int*pos,const int*neg,int m,char*out){
 if(m>14)return 1; int full=1<<m;vector<int>up(full),un(full),sz(full);vector<I>coef(full);I f[15];f[0]=1;for(int j=1;j<15;j++)f[j]=f[j-1]*j;
 for(int b=1;b<full;b++){int bit=__builtin_ctz((unsigned)b),rest=b&(b-1);up[b]=up[rest]|pos[bit];un[b]=un[rest]|neg[bit];sz[b]=sz[rest]+1;coef[b]=(sz[b]%2?1:-1)*f[sz[b]-1];}
 for(int r=0;r<ns;r++){
  const int*n=types+32*r;I dom[32][32]={};
  for(int p=0;p<32;p++)for(int v=0;v<32;v++)if(!(p&v))for(int z=0;z<32;z++)if((z&p)==p&&!(z&v))dom[p][v]+=n[z];
  vector<I>dp(full);dp[0]=1;
  for(int b=1;b<full;b++){int pivot=b&-b,rem=b^pivot;for(int v=rem;;v=(v-1)&rem){int sub=v|pivot;dp[b]+=coef[sub]*dom[up[sub]][un[sub]]*dp[b^sub];if(!v)break;}}
  I ans=dp.back();if(ans<0)return 2;string s=dec908(ans);if(s.size()>=48)return 3;memset(out+r*48,0,48);memcpy(out+r*48,s.data(),s.size());
 }return 0;
}
// Separate literal oracle: all N! label permutations, every independent bank,
// every origin. No gap histogram or partition recurrence is used.
extern "C" uint64_t toy908(int N,int A,const int*pos,const int*neg,int m,int H,const uint64_t*late){
 if(N>9||m>N)return UINT64_MAX;vector<int>loc(N);for(int p=0;p<N;p++)loc[p]=p;uint64_t out=0;
 do{for(int R=0;R<(1<<N);R++){
  if(__builtin_popcount((unsigned)R)!=A)continue;bool legal=true;
  for(int p=0;p<N;p++)if((R>>p&1)&&(R>>((p+1)%N)&1)){legal=false;break;}if(!legal)continue;
  for(int c=0;c<m&&legal;c++){
   int word=0;for(int t=0;t<5;t++)if(R>>((loc[c]-t+N)%N)&1)word|=1<<t;
   if((word&pos[c])!=pos[c]||(word&neg[c])){legal=false;break;}
   for(int t=0;t<N;t++)if((late[c]>>t&1)&&loc[c]>=H+t&&!(R>>(loc[c]-t)&1)){legal=false;break;}
  }
  if(legal)out+=A;
 }}while(next_permutation(loc.begin(),loc.end()));return out;
}
extern "C" uint64_t cross908(uint64_t*checked){
 const int N=5,A=2,len=7;*checked=0;uint64_t failures=0;
 for(int R=0;R<(1<<N);R++){
  if(__builtin_popcount((unsigned)R)!=A)continue;bool ok=true;for(int p=0;p<N;p++)if((R>>p&1)&&(R>>((p+1)%N)&1))ok=false;if(!ok)continue;
  vector<int>bank,other;for(int p=0;p<N;p++)((R>>p&1)?bank:other).push_back(p);
  vector<vector<int>>rows;vector<int>b=bank;
  do{vector<int>v=other;do{vector<int>T(N);for(int p=0;p<N;p++)T[p]=p;for(int j=0;j<A;j++)T[bank[j]]=b[j];for(int j=0;j<int(other.size());j++)T[other[j]]=v[j];for(int&p:T)p=(p+1)%N;rows.push_back(T);}while(next_permutation(v.begin(),v.end()));}while(next_permutation(b.begin(),b.end()));
  for(int origin=0;origin<A;origin++)for(auto&u:rows)for(auto&v:rows){
   int outs[1<<len][len];
   for(int w=0;w<(1<<len);w++){
    int D[N];for(int p=0;p<N;p++)D[p]=p;
    for(int t=0;t<len;t++){
     int a=(w>>t)&1,sh=0;for(int j=1;j<=3;j++)if(t>=j)sh+=((w>>(t-j))&1)+1;
     outs[w][t]=D[bank[(origin+a+sh)%A]];int next[N];
     for(int p=0;p<N;p++)next[p]=D[t<3?(p+1)%N:((((w>>(t-3))&1)==0)?u[p]:v[p])];for(int p=0;p<N;p++)D[p]=next[p];
    }
   }
   for(int x=0;x<(1<<len);x++)for(int y=x+1;y<(1<<len);y++){
    int f=__builtin_ctz((unsigned)(x^y));if(f>2)continue;(*checked)++;
    for(int t=f;t<=f+3;t++)if(outs[x][t]==outs[y][t+1]||outs[y][t]==outs[x][t+1]){failures++;break;}
   }
  }
 }return failures;
}
