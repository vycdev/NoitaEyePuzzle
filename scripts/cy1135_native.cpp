// Exact finite puzzle consumers. One thread; no files, networking or Eye reader.
#include <vector>
#include <array>
#include <algorithm>
#include <numeric>
#include <cstdint>
using namespace std;
extern "C" {
void cy_encode(int family,int n,int A,const int* p,const int* bank,const int* lens,int nb,const int* charts,int sw,int u,int v,const int* text,int* out){
 int at=0;
 for(int b=0;b<nb;b++){
  vector<int>d(n),tmp(n);iota(d.begin(),d.end(),0);int q=0;
  for(int t=0;t<lens[b];t++,at++){
   int a=text[at],z=family?d[bank[a]]:(q+bank[a])%n;
   int x=t<sw?z:charts[b*n+z];out[at]=(u*x+v)%n;
   if(family){for(int j=0;j<n;j++)tmp[j]=d[p[(a%2)*n+j]];d.swap(tmp);}else q=p[(a%2)*n+q];
  }
 }
}
// Deterministic full packet inverse; returns text or first failure position.
int cy_decode(int family,int n,int A,const int* p,const int* bank,const int* lens,int nb,const int* charts,int sw,int u,int v,const int* ct,int* text){
 vector<int>letters(n,-1),ic(nb*n),d(n),tmp(n),loc(n);
 for(int a=0;a<A;a++)letters[bank[a]]=a;
 for(int b=0;b<nb;b++)for(int j=0;j<n;j++)ic[b*n+charts[b*n+j]]=j;
 int ui=1;while(ui*u%n!=1)ui++;int at=0;
 for(int b=0;b<nb;b++){
  iota(d.begin(),d.end(),0);iota(loc.begin(),loc.end(),0);int q=0;
  for(int t=0;t<lens[b];t++,at++){
   int z=(ui*((ct[at]-v+n)%n))%n;if(t>=sw)z=ic[b*n+z];
   int r=family?loc[z]:(z-q+n)%n;int a=letters[r];if(a<0)return at;
   text[at]=a;
   if(family){for(int j=0;j<n;j++){tmp[j]=d[p[(a%2)*n+j]];loc[tmp[j]]=j;}d.swap(tmp);}else q=p[(a%2)*n+q];
  }
 }
 return -1;
}
// Precomputed parity-history trie. Every observed prefix has one source
// branch per key; missing cells use both actions and thus all physical paths.
struct Prefix {
 int n,A,H,family;vector<vector<int>> read;vector<vector<int>> deck;
 Prefix(int f,int nn,int aa,int h,const int*p,const int*bank):n(nn),A(aa),H(h),family(f){
  int count=(1<<H)-1;read.assign(count,vector<int>(n,-1));deck.assign(count,vector<int>(family?n:1));
  if(family)iota(deck[0].begin(),deck[0].end(),0);else deck[0][0]=0;
  for(int h=0;h<count;h++){
   for(int a=0;a<A;a++){int x=family?deck[h][bank[a]]:(deck[h][0]+bank[a])%n;read[h][x]=a;}
   if(2*h+2<count)for(int c=0;c<2;c++){
    if(family)for(int j=0;j<n;j++)deck[2*h+1+c][j]=deck[h][p[c*n+j]];
    else deck[2*h+1+c][0]=p[c*n+deck[h][0]];
   }
  }
 }
 bool exists(int h,int t,const int*x,int*word){
  if(t==H)return true;
  if(x[t]>=0){int a=read[h][x[t]];if(a<0)return false;word[t]=a;return exists(2*h+1+(a%2),t+1,x,word);}
  for(int c=0;c<2;c++){
   if(c>=A)continue;word[t]=c;if(exists(2*h+1+c,t+1,x,word))return true;
  }
  return false;
 }
};
// Returns every affine tuple in the ordered core; optional preallowed keys
// implement a preceding sound unordered screen without changing inversion.
int cy_prefix_keys(int family,int n,int A,const int* p,const int*bank,const int*ct,int H,const int*allowed,int*out,int*faildepth){
 Prefix pre(family,n,A,H,p,bank);int count=0,ki=0;vector<int>x(H),word(H);
 for(int u=1;u<n;u++)if(gcd(u,n)==1){int ui=1;while(ui*u%n!=1)ui++;
  for(int v=0;v<n;v++,ki++){
   if(allowed&&allowed[ki]==0)continue;
   for(int t=0;t<H;t++)x[t]=ct[t]<0?-1:(ui*((ct[t]-v+n)%n))%n;
   bool found=pre.exists(0,0,x.data(),word.data());
   if(found){out[2*count]=u;out[2*count+1]=v;count++;}
   if(faildepth){int h=0,t=0;for(;t<H;t++){if(x[t]<0)break;int a=pre.read[h][x[t]];if(a<0)break;h=2*h+1+a%2;}faildepth[ki]=found?H:t;}
  }
 }
 return count;
}
// Positive F witness search over all parity histories through3 clocks.
// A positive is exact; no lower-bound-only search can certify impossibility.
int cy_F(int family,int n,int A,const int*p,const int*bank,int*result){
 Prefix pre(family,n,A,4,p,bank);
 for(int t=0;t<3;t++)for(int x=0;x<n;x++){
  int h1=-1,h2=-1,a1=-1,a2=-1;
  for(int h=(1<<t)-1;h<(1<<(t+1))-1;h++)if(pre.read[h][x]>=0){h1=h;a1=pre.read[h][x];break;}
  for(int h=(1<<(t+1))-1;h<(1<<(t+2))-1;h++)if(pre.read[h][x]>=0){h2=h;a2=pre.read[h][x];break;}
  if(h1>=0&&h2>=0){result[0]=t;result[1]=x;result[2]=h1;result[3]=a1;result[4]=h2;result[5]=a2;return 1;}
 }
 return 0;
}
}
extern "C" int cy_F_finite(int n,int A,const int*p,const int*bank,int horizon,int*out){
 vector<vector<int>> words(n),previous(n);vector<bool>reachable(n,false),prevhas(n,false);reachable[0]=true;
 for(int t=0;t<horizon;t++){
  vector<vector<int>> layer(n);vector<bool>has(n,false);
  for(int q=0;q<n;q++)if(reachable[q])for(int a=0;a<A;a++){
   int z=(q+bank[a])%n;if(!has[z]){has[z]=true;layer[z]=words[q];layer[z].push_back(a);}
  }
  if(t)for(int z=0;z<n;z++)if(has[z]&&prevhas[z]){
   out[0]=t-1;out[1]=z;out[2]=previous[z].size();out[3]=layer[z].size();
   int j=4;for(int a:previous[z])out[j++]=a;for(int a:layer[z])out[j++]=a;return 1;
  }
  previous=layer;prevhas=has;vector<vector<int>>nw(n);vector<bool>nr(n,false);
  for(int q=0;q<n;q++)if(reachable[q])for(int a=0;a<min(2,A);a++){
   int z=p[a*n+q];if(!nr[z]){nr[z]=true;nw[z]=words[q];nw[z].push_back(a);}
  }
  words.swap(nw);reachable.swap(nr);
 }
 return 0;
}
