#include <algorithm>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <queue>
using namespace std;
using I=__int128_t;
static string dec(I n){if(n==0)return "0";string s;while(n){s+=char('0'+n%10);n/=10;}reverse(s.begin(),s.end());return s;}
struct Flow {
 struct E{int to,rev,cap;};vector<vector<E>>g;
 Flow(int n):g(n){}
 void add(int a,int b,int c){g[a].push_back({b,int(g[b].size()),c});g[b].push_back({a,int(g[a].size())-1,0});}
 int solve(int s,int t){int out=0;for(;;){vector<int>p(g.size(),-1),e(g.size());queue<int>q;q.push(s);p[s]=s;
  while(!q.empty()&&p[t]<0){int a=q.front();q.pop();for(int j=0;j<int(g[a].size());j++){auto z=g[a][j];if(z.cap&&p[z.to]<0){p[z.to]=a;e[z.to]=j;q.push(z.to);}}}
  if(p[t]<0)return out;int f=10000;for(int a=t;a!=s;a=p[a])f=min(f,g[p[a]][e[a]].cap);
  for(int a=t;a!=s;a=p[a]){auto &z=g[p[a]][e[a]];z.cap-=f;g[a][z.rev].cap+=f;}out+=f;
 }}};
extern "C" int count905(int ns,const int*types,const int*req,int m,int exact,char*out,unsigned char*exists){
 if(exact&&m>10)return 1;
 vector<int>uni,sz;vector<I>coeff;int full=1<<min(m,10);
 if(exact){uni.resize(full);sz.resize(full);coeff.resize(full);I fac[11];fac[0]=1;for(int j=1;j<=10;j++)fac[j]=fac[j-1]*j;
  for(int b=1;b<full;b++){int bit=__builtin_ctz((unsigned)b),rest=b&(b-1);uni[b]=uni[rest]|req[bit];sz[b]=sz[rest]+1;coeff[b]=(sz[b]%2?1:-1)*fac[sz[b]-1];}}
 vector<int>masks,counts;for(int j=0;j<m;j++){auto it=find(masks.begin(),masks.end(),req[j]);if(it==masks.end()){masks.push_back(req[j]);counts.push_back(1);}else counts[it-masks.begin()]++;}
 for(int r=0;r<ns;r++){
  const int*n=types+r*32;I ans=0;
  if(exact){I dom[32]={};for(int a=1;a<32;a++)for(int b=1;b<32;b++)if((a&b)==a)dom[a]+=n[b];
   vector<I>dp(full);dp[0]=1;for(int b=1;b<full;b++){int pivot=b&-b,remain=b^pivot;for(int v=remain;;v=(v-1)&remain){int sub=v|pivot;dp[b]+=coeff[sub]*dom[uni[sub]]*dp[b^sub];if(v==0)break;}}
   ans=dp.back();if(ans<0)return 2;exists[r]=ans>0;
  }else{int ng=masks.size(),t=ng+33;Flow f(t+1);for(int a=0;a<ng;a++){f.add(0,a+1,counts[a]);for(int b=1;b<32;b++)if(n[b]&&(masks[a]&b)==masks[a])f.add(a+1,ng+b,1000);}for(int b=1;b<32;b++)if(n[b])f.add(ng+b,t,n[b]);exists[r]=f.solve(0,t)==m;}
  string s=dec(ans);if(s.size()>=40)return 3;memset(out+r*40,0,40);memcpy(out+r*40,s.data(),s.size());
 }
 return 0;
}
// Independent exhaustive control: explicitly visits every deck, bank and origin.
extern "C" uint64_t brute905(int N,int A,int k,const int*req,int m){
 vector<int>deck(N);for(int i=0;i<N;i++)deck[i]=i;uint64_t out=0;
 do{for(int bank=0;bank<(1<<N);bank++){if(__builtin_popcount((unsigned)bank)!=A)continue;bool legal=true;for(int p=0;p<N;p++)if((bank>>p&1)&&(bank>>((p+1)%N)&1))legal=false;if(!legal)continue;
  for(int origin=0;origin<A;origin++){bool ok=true;for(int c=0;c<m&&ok;c++)for(int t=0;t<k;t++)if(req[c]>>t&1)if(!(bank>>((deck[c]-t+N)%N)&1))ok=false;out+=ok;}
 }}while(next_permutation(deck.begin(),deck.end()));return out;
}
