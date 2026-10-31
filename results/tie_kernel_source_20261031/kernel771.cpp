#include <algorithm>
#include <cstdint>
using namespace std;
// Counts [d bucket0..12][lag0..4][branch0..1][equal0..1][n,return].
extern "C" void kernel771(const int*pt,const int*ct,const int*deck,const int*read,const int*actions,const int*S,int A,int delay,int kind,const int*tree,const int*block,int64_t*out,double*theory){
 int L[]={98,102,117,101,136,123,118,119,113},off[]={0,98,200,317,418,554,677,795,914};
 int faces[9][137][30];double pi[30]={};for(int p=0;p<1027;p++)pi[pt[p]]+=1./1027;
 for(int i=0;i<9;i++){int D[83],q[16];copy(deck,deck+83,D);fill(q,q+16,-1);
  for(int t=0;t<L[i];t++){int shift=0;for(int j=0;j<delay;j++)if(q[j]>=0)shift+=q[j]+1;
   for(int a=0;a<A;a++){int p=kind==1?2*((a+shift)%41):kind==2?read[(a+shift)%A]:read[a];faces[i][t][a]=D[p];}
   int a=pt[off[i]+t],old=delay?q[0]:a;const int*U=old<0?S:actions+83*old;int next[83];for(int p=0;p<83;p++)next[p]=D[U[p]];copy(next,next+83,D);if(delay){for(int j=1;j<delay;j++)q[j-1]=q[j];q[delay-1]=a;}
  }
 }
 for(int z=0;z<36;z++){int i=tree[3*z],j=tree[3*z+1],f=tree[3*z+2],d=0,branch=block[i]!=block[j];
  for(int t=f;t<min(L[i],L[j]);t++){int g=t-f;if(g>=1&&g<=64){int b=g<=4?0:g<=8?1:g<=16?2:g<=32?3:4;int db=d<=8?d:d<=12?9:d<=16?10:d<=24?11:12;int eq=pt[off[i]+t]==pt[off[j]+t],ix=(((db*5+b)*2+branch)*2+eq);out[2*ix]++;out[2*ix+1]+=ct[off[i]+t]==ct[off[j]+t];double p=0;for(int a=0;a<A;a++)p+=pi[a]*(faces[i][t][a]==faces[j][t][a]);theory[ix]+=p;}
   d+=pt[off[i]+t]!=pt[off[j]+t];
  }
 }
}
