#include <algorithm>
#include <cstdint>
using namespace std;
extern "C" double capacity771(const double*r,const double*u,const double*w,double*out,uint64_t*bits){
 double dp[34][66][24]={};unsigned char choice[33][66][24]={};
 auto bucket=[](int d){return d<=8?d:d<=12?9:d<=16?10:d<=24?11:12;};
 for(int t=32;t>=1;t--)for(int d=1;d<=33;d++)for(int run=0;run<24;run++){
  int b=t<=4?0:t<=8?1:t<=16?2:3;double diff=w[b]*u[bucket(d)]+w[5]+dp[t+1][d+1][0],tie=run<23?w[b]*r[bucket(d)]+w[4]+dp[t+1][d][run+1]:-1e100;
  choice[t][d][run]=tie>diff;dp[t][d][run]=max(tie,diff);
 }
 fill(out,out+6,0);int d=1,run=0;*bits=0;
 for(int t=1;t<=32;t++){int e=choice[t][d][run],b=t<=4?0:t<=8?1:t<=16?2:3;out[b]+=e?r[bucket(d)]:u[bucket(d)];out[e?4:5]++;if(e){*bits|=uint64_t(1)<<(t-1);run++;}else{d++;run=0;}}
 return dp[1][1][0];
}
