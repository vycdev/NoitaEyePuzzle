// Independent E1/E3/E5 all-key census: scalar modular inverse, no production tables.
#include <vector>
#include <algorithm>
#include <cstdint>
#include <chrono>
static int mod(int x,int n){while(x<0)x+=n;return x%n;}
static uint64_t hash60(int s,int k,int m,int h,const std::vector<int>&p){
 uint64_t v=1469598103934665603ULL;int key[]={s,k,m,h};
 for(int x:key)for(int j=0;j<4;j++){v^=(uint32_t(x)>>(j*8))&255;v*=1099511628211ULL;}
 for(int x:p){v^=x;v*=1099511628211ULL;}return v;
}
extern "C" int recount60(int model,const int*ct,const int*len,int nb,const double*lm,double floor,
 const int*sp,int np,int *outkey,int*outpt,double*outscore,int cap,double seconds,uint64_t*info){
 auto start=std::chrono::steady_clock::now();std::fill(info,info+12,0);
 int ns=model==5?81:27,n=0;std::vector<int> offset(nb);for(int b=0;b<nb;b++){offset[b]=n;n+=len[b];}
 std::vector<int>delta(6806*n),btext(n),plain(n);int inverse[83];
 for(int m=1;m<=82;m++){inverse[m]=1;while(inverse[m]*m%83!=1)inverse[m]++;}
 for(int m=1;m<83;m++)for(int h=0;h<83;h++){
  int ni=(m-1)*83+h;for(int b=0;b<nb;b++){
   int last=82;for(int j=0;j<len[b];j++){int pos=offset[b]+j;int y=mod((ct[pos]-h)*inverse[m],83);delta[ni*n+pos]=mod(y-last,83);last=y;}
  }
 }
 int found=0;
 // Reversed loop order from production; no precomputed emission/transition table.
 for(int s=0;s<ns;s++)for(int ni=0;ni<6806;ni++){
  if((info[1]&2047)==0&&std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()>seconds){info[5]=1;return found;}
  info[0]+=27;info[1]++;int r0=model==5?s/3:s,j0=model==5?s%3:0;bool good=true;
  for(int body=0;body<nb&&good;body++){
   int r=r0,j=j0;
   for(int t=offset[body];t<offset[body]+len[body];t++){
    int d=delta[ni*n+t];if(!d){good=false;break;}
    int H=model==3?7*(r/3)+r%3:model==5?r+27*j:r;
    int b=mod(55*(d-1-H),82);if(b>=27){good=false;break;}
    btext[t]=b;if(model==5)j=(b==r?(j+1)%3:0);r=b;
   }
  }
  if(!good)continue;
  if(nb==9){for(int i=0;i<9&&good;i++)for(int j=i+1;j<9&&good;j++){
   int f=2;if(i>=3)f=5;if((i==4||i>=6)&&(j==4||j>=6))f=9;if(i>=6)f=20;if(i<3&&j<3)f=24;
   for(int t=0;t<f;t++)if(btext[offset[i]+t]!=btext[offset[j]+t])good=false;
   if(btext[offset[i]+f]==btext[offset[j]+f])good=false;
  }}
  if(!good)continue;info[9]++;
  for(int k=0;k<27;k++){
   for(int t=0;t<n;t++)plain[t]=mod(btext[t]-k,27);
   int m=ni/83+1,h=ni%83;info[2]++;uint64_t fp=hash60(s,k,m,h,plain);info[7]^=fp;info[8]+=fp;
   bool same=np>0;for(int z=0;z<np&&same;z++){const int*q=sp+5*z;for(int t=0;t<q[4];t++)if(plain[offset[q[0]]+q[1]+t]!=plain[offset[q[2]]+q[3]+t]){same=false;break;}}
   if(same)info[10]++;
   double score=0;for(int b=0;b<nb;b++)for(int t=0;t+3<len[b];t++){
    int p=offset[b]+t;int index=plain[p]*19683+plain[p+1]*729+plain[p+2]*27+plain[p+3];score+=lm[index];
   }
   if(score<floor){info[3]++;continue;}info[4]++;
   if(found==cap){info[6]=1;return found;}
   outkey[found*4]=s;outkey[found*4+1]=k;outkey[found*4+2]=m;outkey[found*4+3]=h;
   std::copy(plain.begin(),plain.end(),outpt+found*n);outscore[found]=score;found++;
  }
 }
 return found;
}
