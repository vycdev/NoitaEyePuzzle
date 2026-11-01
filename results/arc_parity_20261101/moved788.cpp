#include <cstdint>
#include <algorithm>
#include <cstring>
static uint64_t step(uint64_t &x){x+=0x9e3779b97f4a7c15ULL;uint64_t z=x;z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}
extern "C" int moved788(int A,int delay,const int*read,const int*S,const int*actions,uint64_t seed,int draws,double*out){
 std::fill(out,out+4*33*4,0.);
 for(int rep=0;rep<draws;rep++)for(int si=0;si<4;si++){
  int spacing=1<<si,D1[83],D2[83],q1[3]={-1,-1,-1},q2[3]={-1,-1,-1};
  for(int p=0;p<83;p++)D1[p]=D2[p]=p;
  auto tick=[&](int a,int b){int old1=delay?q1[0]:a,old2=delay?q2[0]:b,T1[83],T2[83];const int*U=old1<0?S:actions+83*old1;const int*V=old2<0?S:actions+83*old2;
   for(int p=0;p<83;p++){T1[p]=D1[U[p]];T2[p]=D2[V[p]];}std::memcpy(D1,T1,sizeof D1);std::memcpy(D2,T2,sizeof D2);
   if(delay){for(int j=0;j<delay-1;j++){q1[j]=q1[j+1];q2[j]=q2[j+1];}q1[delay-1]=a;q2[delay-1]=b;}
  };
  auto measure=[&](int d){int m=0,sh1=0,sh2=0,tie=0;for(int p=0;p<83;p++)m+=D1[p]!=D2[p];for(int j=0;j<delay;j++){if(q1[j]>=0)sh1+=q1[j]+1;if(q2[j]>=0)sh2+=q2[j]+1;}for(int a=0;a<A;a++)tie+=D1[read[(a+sh1)%A]]==D2[read[(a+sh2)%A]];
   int C1[83],C2[83],r1[3],r2[3];memcpy(C1,D1,sizeof D1);memcpy(C2,D2,sizeof D2);memcpy(r1,q1,sizeof q1);memcpy(r2,q2,sizeof q2);
   for(int j=0;j<delay;j++){int a=step(seed)%A;tick(a,a);}int mt=0,tt=0;for(int p=0;p<83;p++)mt+=D1[p]!=D2[p];for(int a=0;a<A;a++)tt+=D1[read[a]]==D2[read[a]];
   double*z=out+(si*33+d)*4;z[0]+=m;z[1]+=double(tie)/A;z[2]+=mt;z[3]+=double(tt)/A;
   memcpy(D1,C1,sizeof D1);memcpy(D2,C2,sizeof D2);memcpy(q1,r1,sizeof q1);memcpy(q2,r2,sizeof q2);
  };
  measure(0);
  for(int d=1;d<=32;d++){int a=step(seed)%A,b=(a+1+step(seed)%(A-1))%A;tick(a,b);for(int s=1;s<spacing;s++){int c=step(seed)%A;tick(c,c);}measure(d);}
 }
 for(int j=0;j<4*33*4;j++)out[j]/=draws;return 0;
}
