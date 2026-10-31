#include <algorithm>
#include <cstdio>
using namespace std;
extern "C" int codec759(const int*,int,const int*,const int*,const int*,const int*,int,int,int,int,int*);
extern "C" int adapter759_776(int N,int A,int delay,int kind,int guard,int spare,const int*deck,const int*read,const int*actions,const int*S,const int*X,int nx,const int*pt,int len,int*out){
 static bool seen=false;if(!seen){fprintf(stderr,"776_759_ADAPTER_ENTRY faulthandler=parent_python\n");seen=true;}if(N!=83)return-1;
 int D[83],q[16],history[3],hsize=0,last=-1;copy(deck,deck+83,D);fill(q,q+16,-1);
 for(int t=0;t<len;t++){
  int shift=0,hs=0;for(int j=0;j<delay;j++)if(q[j]>=0)shift+=q[j]+1;for(int j=0;j<hsize;j++)hs+=history[j];int bank[30];
  for(int a=0;a<A;a++){int p=kind==1?2*((a+shift)%41):kind==2?read[(a+shift)%A]:kind==3?read[((hs-a)%A+A)%A]:kind==4?X[(a+shift)%nx]:read[a];bank[a]=guard&&D[p]==last?spare:p;}
  int a=pt[t];int code=codec759(&a,1,D,bank,actions,S,A,0,0,0,out+t);if(code)return code;
  int old=delay?q[0]:a;const int*U=old<0?S:actions+83*old;int next[83];for(int p=0;p<83;p++)next[p]=D[U[p]];copy(next,next+83,D);
  if(delay){for(int j=1;j<delay;j++)q[j-1]=q[j];q[delay-1]=a;}
  if(kind==3){if(hsize<3)history[hsize++]=a;else{history[0]=history[1];history[1]=history[2];history[2]=a;}}last=out[t];
 }return 0;
}
