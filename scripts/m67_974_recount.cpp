// Independent full-forward-deck recount. Complete word first; reversed bodies;
// no keyword trie, no prior-occurrence site cache, no production query.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <functional>
#include <vector>
using namespace std;
extern "C" int recount974(const int*ct,const int*lens,int B,int N,int A,int W,int K,const int*decks,const unsigned char*motion,int capacity,double cap,int*out,uint64_t*stats){
 vector<int>off(B+1);for(int b=0;b<B;b++)off[b+1]=off[b]+lens[b];int key[4];fill(key,key+4,-1);int wi=0;
 vector<unsigned char>forward(A*W*N);for(int a=0;a<A;a++)for(int w=0;w<W;w++)for(int p=0;p<N;p++)forward[(a*W+w)*N+motion[(a*W+w)*N+p]]=p;
 uint64_t nodes=0,covered=0,legal=0;bool stopped=false;auto start=chrono::steady_clock::now();
 auto weight=[&](){uint64_t z=1;for(int j=0;j<4;j++)if(key[j]<0)z*=W;return z;};
 function<void(int)>finish=[&](int j){
  if(stopped)return;while(j<4&&key[j]>=0)j++;
  if(j<4){for(int v=0;v<W&&!stopped;v++){key[j]=v;finish(j+1);}key[j]=-1;return;}
  if(legal>=uint64_t(capacity)){stopped=true;return;}out[5*legal]=wi;copy(key,key+4,out+5*legal+1);legal++;covered++;
 };
 function<void()>visit=[&](){
  if(stopped)return;nodes++;if((nodes&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){stopped=true;return;}
  int need=-1;
  for(int ib=0;ib<B;ib++){
   int b=B==9?(ib==0?4:8-(ib<=4?ib-1:ib)):B-1-ib;
   // Explicit order covers 4,8,7,6,5,3,2,1,0 for ninebody packets.
   vector<int>d(decks+wi*N,decks+(wi+1)*N),next(N);
   for(int t=0;t<lens[b];t++){
    int y=ct[off[b]+t],p=find(d.begin(),d.end(),y)-d.begin();if(p%3||p>=3*A){covered+=weight();return;}
    int a=p/3;if(t==lens[b]-1)continue;int part=a%4;if(key[part]<0){if(need<0)need=part;break;}
    const unsigned char*P=forward.data()+(a*W+key[part])*N;for(int i=0;i<N;i++)next[i]=d[P[i]];d.swap(next);
   }
  }
  if(need<0){finish(0);return;}for(int v=0;v<W&&!stopped;v++){key[need]=v;visit();}key[need]=-1;
 };
 for(wi=0;wi<K&&!stopped;wi++)visit();stats[0]=nodes;stats[1]=covered;stats[2]=legal;stats[3]=stopped;return int(legal);
}
// Independent report depth: complete naming word and full forward decks.
// Sharing a literal common prefix avoids repeating identical diagnostic work.
extern "C" void depthrecount974(const int*ct,int count,int len,int N,int A,int W,int K,const int*decks,const unsigned char*motion,double cap,int*depth,uint64_t*stats){
 int key[4];fill(key,key+4,-1);fill(depth,depth+count,0);int wi=0,common=len;uint64_t nodes=0,covered=0;bool stopped=false;auto start=chrono::steady_clock::now();
 for(int j=1;j<count;j++){int t=0;while(t<common&&ct[t]==ct[j*len+t])t++;common=t;}
 vector<unsigned char>forward(A*W*N);for(int a=0;a<A;a++)for(int w=0;w<W;w++)for(int p=0;p<N;p++)forward[(a*W+w)*N+motion[(a*W+w)*N+p]]=p;
 auto weight=[&](){uint64_t z=1;for(int j=0;j<4;j++)if(key[j]<0)z*=W;return z;};
 auto probe=[&](int j,int from,int end,vector<int>&d,int&need,int&reached){
  vector<int>next(N);reached=from;
  for(int t=from;t<end;t++){
   int p=find(d.begin(),d.end(),ct[j*len+t])-d.begin();if(p%3||p>=3*A)return 0;
   reached=t+1;if(t==len-1)break;
   int a=p/3,part=a%4;if(key[part]<0){need=part;return -1;}
   const unsigned char*P=forward.data()+(a*W+key[part])*N;for(int i=0;i<N;i++)next[i]=d[P[i]];d.swap(next);
  }return 1;
 };
 function<void(uint64_t)>visit=[&](uint64_t active){
  if(stopped)return;nodes++;if((nodes&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){stopped=true;return;}
  bool allfull=true;for(int j=0;j<count;j++)if(active&(1ull<<j))allfull&=depth[j]==len;if(allfull){covered+=weight();return;}
  vector<int>d(decks+wi*N,decks+(wi+1)*N);int need=-1,reached=0;int q=probe(0,0,common,d,need,reached);
  for(int j=0;j<count;j++)if(active&(1ull<<j))depth[j]=max(depth[j],reached);
  if(q==0){covered+=weight();return;}
  if(q==1){
   uint64_t nextactive=0;int nextneed=-1;
   for(int j=count-1;j>=0;j--){
    if(!(active&(1ull<<j))||depth[j]==len)continue;
    vector<int>copy(d);int nn=-1,r=common;int status=probe(j,common,len,copy,nn,r);depth[j]=max(depth[j],r);
    if(status<0){if(nextneed<0)nextneed=nn;nextactive|=1ull<<j;}
   }
   need=nextneed;active=nextactive;
  }
  if(need<0){covered+=weight();return;}
  for(int v=0;v<W&&!stopped;v++){key[need]=v;visit(active);}key[need]=-1;
 };
 for(wi=0;wi<K&&!stopped;wi++)visit((1ull<<count)-1);stats[0]=nodes;stats[1]=covered;stats[2]=stopped;
}
