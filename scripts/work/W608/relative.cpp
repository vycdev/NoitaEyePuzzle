// Right rotation by the relative shift. The previous full block is common
// to all source windows with the same start, regardless of panel length.
#include <cstdio>
#include <algorithm>
#include <cassert>
#include <vector>
#include <iostream>
using namespace std;
struct Scores{int value[2];};
Scores tbl[29*29*29*29];
Scores opening[29*29*29];
struct Run {int id; vector<int> x;};
struct Best{long long gap=-5000000000LL;int k=-1,i=-1;
 void put(long long v,int id,int pos){if(v>gap){gap=v;k=id;i=pos;}}
};
const int lens[]={98,102,117,101,136,123,118,119,113};
int lookup(const int* x){return ((x[0]*29+x[1])*29+x[2])*29+x[3];}
struct Block{long long s[2]={};int diff;};
Block step(int i,int len,int *x,int *y,int delta,Block prev){
 int d=prev.diff%len;
 if(d<0)d+=len;
 int change=0;
 int r=(len-d)%len;
 for(int j=0;j<len;j++){
  y[i+j]=x[i+r];
  change+=(j+1)*(y[i+j]-x[i+j]);
  if(++r==len)r=0;
 }
 for(int j=max(i,3);j<i+len;j++){
   auto &t=tbl[lookup(y+j-3)];
   prev.s[0]+=t.value[0];prev.s[1]+=t.value[1];
 }
 prev.diff=delta+change;
 return prev;
}
int main(int argc,char **argv){
 FILE*f=fopen(argv[1],"rb"); assert(f && fread(tbl,sizeof(tbl),1,f)==1);
 int lang,nrun;
 cin>>lang>>nrun;
 vector<Run> runs(nrun);
 for(auto &r:runs){
  string s; cin>>r.id>>s;
  for(char c:s)r.x.push_back(c-'A');
 }
 for(int j=0;j<29*29*29;j++)for(int l=0;l<2;l++){
   int v=-1000000000;
   for(int h=0;h<29;h++)v=max(v,tbl[h*29*29*29+j].value[l]);
   opening[j].value[l]=v;
 }
 for(int w=5;w<=12;w++)for(int delta=-7;delta<=7;delta++)if(delta){
  Best loose[2][9],tight[2][29][9];
  for(auto &run:runs){
   int last=run.x.size();
   for(int pos=0;pos+98<=last;pos++){
    int *x=run.x.data()+pos;
    int end=min(last-pos,136);
    int y[136];long long total[137]={};
    for(int j=4;j<=end;j++) total[j]=total[j-1]+tbl[lookup(x+j-4)].value[lang];
    Block a[28];a[0].diff=delta;
    for(int q=0;(q+1)*w<end;q++)a[q+1]=step(q*w,w,x+1,y,delta,a[q]);
    auto &head=opening[(y[0]*29+y[1])*29+y[2]];
    // Never overwrite the three-letter context just before a later cut.
    // Compute clipped blocks on a separate local copy of that context.
    for(int l=0;l<9;l++){
     int n=lens[l];if(n>end)continue;
     int q=(n-1)/w,r=(n-1)%w;
     Block b=a[q];
     if(r){
      int buf[16];copy_n(y+q*w-3,3,buf);
      b=step(3,r,x+1+q*w-3,buf,delta,b);
     }
     for(int c=0;c<2;c++){
      long long v=b.s[c]-total[n];
      loose[c][l].put(v,run.id,pos);
      tight[c][x[0]][l].put(v+head.value[c],run.id,pos);
     }
    }
   }
  }
  for(int c=0;c<2;c++){
    int u=-1; long long best=-100000000000LL;
    for(int h=0;h<29;h++){
      if(tight[c][h][4].k<0)continue;
      long long score=0;
      for(auto &e:tight[c][h])score+=e.gap;
      if(score>best){best=score;u=h;}
    }
    cout<<w<<" "<<delta<<" "<<c<<" "<<u<<" "<<best;
    for(auto &e:loose[c])cout<<" "<<e.gap<<" "<<e.k<<" "<<e.i;
    for(auto &e:tight[c][u])cout<<" "<<e.gap<<" "<<e.k<<" "<<e.i;
    cout<<"\n";
  }
 }
}
