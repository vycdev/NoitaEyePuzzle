#include <algorithm>
using namespace std;
extern "C" void channel768(const int* output_letters,const int* state_letters,int n,const int* deck,const int* read,const int* actions,const int* S,int A,int delay,int rail,const int* fresh,int* output){
 int D[83],next[83],q[8];copy(deck,deck+83,D);fill(q,q+8,-1);
 for(int t=0;t<n;t++){
  int shift=0;for(int j=0;j<delay;j++)if(q[j]>=0)shift+=q[j]+1;
  int site=rail?2*((output_letters[t]+shift)%41):read[output_letters[t]];output[t]=D[site];
  int old=delay?q[0]:state_letters[t];const int* U=old<0?S:actions+83*old;
  for(int p=0;p<83;p++)next[p]=D[U[p]];copy(next,next+83,D);
  if(fresh[83*t]>=0){for(int p=0;p<83;p++)next[p]=D[fresh[83*t+p]];copy(next,next+83,D);}
  if(delay){for(int j=1;j<delay;j++)q[j-1]=q[j];q[delay-1]=state_letters[t];}
 }
}
