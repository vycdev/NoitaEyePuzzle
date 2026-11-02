#include <algorithm>
#include <chrono>
#include <numeric>
#include <vector>
using namespace std;
static int mod(int x){x%=83;return x<0?x+83:x;}
// Independent reconstruction uses only the written key/rule, never Python tables.
static void reconstruct(int model,int u,int v,int *position,int *inverse){
 vector<int> a; a.push_back(u);if(v!=u)a.push_back(v);for(int i=0;i<27;i++)if(i!=u&&i!=v)a.push_back(i);
 int rank[27];for(int i=0;i<27;i++)rank[a[i]]=i;
 vector<int> base(83),D; iota(base.begin(),base.end(),0);
 stable_sort(base.begin(),base.end(),[&](int x,int y){if(rank[x%27]!=rank[y%27])return rank[x%27]<rank[y%27];return x/27<y/27;});
 if(model==0||model==4)D=base;
 if(model==1||model==5){for(int i=0;i<83;i+=2)D.push_back(base[i]);for(int i=81;i>=1;i-=2)D.push_back(base[i]);}
 if(model==2||model==6){for(int i=0;i<83;i+=3)D.push_back(base[i]);for(int i=82;i>=1;i-=3)D.push_back(base[i]);for(int i=2;i<83;i+=3)D.push_back(base[i]);}
 if(model==3||model==7)for(int i=0;i<83;i++)D.push_back(base[(i*i*i)%83]);
 for(int i=0;i<83;i++)position[D[i]]=i;
 fill(inverse,inverse+83,-1);
 for(int letter=0;letter<27;letter++){
  int r=rank[letter],delta=model==0?r+1:model==1?3*r+1:model==2?(r+1)*(r+1)%83:(r+1)*(r+1)*(r+1)%83;
  inverse[delta]=letter;
 }
}
static void deckmove(int model,int rank,int u,int v,vector<int>&d){
 if(model==4||model==5){
  rotate(d.begin(),d.begin()+1,d.end());
  for(int group=0;group<2;group++){
   vector<int> g;for(int i=0;i<83;i++)if(((i<81&&i%3==0)?0:1)==group)g.push_back(i);
   int n=g.size();if(model==4)swap(d[g[rank%n]],d[g[(rank+u+v+1)%n]]);
   else{n=min(n,2+2*(rank%12));for(int j=0;j<n/2;j++)swap(d[g[j]],d[g[n-1-j]]);}
  }
 }else if(model==6){
  vector<int> z;for(int i=0;i<41;i++){z.push_back(d[i]);z.push_back(d[42+i]);}z.push_back(d[41]);d=z;rotate(d.begin(),d.begin()+rank+1,d.end());
 }else{
  int site=3*rank,x=d[site];d.erase(d.begin()+site);d.insert(d.begin(),x);rotate(d.begin(),d.begin()+1,d.end());
 }
}
static void positionmove(int model,int rank,int u,int v,int *p){
 vector<int> bank,other;for(int s=0;s<83;s++)((s<=78&&s%3==0)?bank:other).push_back(s);
 for(int face=0;face<83;face++){
  int s=p[face];
  if(model==4||model==5){
   s=mod(s-1);auto &g=(s<=78&&s%3==0)?bank:other;int index=find(g.begin(),g.end(),s)-g.begin(),n=g.size();
   if(model==4){int a=rank%n,b=(rank+u+v+1)%n;if(index==a)s=g[b];else if(index==b)s=g[a];}
   else{int n2=min(n,2+2*(rank%12));if(index<n2)s=g[n2-1-index];}
  }else if(model==6){s=s<42?2*s:2*(s-42)+1;s=mod(s-rank-1);}
  else{s=s==3*rank?82:s<3*rank?s:s-1;}
  p[face]=s;
 }
}
extern "C" int census945(const int *cipher,const int *lengths,int bodies,int model,const int *positions,const int *inverse,int reverse,int cap,double seconds,int *keys,int *texts,unsigned long long *stats){
 int N=0;for(int b=0;b<bodies;b++)N+=lengths[b];
 auto start=chrono::steady_clock::now();int count=0;vector<int> pt(N);stats[0]=729*83;stats[1]=0;stats[2]=0;stats[3]=0;
 for(int ordinal=0;ordinal<729;ordinal++){
  int kw=reverse?728-ordinal:ordinal;int pp[83],ii[83];
  if(reverse)reconstruct(model,kw/27,kw%27,pp,ii);
  const int *P=reverse?pp:positions+kw*83,*I=reverse?ii:inverse+kw*83;
  for(int index=0;index<83;index++){
   int q=reverse?82-index:index;stats[1]++;int off=0;bool good=true;
   int order[27],oi=0;order[oi++]=kw/27;if(kw%27!=kw/27)order[oi++]=kw%27;for(int a=0;a<27;a++)if(a!=kw/27&&a!=kw%27)order[oi++]=a;
   for(int b=0;b<bodies&&good;b++){
    int previous=q;
    vector<int> d(83);int pos[83];if(model>=4){for(int face=0;face<83;face++)pos[face]=mod(P[face]-q);for(int face=0;face<83;face++)d[pos[face]]=face;}
    for(int j=0;j<lengths[b];j++,off++){
     if(model<4){int x=P[cipher[off]],a=I[mod(x-previous)];if(a<0){good=false;break;}pt[off]=a;previous=x;}
     else{
      int site=reverse?pos[cipher[off]]:int(find(d.begin(),d.end(),cipher[off])-d.begin());
      if(site>78||site%3){good=false;break;}int rank=site/3;pt[off]=order[rank];
      if(reverse)positionmove(model,rank,kw/27,kw%27,pos);else deckmove(model,rank,kw/27,kw%27,d);
     }
    }
   }
   if(!good)continue;stats[2]++;
   if(count>=cap){stats[3]=2;return count;}
   keys[count*3]=kw/27;keys[count*3+1]=kw%27;keys[count*3+2]=q;
   copy(pt.begin(),pt.end(),texts+count*N);count++;
  }
  if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){stats[3]=1;return count;}
 }
 return count;
}
