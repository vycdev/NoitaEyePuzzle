#ifndef LIMIT
#define LIMIT 10000000
#endif
#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
using namespace std;
struct Edge {int to,rem,rank;};
struct Trail {
 int n,cut,back,size,nodes=0;
 vector<int> src,path;
 vector<Edge> edges[83];
 vector<Edge*> deadline[137];
 int hist[2][137]={},best[2]={-1,-1};
 vector<int> example[2];
 int digit(int t,int rank){
   if(back){int v=rank;for(int j=0;j<t;j++)v=(v+65)%82;return v;}
   return (rank+82*30-17*t)%82;
 }
 int val[137][82];
 bool prepare(){
  path=src;
  for(int t=cut+1;t<n;t++){
    int u=src[t-1],v=src[t];
    int rank=v-(v>u);
    if(back){
     rank=0;
     for(int j=0;j<v;j++)if(j!=u)rank++;
     swap(u,v);
    }
    auto &list=edges[u];
    auto it=find_if(list.begin(),list.end(),[v](Edge &e){return e.to==v;});
    if(it==list.end())list.push_back({v,1,rank});else it->rem++;
  }
  for(int t=cut+1;t<n;t++)for(int r=0;r<82;r++)val[t][r]=digit(t,r);
  for(auto &list:edges)for(auto &e:list){
   int t=back?cut+1:n-1;
   while(t>cut && t<n && val[t][e.rank]>=29)t+=back?1:-1;
   if(t<=cut || t>=n)return false;
   deadline[t].push_back(&e);
  }
  return true;
 }
 void visit(int i,int cost,int high){
  if(nodes>LIMIT || ++nodes>LIMIT)return;
  if(i==(back?cut:n-1)){
   for(int a=0;a<2;a++)if(high<(a?size:29)){
    hist[a][cost]++;
    if(cost>best[a] || (cost==best[a] && path>example[a])){
     best[a]=cost;example[a]=path;
    }
   }
   return;
  }
  int j=i+(back?-1:1),t=max(i,j);
  Edge*forced=nullptr;
  for(auto e:deadline[t])if(e->rem){
   if(forced || e->rem>1)return;
   forced=e;
  }
  for(auto &e:edges[path[i]]){
   if(!e.rem || (forced && forced!=&e) || val[t][e.rank]>=29)continue;
   if((j==cut || j==n-1) && e.to!=src[j])continue;
   path[j]=e.to;
   e.rem--;
   visit(j,cost+(e.to!=src[j]),max(high,val[t][e.rank]));
   e.rem++;
  }
 }
 void run(){
  src.resize(n);
  for(auto &x:src)cin>>x;
  if(prepare())visit(back?n-1:cut,0,0);
  cout<<nodes;
  for(int a=0;a<2;a++){
   int m=0;
   for(int t=0;t<n;t++)m+=hist[a][t]>0;
   cout<<" "<<m;
   for(int t=0;t<n;t++)if(hist[a][t])cout<<" "<<t<<" "<<hist[a][t];
   for(int x:example[a])cout<<" "<<x;
  }
  cout<<endl;
 }
};
int main(){
 while(true){
  Trail s;
  if(!(cin>>s.n>>s.cut>>s.size>>s.back))break;
  s.run();
 }
}
