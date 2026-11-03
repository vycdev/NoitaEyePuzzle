// Input-only whole-domain census. Physical charts supplied as frozen definitions.
#include <algorithm>
#include <chrono>
#include <cstdint>
using namespace std;
static int md(int x){x%=83;return x<0?x+83:x;}
static int pw(int x,int n){int z=1;for(;n;n>>=1,x=x*x%83)if(n&1)z=z*x%83;return z;}
static const int L[]={98,102,117,101,136,123,118,119,113};
static const int vowels[]={1,5,9,15,21};
static const int firstdig[]={20,8,9,5,1,18,15,1},lastdig[]={8,5,14,18,14,5,14,20};
// kind 0 plain, 1 vowel audits, 2 space trailer, 3 doubled letters, 4 digraphs.
static bool parse(int z,int kind,int A,int space,int&want,int&word,int&prev){
 if(want>=0){if(z!=want)return false;want=-1;return true;}
 int first=z;
 int letters=space==27?26:A;
 if(kind==3&&z>A&&z<=A+letters)first=z-A;
 else if(kind==4&&z>A&&z<=A+8)first=firstdig[z-A-1];
 else if(z<1||z>A)return false;
 if(kind==3&&prev>=1&&prev<=letters&&prev==first)return false;
 if(kind==4&&prev>=1&&prev<=A)for(int k=0;k<8;k++)if(prev==firstdig[k]&&first==lastdig[k])return false;
 if(z<=A){
  if(kind==1)for(int k=0;k<5;k++)if(z==vowels[k])want=A+1+k;
  if(kind==2&&z==space)want=A+1+word%3;
  word=z==space?0:word+1;
 }
 prev=z;return true;
}
extern "C" int census967(const int*ct,int A,int kind,int space,int gear,int squared,const int*ivs,const int*gs,int ng,int cap,double seconds,int*keys,uint64_t*stats,int*depth){
 int off[9]={};for(int b=1;b<9;b++)off[b]=off[b-1]+L[b-1];
 fill(stats,stats+4,0);fill(depth,depth+9,0);stats[0]=uint64_t(ng)*6806;int found=0;auto start=chrono::steady_clock::now();
 int sqinv[83];fill(sqinv,sqinv+83,-1);for(int z=1;z<=A;z++)sqinv[z*z%83]=z;
 for(int gi=0;gi<ng;gi++){
  int g=gs[gi];const int*I=ivs+83*gi;int ri[9];
  for(int b=0;b<9;b++){int rate=gear==1?pw(g,b*(b+1)/2):gear==2?pw(g,(b+1)*(b+1)):gear==3?1+(g%5+b)%5:1;ri[b]=pw(rate,81);}
  for(int m=1;m<83;m++){
   int im=pw(m,81),base[1027];
   for(int b=0;b<9;b++){int prev=0;for(int t=0;t<L[b];t++){int y=I[ct[off[b]+t]];base[off[b]+t]=md((y-prev)*im*(t>=24?ri[b]:1));prev=y;}}
   for(int q=0;q<83;q++){
    if((stats[1]++%4096)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){stats[3]=1;return found;}
    bool joint=true;
    for(int b=0;b<9;b++){
     int want=-1,word=0,prev=0,t=0;
     for(;t<L[b];t++){
      int z=base[off[b]+t];if(t==0)z=md(z-q*im);
      if(squared){z=sqinv[z];if(z<0)break;}
      if(!parse(z,kind,A,space,want,word,prev))break;
     }
     depth[b]=max(depth[b],t);joint&=t==L[b]&&want<0;
    }
    if(joint){stats[2]++;if(found==cap){stats[3]=2;return found;}keys[3*found]=m;keys[3*found+1]=q;keys[3*found+2]=g;found++;}
   }
  }
 }
 return found;
}
