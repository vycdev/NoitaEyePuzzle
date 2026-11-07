// Exact arbitrary-label Trithemius puzzle consumer. One thread, no scores.
#include <array>
#include <algorithm>
#include <chrono>
#include <functional>
#include <numeric>
#include <vector>
using namespace std;using Bits=unsigned __int128;
static int modpow(int x,int e){int y=1;for(;e;e>>=1,x=x*x%83)if(e&1)y=y*x%83;return y;}
static int chart(int b,int x){if(!b)return x;int e=2*b+1;while(gcd(e,82)!=1)++e;return (modpow((x+3*b)%83,e)+b*b)%83;}
static bool match(const array<Bits,83>&D,array<int,83>&site){
 array<int,83>owner;owner.fill(-1);site.fill(-1);array<int,83>order; iota(order.begin(),order.end(),0);
 auto count=[](Bits x){return __builtin_popcountll((unsigned long long)x)+__builtin_popcountll((unsigned long long)(x>>64));};
 stable_sort(order.begin(),order.end(),[&](int a,int b){return count(D[a])<count(D[b]);});
 function<bool(int,array<bool,83>&)>visit=[&](int g,array<bool,83>&seen){for(int x=0;x<83;x++)if((D[g]>>x&1)&&!seen[x]){seen[x]=true;if(owner[x]<0||visit(owner[x],seen)){owner[x]=g;site[g]=x;return true;}}return false;};
 for(int g:order){array<bool,83>seen{};if(!visit(g,seen))return false;}return true;
}
extern "C" int sd1151_solve(const int*ct,const int*lens,int nb,int poly,int A,double seconds,int*coeff,int*sigma,int*pt,int*tested,int*last_direct_death){
 auto start=chrono::steady_clock::now();Bits full=((Bits)1<<83)-1;Bits masks[10][83]{};int C[9][83];for(int b=0;b<9;b++)for(int x=0;x<83;x++)C[b][x]=chart(b,x);
 for(int tag=0;tag<10;tag++)for(int h=0;h<83;h++)for(int a=0;a<A;a++){int z=(a+h)%83;int x=tag==0?z:C[tag-1][z];masks[tag][h]|=(Bits)1<<x;}
 int total=accumulate(lens,lens+nb,0);int t2[83],t3[83];for(int t=0;t<83;t++){t2[t]=t*t%83;t3[t]=t2[t]*t%83;}vector<int>bs,ts;for(int b=0;b<nb;b++)for(int t=0;t<lens[b];t++){bs.push_back(b);ts.push_back(t);}
 *tested=0;*last_direct_death=0;
 for(int u=1;u<=(poly?82:1);u++)for(int v=0;v<=(poly?82:0);v++)for(int w=0;w<=(poly?82:0);w++){
  if(((*tested)&1023)==0&&seconds>0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds)return 2;
  ++*tested;array<int,83>h;h.fill(-1);
  array<Bits,83>D;D.fill(full);bool ok=true;int death=total+1;
  for(int i=0;i<total;i++){int tag=ts[i]<49?0:bs[i]+1;int r=ts[i]%83;if(h[r]<0)h[r]=(u*r+v*t2[r]+w*t3[r])%83;D[ct[i]]&=masks[tag][h[r]];if(!D[ct[i]]){ok=false;death=i+1;break;}}
  *last_direct_death=max(*last_direct_death,death);if(!ok)continue;
  array<int,83>site;if(!match(D,site))continue;
  for(int g=0;g<83;g++)sigma[site[g]]=g;
  for(int i=0;i<total;i++){int x=site[ct[i]];int raw=x;if(ts[i]>=49){raw=0;while(C[bs[i]][raw]!=x)++raw;}pt[i]=(raw-h[ts[i]%83]+83)%83;if(pt[i]>=A)return -2;}
  coeff[0]=u;coeff[1]=v;coeff[2]=w;return 1;
 }
 return 0;
}
