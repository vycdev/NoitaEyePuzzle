// Step974: keyword-prefix trie / lazy action legality, one thread, no I/O.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <functional>
#include <vector>
using namespace std;
struct Search {
 const int *ct,*lens,*trie,*inv;const unsigned char*motion;int B,N,A,W,nodesT,mode,fault,capacity,stride,at=0,key[4],off[10],*output,*depth;uint64_t*stats;
 vector<int> prev;uint64_t nodes=0,covered=0,legal=0,rejects=0;bool stopped=false;double cap;chrono::steady_clock::time_point begin;
 Search(const int*c,const int*l,int b,int n,int a,int w,const int*t,int nt,const unsigned char*m,const int*iv,int mo,int f,int cp,double sec,int*out,uint64_t*s,int*dep):ct(c),lens(l),trie(t),inv(iv),motion(m),B(b),N(n),A(a),W(w),nodesT(nt),mode(mo),fault(f),capacity(cp),stride(n+4),output(out),depth(dep),stats(s),cap(sec){
  fill(key,key+4,-1);fill(depth,depth+B,0);off[0]=0;for(int i=0;i<B;i++)off[i+1]=off[i]+lens[i];prev.resize(off[B]);
  for(int b=0;b<B;b++){vector<int>last(N,-1);for(int p=0;p<lens[b];p++){int i=off[b]+p;prev[i]=last[ct[i]];last[ct[i]]=p;}}begin=chrono::steady_clock::now();
 }
 const int*node(){return trie+at*stride;}
 uint64_t weight(){uint64_t z=node()[2];for(int i=0;i<4;i++)if(key[i]<0)z*=W;return z;}
 bool expired(){return chrono::duration<double>(chrono::steady_clock::now()-begin).count()>cap;}
 int query(int&need){
  need=-3;bool blockedAny=false;
  for(int bb=0;bb<(mode<0?B:1);bb++){
   int b=mode<0?(B==9?(bb==0?4:bb<=4?bb-1:bb):bb):mode;
   int n=lens[b],o=off[b];vector<int>site(n),plain(n);bool blocked=false;
   for(int t=0;t<n;t++){
    int y=ct[o+t],prior=prev[o+t],p,s;
    if(prior>=0){p=site[prior];s=prior;}
    else{p=node()[4+y];s=0;if(p<0){if(need==-3)need=-2;blocked=true;break;}if(fault==1)p=(p+1)%N;if(fault==3&&b>0)p=(p+1)%N;}
    for(;s<t;s++){
     int a=plain[s],part=a%4;if(key[part]<0){if(need==-3)need=part;blocked=true;break;}
     const unsigned char*P=motion+(a*W+key[part])*N;
     if(fault==2){int z=0;while(P[z]!=p)z++;p=z;}else p=P[p];
    }
    if(blocked)break;site[t]=p;
    if(p%3||p>=3*A)return 0;
    plain[t]=p/3;depth[b]=max(depth[b],t+1);
   }
   blockedAny|=blocked;
  }
  return blockedAny?-1:1;
 }
 void emitWords(int nodeId){
  if(stopped)return;const int*p=trie+nodeId*stride;
  if(p[3]>=0){if(legal>=uint64_t(capacity)){stopped=true;return;}output[5*legal]=p[3];copy(key,key+4,output+5*legal+1);legal++;covered++;return;}
  for(int c=p[0];c>=0&&!stopped;c=trie[c*stride+1])emitWords(c);
 }
 void finish(int j){
  if(stopped)return;while(j<4&&key[j]>=0)j++;
  if(j<4){for(int v=0;v<W&&!stopped;v++){key[j]=v;finish(j+1);}key[j]=-1;return;}emitWords(at);
 }
 void dfs(){
  if(stopped)return;nodes++;if((nodes&4095)==0&&expired()){stopped=true;return;}
  int need,status=query(need);
  if(status==0){covered+=weight();rejects++;return;}
  if(status==1){finish(0);return;}
  if(need==-2){int old=at;for(int c=node()[0];c>=0&&!stopped;c=trie[c*stride+1]){at=c;dfs();}at=old;}
  else if(need>=0){for(int v=0;v<W&&!stopped;v++){key[need]=v;dfs();}key[need]=-1;}
  else stopped=true;
 }
 int run(){dfs();stats[0]=nodes;stats[1]=covered;stats[2]=legal;stats[3]=stopped;stats[4]=rejects;return int(legal);}
};
extern "C" int lazy974(const int*c,const int*l,int b,int n,int a,int w,const int*t,int nt,const unsigned char*m,const int*iv,int mode,int fault,int capacity,double seconds,int*out,uint64_t*s,int*dep){return Search(c,l,b,n,a,w,t,nt,m,iv,mode,fault,capacity,seconds,out,s,dep).run();}
// Independent complete-key oracle: pull every full forward deck; no trie/cache.
extern "C" int brute974(const int*c,const int*l,int B,int N,int A,int W,int K,const int*decks,const unsigned char*motion,int capacity,int*out,uint64_t*s,int*depth){
 int key[4]={},legal=0;uint64_t tested=0;fill(depth,depth+B,0);
 for(int wi=0;wi<K;wi++){
  function<void(int)>visit=[&](int j){
   if(j<4){for(int v=0;v<W;v++){key[j]=v;visit(j+1);}return;}
   tested++;bool ok=true;int off=0;
   for(int b=0;b<B;b++){
    vector<int>d(decks+wi*N,decks+(wi+1)*N),next(N);
    for(int t=0;t<l[b];t++){
     int p=find(d.begin(),d.end(),c[off+t])-d.begin();if(p%3||p>=3*A){ok=false;break;}
     depth[b]=max(depth[b],t+1);int a=p/3;const unsigned char*M=motion+(a*W+key[a%4])*N;
     for(int old=0;old<N;old++)next[M[old]]=d[old];d.swap(next);
    }off+=l[b];
   }
   if(ok){if(legal<capacity){out[5*legal]=wi;copy(key,key+4,out+5*legal+1);}legal++;}
  };visit(0);
 }
 s[0]=tested;s[1]=tested;s[2]=legal;s[3]=legal>capacity;return legal;
}
