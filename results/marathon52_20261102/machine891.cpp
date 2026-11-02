#include <algorithm>
#include <cstdint>
using namespace std;
extern "C" int encode891(const int*body,int len,const int*initial,const int*read,const int*actions,const int*S,int A,int mode,int*out,int*stats){
 int D[83],next[83],last=-1,start=0;copy(initial,initial+83,D);fill(stats,stats+4,0);
 int spare=0;while(find(read,read+A,spare)!=read+A)spare++;
 uint64_t hash=0;int wordlen=0;
 for(int t=0;t<len;t++){
  int a=body[t],sh=0;if(a<0||a>=A)return 1;
  for(int j=max(start,t-3);j<t;j++)sh+=body[j]+1;
  int site=read[(a+sh)%A];bool active=false;
  for(int j=0;j<A;j++)if(D[read[j]]==last)active=true;
  if(active){stats[0]++;if(D[site]==last){site=spare;stats[1]++;}}
  int c=D[site];if(c==last)return 2;out[t]=c;last=c;
  int old=t-start>=3?body[t-3]:-1;const int*U=old<0?S:actions+83*old;
  if(mode==4&&old>=0){for(int j=t-2;j<t;j++)if(body[j]==old){U=S;stats[3]++;break;}}
  for(int p=0;p<83;p++)next[p]=D[U[p]];copy(next,next+83,D);
  bool flush=false;
  if(mode==2){if(a==A-1){flush=wordlen>0&&(hash%8==0);hash=0;wordlen=0;}else{hash=hash*33+uint64_t(a+1);wordlen++;}}
  if(mode==3)flush=t>=2&&body[t]==body[t-2]&&body[t]!=body[t-1];
  if(flush){copy(initial,initial+83,D);start=t+1;stats[2]++;}
 }return 0;
}
