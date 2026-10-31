#include <algorithm>
using namespace std;
extern "C" int railbranch763(const int*input,int n,const int*deck,const int*actions,const int*shuffle,int A,int first,const int*second,int*out){
 int D[83],next[83],q[3]={-1,-1,-1},rt=0;copy(deck,deck+83,D);
 for(int c=0;c<n;c++){int a=input[c],shift=0;for(int z:q)if(z>=0)shift+=z+1;out[c]=D[2*((a+shift)%41)];if(c==2&&a==first)rt=1;if(c==5&&rt!=1)rt=second[a]<0?2:second[a];const int*U=q[0]<0?shuffle:actions+(rt*A+q[0])*83;for(int p=0;p<83;p++)next[p]=D[U[p]];copy(next,next+83,D);q[0]=q[1];q[1]=q[2];q[2]=a;}return 0;
}
