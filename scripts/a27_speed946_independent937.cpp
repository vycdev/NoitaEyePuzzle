// Independent step937 B2 enumerator. No production includes or linked code.
// Exhaust all four free keyword digits, then all affine maps not already
// contradicted by physical legality of one of the first four emissions.
#include <algorithm>
#include <array>
#include <cstdint>
#include <numeric>
#include <vector>
using namespace std;
using CB=void(*)(const int*,int,int,const int*);
struct Pair {int p,q;};
static int bank[83],reader[27],regions[2][14],sizes[2]={14,13};
static int cols[720][6],routes[720][83],inverseRoutes[720][83];
static vector<Pair> reflection[27];
static const int lengths[9]={98,102,117,101,136,123,118,119,113};
static int offsets[9];
static int mod(int v,int n=83){v%=n;return v<0?v+n:v;}
static void setup(){
 fill(bank,bank+83,-1);for(int a=0;a<27;a++)bank[reader[a]=83*a/27]=a;
 for(int j=0;j<14;j++)regions[0][j]=reader[j];
 int k=0;for(int s=0;s<83&&k<13;s++)if(bank[s]<0)regions[1][k++]=s;
 offsets[0]=0;for(int b=1;b<9;b++)offsets[b]=offsets[b-1]+lengths[b-1];
 array<int,6> order={0,1,2,3,4,5};int r=0;
 do {copy(order.begin(),order.end(),cols[r]);int s=0;for(int j:order)for(int q=j;q<83;q+=6){routes[r][s]=q;inverseRoutes[r][q]=s;s++;}r++;}while(next_permutation(order.begin(),order.end()));
}
static int rankword(const int* w){
 int order[6]={0,1,2,3,4,5};stable_sort(order,order+6,[&](int a,int b){return w[a]<w[b];});
 int rank=0;const int factorial[6]={120,24,6,2,1,1};
 for(int i=0;i<6;i++){int smaller=0;for(int j=i+1;j<6;j++)smaller+=order[j]<order[i];rank+=smaller*factorial[i];}return rank;
}
static void actions(const int* w){
 for(int a=0;a<27;a++){
  reflection[a].clear();
  for(int region=0;region<2;region++){
   int n=sizes[region],count=0;bool used[14]={};
   for(int j=0;j<n&&count<3;j++){
    int x=(w[(a+1)%6]+j)%n,y=mod(a+w[a%6]-x,n);
    if(x==y||used[x]||used[y])continue;
    used[x]=used[y]=true;count++;reflection[a].push_back({regions[region][x],regions[region][y]});
   }
  }
 }
}
// A circular physical deck performs the frame advance by changing an origin,
// followed by the six literal card swaps. No lazy per-face path is used.
static bool physical(const int* input,int r,int mul,int off,int* output,bool encrypt){
 int initial[83];for(int s=0;s<83;s++)initial[s]=(mul*routes[r][s]+off)%83;
 for(int b=0;b<9;b++){
  int at[83],where[83],origin=0;copy(initial,initial+83,at);for(int s=0;s<83;s++)where[at[s]]=s;
  int* plain=encrypt?const_cast<int*>(input)+offsets[b]:output+offsets[b];
  for(int t=0;t<lengths[b];t++){
   int shift=0;for(int j=max(0,t-3);j<t;j++)shift+=plain[j]+1;
   if(encrypt)output[offsets[b]+t]=at[(reader[(plain[t]+shift)%27]+origin)%83];
   else {int site=mod(where[input[offsets[b]+t]]-origin);if(bank[site]<0)return false;plain[t]=mod(bank[site]-shift,27);}
   origin=(origin+1)%83;
   if(t>=3)for(auto pair:reflection[plain[t-3]]){
    int p=(pair.p+origin)%83,q=(pair.q+origin)%83;
    swap(at[p],at[q]);where[at[p]]=p;where[at[q]]=q;
   }
  }
 }
 return true;
}
extern "C" int physical937(const int* input,const int* w,int m,int o,int* output,int encrypt){setup();actions(w);return physical(input,rankword(w),m,o,output,encrypt);}
extern "C" int enumerate937(const int* cipher,const int* fixed,CB receive,uint64_t* stats,int* labelout){
 setup();fill(stats,stats+6,0);vector<array<int,2>> labels[720];int inverse[83]={};
 for(int m=1;m<83;m++)for(int k=1;k<83;k++)if(m*k%83==1)inverse[m]=k;
 // Legality only: reset physical card sites and advance frame 0,1,2,3.
 for(int r=0;r<720;r++)for(int m=1;m<83;m++)for(int o=0;o<83;o++){
  bool legal=true;stats[0]++;
  for(int b=0;b<9&&legal;b++)for(int t=0;t<4;t++){
   int face=cipher[offsets[b]+t],site=inverseRoutes[r][mod(inverse[m]*(face-o))];
   if(bank[mod(site-t)]<0){legal=false;break;}
  }
  if(legal){int j=3*stats[1]++;labelout[j]=r;labelout[j+1]=m;labelout[j+2]=o;labels[r].push_back({m,o});}
 }
 int w[6];for(int j=0;j<6;j++)w[j]=fixed[j];
 int free[6],nfree=0;for(int j=0;j<6;j++)if(w[j]<0)free[nfree++]=j;
 uint64_t total=1;for(int j=0;j<nfree;j++)total*=27;
 for(uint64_t index=0;index<total;index++){
  uint64_t digits=index;for(int j=nfree-1;j>=0;j--){w[free[j]]=digits%27;digits/=27;}stats[2]++;
  int r=rankword(w);if(labels[r].empty())continue;actions(w);
  for(auto affine:labels[r]){
   stats[3]++;int plain[1027],reencoded[1027];
   if(!physical(cipher,r,affine[0],affine[1],plain,false))continue;
   stats[4]++;physical(plain,r,affine[0],affine[1],reencoded,true);
   if(!equal(reencoded,reencoded+1027,cipher))return -1;
   stats[5]++;receive(w,affine[0],affine[1],plain);
  }
 }
 return 0;
}
