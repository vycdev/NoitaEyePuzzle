// Independent shared label-to-card injection with delayed commits and rotating readers.
#include <vector>
#include <algorithm>
#include <numeric>
using namespace std;
struct Delayed {
 int n,a,L,delay,m,limit,nodes=0,best=0;bool capped=false,stop=false,all;
 const int *ct,*starts,*B,*U;vector<int> bind,used,text;vector<vector<int>> texts,maps;
 Delayed(int nn,int aa,int ll,int dd,int mm,int lim,const int*c,const int*s,const int*b,const int*u,bool every):n(nn),a(aa),L(ll),delay(dd),m(mm),limit(lim),all(every),ct(c),starts(s),B(b),U(u),bind(n,-1),used(n),text(L,-1){}
 void go(int z,const vector<int>&given,const vector<int>&queue){
  if(stop||capped)return;if(nodes>=limit){capped=true;return;}++nodes;best=max(best,z);
  if(z==L){texts.push_back(text);maps.push_back(bind);if(!all)stop=true;return;}
  vector<int> deck=given,q=queue;if(starts[z]){iota(deck.begin(),deck.end(),0);q.assign(delay,-1);}
  int shift=0;for(int v:q)if(v>=0)shift+=v+1;int label=ct[z];
  for(int j=0;j<a;j++){
   int card=deck[B[(j+shift)%m]];bool fresh=bind[label]<0;
   if(fresh?used[card]:bind[label]!=card)continue;
   if(fresh){bind[label]=card;used[card]=1;}text[z]=j;
   int old=delay?q[0]:j;vector<int> next(n),nq=q;
   for(int x=0;x<n;x++)next[x]=deck[old<0?(x+1)%n:U[old*n+x]];
   if(delay){rotate(nq.begin(),nq.begin()+1,nq.end());nq.back()=j;}
   go(z+1,next,nq);if(fresh){bind[label]=-1;used[card]=0;}if(stop||capped)return;
  }
 }
};
extern "C" int decode785(int n,int a,int L,int d,int m,int cap,const int*ct,const int*starts,const int*B,const int*U,int all,int*summary,int*outText,int*outMap,int maxout){
 Delayed z(n,a,L,d,m,cap,ct,starts,B,U,all);vector<int>D(n),q(d,-1);iota(D.begin(),D.end(),0);z.go(0,D,q);
 summary[0]=z.best;summary[1]=z.nodes;summary[2]=z.capped;summary[3]=z.texts.size();int count=min((int)z.texts.size(),maxout);
 for(int j=0;j<count;j++){copy(z.texts[j].begin(),z.texts[j].end(),outText+j*L);copy(z.maps[j].begin(),z.maps[j].end(),outMap+j*n);}return count;
}
extern "C" int brute785(int n,int a,int L,int d,int m,const int*ct,const int*starts,const int*B,const int*U){
 vector<int>initial(n);iota(initial.begin(),initial.end(),0);int best=0;
 do{vector<int>D=initial,q(d,-1);int depth=0;for(int z=0;z<L;z++){
  if(starts[z]){D=initial;q.assign(d,-1);}int sh=0;for(int v:q)if(v>=0)sh+=v+1;int j=0;while(j<a&&D[B[(j+sh)%m]]!=ct[z])j++;if(j==a)break;depth++;
  int old=d?q[0]:j;vector<int>next(n);for(int x=0;x<n;x++)next[x]=D[old<0?(x+1)%n:U[old*n+x]];D.swap(next);if(d){rotate(q.begin(),q.begin()+1,q.end());q.back()=j;}
 }best=max(best,depth);}while(next_permutation(initial.begin(),initial.end()));return best;
}
