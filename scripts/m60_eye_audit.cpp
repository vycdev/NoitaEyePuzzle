// Reserved E1 statistic only. Independent scalar audit; never selects a text.
#include <cstdint>
#include <algorithm>
#include <vector>
extern "C" int audit_e1_60(const int*ct,const int*length,uint64_t*out){
 int offset[9]={0};for(int i=1;i<9;i++)offset[i]=offset[i-1]+length[i-1];int n=offset[8]+length[8];std::vector<int>delta(n),source(n);uint64_t streams=0,namings=0;
 auto mod=[](int x,int q){int r=x%q;return r<0?r+q:r;};
 for(int m=1;m<83;m++){
  int inv=1;while(m*inv%83!=1)inv++;
  for(int h=0;h<83;h++){
   for(int b=0;b<9;b++){int p=82;for(int j=0;j<length[b];j++){int t=offset[b]+j;int y=mod((ct[t]-h)*inv,83);delta[t]=mod(y-p,83);p=y;}}
   bool naming_ok=false;
   for(int r0=0;r0<27;r0++){
    bool good=true;for(int b=0;b<9&&good;b++){int r=r0;for(int j=0;j<length[b];j++){int t=offset[b]+j;int a=mod((delta[t]-1-r)*55,82);if(!delta[t]||a>26){good=false;break;}source[t]=a;r=a;}}
    if(!good)continue;
    for(int i=0;i<9&&good;i++)for(int j=i+1;j<9&&good;j++){
     int fork=i<3&&j<3?24:i<3?2:i>=6?20:((i==4||i>=6)&&(j==4||j>=6))?9:5;
     for(int t=0;t<fork;t++)if(source[offset[i]+t]!=source[offset[j]+t])good=false;
     if(source[offset[i]+fork]==source[offset[j]+fork])good=false;
    }
    if(good){streams++;naming_ok=true;}
   }
   namings+=naming_ok;
  }
 }
 out[0]=namings;out[1]=streams*27;out[2]=streams;return 0;
}
