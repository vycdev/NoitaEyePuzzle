// Independent reconstruction from the written shared-injection traversal specification.
#include <vector>
#include <algorithm>
#include <numeric>
using namespace std;
struct Search{
 int n,a,L,cap,nodes=0,best=0;bool capped=false,stop=false,all;
 const int *ct,*starts,*R,*U;vector<int> binding,used,text,firstText,firstMap;vector<vector<int>> texts,maps;
 Search(int nn,int aa,int ll,int cc,const int*c,const int*s,const int*r,const int*u,bool aaall):n(nn),a(aa),L(ll),cap(cc),all(aaall),ct(c),starts(s),R(r),U(u),binding(n,-1),used(n,0),text(L,-1){}
 void dfs(int d, const vector<int>&given){
  if(stop||capped)return;
  if(nodes>=cap){capped=true;return;}++nodes;best=max(best,d);
  if(d==L){texts.push_back(text);maps.push_back(binding);if(!all)stop=true;return;}
  vector<int> deck=given;if(starts[d])iota(deck.begin(),deck.end(),0);
  int label=ct[d];
  for(int j=0;j<a;++j){
   int card=deck[R[j]];bool fresh=binding[label]<0;
   if(fresh?used[card]:binding[label]!=card)continue;
   if(fresh){binding[label]=card;used[card]=1;}
   text[d]=j;vector<int> next(n);for(int x=0;x<n;++x)next[x]=deck[U[j*n+x]];
   dfs(d+1,next);
   if(fresh){binding[label]=-1;used[card]=0;}
   if(stop||capped)return;
  }
 }
};
extern "C" int decode774(int n,int a,int L,int cap,const int*ct,const int*starts,const int*R,const int*U,int all,int*summary,int*outText,int*outMap,int maxout){
 Search q(n,a,L,cap,ct,starts,R,U,all);vector<int> deck(n);iota(deck.begin(),deck.end(),0);q.dfs(0,deck);
 summary[0]=q.best;summary[1]=q.nodes;summary[2]=q.capped;summary[3]=q.texts.size();
 int count=min((int)q.texts.size(),maxout);for(int k=0;k<count;++k){copy(q.texts[k].begin(),q.texts[k].end(),outText+k*L);copy(q.maps[k].begin(),q.maps[k].end(),outMap+k*n);}return count;
}
extern "C" int brute774(int n,int a,int L,const int*ct,const int*starts,const int*R,const int*U){
 vector<int> initial(n);iota(initial.begin(),initial.end(),0);int best=0;
 do{vector<int> deck=initial;int depth=0;
  for(int d=0;d<L;++d){if(starts[d])deck=initial;int j=0;while(j<a&&deck[R[j]]!=ct[d])++j;if(j==a)break;++depth;vector<int> q(n);for(int x=0;x<n;++x)q[x]=deck[U[j*n+x]];deck.swap(q);}
  best=max(best,depth);
 }while(next_permutation(initial.begin(),initial.end()));return best;
}
