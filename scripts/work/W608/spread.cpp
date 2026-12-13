// Count first-block substitutions by their induced shift on block two.
#include <iostream>
#include <vector>
#include <string>
#include <cassert>
#include <algorithm>
using namespace std;
struct Cell {
 long long hist[136]={}, full=0, tail=0,revival=0;
 int best=0,k,start,j,value;
};
int lens[]={98,102,117,101,136,123,118,119,113};
Cell cells[13][9];
int mod(int x,int n){return (x%n+n)%n;}
int distance_at(const int *x,int n,int d){
 int c=0;
 for(int j=0;j<n;j++)c+=x[j]!=x[(j+n-d)%n];
 return c;
}
int main(int argc,char **argv){
 int size=stoi(argv[1]);
 int k;string s;
 while(cin>>k>>s){
  vector<int> data;
  for(char c:s)data.push_back(c-'A');
  for(int pos=0;pos+98<=int(s.size());pos++){
   const int *x=&data[pos+1];
   const int avail=min(135,int(s.size())-pos-1);
   for(int w=5;w<=12;w++){
    int weight[12]={},who[12],alt[12];
    for(int j=0;j<w;j++)for(int y=0;y<size;y++)if(y!=x[j]){
     int d=mod((j+1)*(y-x[j]),w);
     weight[d]++;who[d]=j;alt[d]=y;
    }
    int sums[28]={};
    for(int i=w;i+w<=avail;i+=w)
      for(int j=i;j<i+w;j++)sums[i/w]+=x[j];
    for(int start=0;start<w;start++)if(weight[start]){
     int h[28]={},delta[28]={},loss[28]={};
     h[1]=1;delta[1]=start;
     for(int b=1;(b+1)*w<=avail;b++){
      int d=mod(delta[b],w);
      int diff=d*sums[b];
      for(int j=w-d;j<w;j++)diff-=w*x[b*w+j];
      if(d){
       int check=0;
       for(int j=0;j<w;j++){
        int dx=x[b*w+(j+w-d)%w]-x[b*w+j];
        check+=(j+1)*dx;loss[b+1]+=dx!=0;
       }
       assert(diff==check);
      }else assert(!diff);
      h[b+1]=h[b]+loss[b+1];delta[b+1]=diff;
     }
     for(int t=0;t<9;t++){
      int n=lens[t]-1;
      if(n>avail)continue;
      int q=n/w,r=n%w;
      int tail=r?distance_at(x+q*w,r,mod(delta[q],r)):0;
      auto &c=cells[w][t];
      int count=weight[start],wrong=h[q]+tail;
      c.hist[wrong]+=count;
      if(loss[q])c.full+=count;
      if(tail)c.tail+=count;
      if(tail && delta[q]%w==0)c.revival+=count;
      if(wrong>c.best){
       c.best=wrong;c.k=k;c.start=pos;c.j=who[start];c.value=alt[start];
      }
     }
    }
   }
  }
 }
 for(int w=5;w<=12;w++)for(int t=0;t<9;t++){
  auto &c=cells[w][t];
  cout<<w<<" "<<lens[t]<<" "<<c.best<<" "<<c.k<<" "<<c.start<<" "<<c.j<<" "<<c.value<<" "<<c.full<<" "<<c.tail<<" "<<c.revival;
  for(auto n:c.hist)cout<<" "<<n;
  cout<<"\n";
 }
}
