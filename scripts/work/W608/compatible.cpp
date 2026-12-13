#include <cstdio>
#include <algorithm>
#include <cassert>
#include <vector>
#include <iostream>
using namespace std;
struct Scores{int value[2];};
Scores tbl[29*29*29*29];
struct Run {int id; vector<int> x;};
struct Best{long long gap=-2000000000,k=-1,i=-1;};
const int lens[]={98,102,117,101,136,123,118,119,113};
int lookup(const int* x){return ((x[0]*29+x[1])*29+x[2])*29+x[3];}
void route(int *src,int *dst,int n,int w,int a,bool inverse){
 int s=a;
 for(int i=0;i<n;i+=w){
  int l=min(w,n-i);
  int offset=(inverse?-s:s)%l;
  if(offset<0)offset+=l;
  copy_n(src+i+offset,l-offset,dst+i);
  copy_n(src+i,offset,dst+i+l-offset);
  s=a;
  int* b=(inverse?dst:src)+i;
  for(int j=l;j>0;j--)s+=j*b[j-1];
 }
}
int main(int argc,char **argv){
 FILE*f=fopen(argv[1],"rb");
 assert(f && fread(tbl,sizeof(tbl),1,f)==1);
 int lang,nrun;
 cin>>lang>>nrun;
 vector<Run> runs(nrun);
 for(auto &r:runs){
  string s; cin>>r.id>>s;
  for(char c:s)r.x.push_back(c-'A');
 }
 int w,a,v,b,c;
 while(cin>>w>>a>>v>>b>>c){
  struct Item {int k,i,j,first;long long loss;};
  vector<Item> pool[29];
  int minerr=100;
  Best top[2][29][29][9];
  for(auto &run:runs){
   int last=run.x.size();
   for(int pos=0;pos+98<=last;pos++){
    int *x=run.x.data()+pos;
    int total[137]={},z[136],y[136];
    for(int j=4;j<=min(136,last-pos);j++)
      total[j]=total[j-1]+tbl[lookup(x+j-4)].value[lang];
    for(int l=0;l<9;l++){
     int n=lens[l];if(n>last-pos)continue;
     route(x+1,z,n-1,w,a,false);
     route(z,y,n-1,v,b,true);
     if(l==0){
      int d=0;
      for(int j=0;j<80;j++)d+=y[j]!=x[j+1];
      minerr=min(minerr,d);
     }
     long long loss[2]={-total[n],-total[n]};
     for(int j=0;j<n-4;j++){
      auto p=tbl[lookup(y+j)];
      loss[0]+=p.value[0];loss[1]+=p.value[1];
     }
     pool[x[0]].push_back({run.id,pos,l,(y[0]*29+y[1])*29+y[2],loss[c]});
     for(int h=0;h<29;h++){
      auto &opt=top[c][x[0]][h][l];
      int lead=((h*29+y[0])*29+y[1])*29+y[2];
      auto val=loss[c]+tbl[lead].value[c];
      if(val>opt.gap || opt.k<0)opt={val,run.id,pos};
     }
    }
   }
  }
  long long maximum=-100000000000LL;
  int count=0;
  for(int h=0;h<29;h++)for(int u=0;u<29;u++){
    if(top[c][h][u][4].k<0)continue;
    long long total=0;
    for(auto &e:top[c][h][u])total+=e.gap;
    maximum=max(maximum,total);
    if(total< -2000)continue;
    for(auto &it:pool[h]){
     long long val=it.loss+tbl[u*29*29*29+it.first].value[c];
     long long cost=top[c][h][u][it.j].gap-val;
     if(total-cost< -2000)continue;
     if(++count>5000000){cout<<"CAP\n";return 0;}
     cout<<h<<" "<<u<<" "<<total<<" "<<it.k<<" "<<it.i<<" "<<it.j<<" "<<cost<<" "<<val<<"\n";
    }
  }
  cout<<"MAX "<<maximum<<"\n";
 }
}
