// Independent step923 counter: literal physical decks, own rule expansion,
// nondecreasing value catalogues with explicit stable-order validation.
// No production search/action code is included. Warmup checker is independent919.
#include <algorithm>
#include <array>
#include <vector>
#include <string>
#include <chrono>
#include <functional>
#include <numeric>
#include <cstdint>
using namespace std;
static int AA,RR,rd[30],bn[83],starts[9];
static const int lengths923[9]={98,102,117,101,136,123,118,119,113};
static vector<unsigned char> action923;
static int codeind(const int*w){return (((((w[0]%3)*3+w[1]%3)*3+w[2]%3)*4+w[3]%4)*4+w[4]%4)*4+w[5]%4;}
static vector<int> arrangement(int n,int a,const int*w){
 vector<int> list;for(int j=0;j<n;j++)list.push_back(j);int s=a+w[a%6];
 if(RR==0){vector<array<int,3>> ranks;for(int j=0;j<n;j++)ranks.push_back({gcd(j+1,s+1),(j+w[(a+1)%6])%n,j});sort(ranks.begin(),ranks.end());list.clear();for(auto r:ranks)list.push_back(r[2]);}
 if(RR==1){for(int t=0;t<=s%12;t++){vector<int> old=list;for(int j=0,k=0;j<(n+1)/2;j++){list[k++]=old[j];if(j+(n+1)/2<n)list[k++]=old[j+(n+1)/2];}}}
 if(RR==2){for(int turn=0;turn<3;turn++){int marker[2]={n-2,n-1},step[2]={1+(a+w[turn])%3,1+(a+w[turn+3])%4};for(int h=0;h<2;h++){int old=find(list.begin(),list.end(),marker[h])-list.begin();vector<int> rest;for(int v:list)if(v!=marker[h])rest.push_back(v);int at=(old+step[h])%(n-1);list.clear();for(int j=0;j<n;j++){if(j==at)list.push_back(marker[h]);else{list.push_back(rest[0]);rest.erase(rest.begin());}}}int left=0,right=0;for(int j=0,seen=0;j<n;j++)if(list[j]>=n-2){if(!seen++)left=j;else right=j;}vector<int> old=list;list.clear();for(int j=right+1;j<n;j++)list.push_back(old[j]);for(int j=left;j<=right;j++)list.push_back(old[j]);for(int j=0;j<left;j++)list.push_back(old[j]);}}
 if(RR==3){int m=n+(n&1);vector<int> row={0};for(int j=0;j<m-1;j++)row.push_back(1+(s+j)%(m-1));list.clear();for(int j=0;j<m/2;j++){int x=row[j],y=row[m-1-j];if(x==n||y==n)continue;list.push_back(x);list.push_back(y);}for(int j=0;j<n;j++)if(find(list.begin(),list.end(),j)==list.end())list.push_back(j);}
 if(RR==4){vector<pair<int,int>> ranks;for(int j=0;j<n;j++){int x=j^((s+w[0])&15),rank=0;for(int b=0;b<4;b++)if(x&(1<<b))rank+=1<<(3-b);ranks.push_back({rank,j});}sort(ranks.begin(),ranks.end());list.clear();for(auto r:ranks)list.push_back(r.second);}
 return list;
}
static void buildpull(int a,const int*w,unsigned char*out){
 int trans[83];iota(trans,trans+83,0);vector<int> region[2];for(int j=0;j<14;j++)region[0].push_back(rd[j]);for(int j=0;j<83&&region[1].size()<13;j++)if(bn[j]<0)region[1].push_back(j);
 for(auto sites:region){vector<int> seq;if(RR==5){int n=sites.size();bool used[14]={};for(int j=0;j<n;j++){int u=(w[(a+1)%6]+j)%n,v=(a+w[a%6]-u)%n;if(v<0)v+=n;if(u==v||used[u]||used[v])continue;seq.push_back(u);seq.push_back(v);used[u]=used[v]=true;}for(int j=0;j<n;j++)if(!used[j])seq.push_back(j);}else seq=arrangement(sites.size(),a,w);for(int k=0;k<3;k++){int u=sites[seq[2*k]],v=sites[seq[2*k+1]];trans[u]=v;trans[v]=u;}}
 for(int j=0;j<83;j++)out[j]=(trans[j]+1)%83;
}
extern "C" void initind923(int A,int rule){
 AA=A;RR=rule;fill(bn,bn+83,-1);for(int j=0;j<A;j++)bn[rd[j]=83*j/A]=j;starts[0]=0;for(int j=1;j<9;j++)starts[j]=starts[j-1]+lengths923[j-1];
 if(rule==2){action923.resize(12*1728*83);for(int a=0;a<12;a++)for(int c=0;c<1728;c++){int w[6],v=c;for(int j=5;j>=0;j--){int d=j<3?3:4;w[j]=v%d;v/=d;}buildpull(a,w,&action923[(a*1728+c)*83]);}}
 else{action923.resize(A*A*A*83);for(int a=0;a<A;a++)for(int x=0;x<A;x++)for(int y=0;y<A;y++){int w[6]={};w[a%6]=x;if(rule==4){if(a%6==0&&x!=y)continue;w[0]=y;}else w[(a+1)%6]=y;buildpull(a,w,&action923[((a*A+x)*A+y)*83]);}}
}
static const unsigned char* pullind(int a,const int*w){int ix=RR==2?(a%12)*1728+codeind(w):(a*AA+w[a%6])*AA+w[RR==4?0:(a+1)%6];return &action923[83*ix];}
static bool physicalind(const int*c,const int*kn,const int*w,const int*cols,int mul,int off,int*pt){
 int initial[83],at=0;for(int j=0;j<6;j++)for(int x=cols[j];x<83;x+=6)initial[at++]=(mul*x+off)%83;
 for(int b=0;b<9;b++){int deck[83],text[136];copy(initial,initial+83,deck);for(int t=0;t<lengths923[b];t++){
  int site=find(deck,deck+83,c[starts[b]+t])-deck;if(site==83||bn[site]<0)return false;int shift=0;for(int j=max(0,t-3);j<t;j++)shift+=text[j]+1;int a=(bn[site]-shift)%AA;if(a<0)a+=AA;text[t]=a;pt[starts[b]+t]=a;if(kn&&kn[starts[b]+t]>=0&&a!=kn[starts[b]+t])return false;
  int next[83];if(t<3){for(int p=0;p<83;p++)next[p]=deck[(p+1)%83];}else{auto pull=pullind(text[t-3],w);for(int p=0;p<83;p++)next[p]=deck[pull[p]];}copy(next,next+83,deck);
 }}return true;
}

typedef void (*emit926_t)(const int*,int,int,const int*);
extern "C" int count926(const int*c,const int*labels,int nl,int domain,const int*fixed,emit926_t emit,uint64_t*stats){
 vector<array<int,6>> routes;array<int,6> cols={0,1,2,3,4,5};do{routes.push_back(cols);}while(next_permutation(cols.begin(),cols.end()));
 uint64_t tested=0,hits=0;int w[6],values[6],pt[1027];
 for(int li=0;li<nl;li++){auto route=routes[labels[3*li]];function<void(int,int)> grow=[&](int depth,int lo){
  if(depth<6){for(int v=lo;v<domain;v++){values[depth]=v;grow(depth+1,v);}return;}
  for(int j=0;j<6;j++)w[route[j]]=values[j];
  for(int j=1;j<6;j++)if(values[j]==values[j-1]&&route[j]<route[j-1])return;
  for(int j=0;j<6;j++)if(fixed[j]>=0&&fixed[j]!=w[j])return;
  tested++;if(physicalind(c,nullptr,w,route.data(),labels[3*li+1],labels[3*li+2],pt)){hits++;if(emit)emit(w,labels[3*li+1],labels[3*li+2],pt);}
 };grow(0,0);}
 stats[0]=tested;stats[1]=hits;return hits;
}
