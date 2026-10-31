#include <algorithm>
using namespace std;
// Independent physical card locations. Verifies the emitted label, then decodes
// that label by looking for its legal reader coordinate before applying action.
extern "C" int physical778(const int*plain,const int*cipher,int n,const int*deck,const int*read,const int*actions,const int*shuffle,int A,int delay,int rail){
 int loc[83],inverse[31][83],queue[8];fill(queue,queue+8,-1);
 for(int p=0;p<83;p++)loc[deck[p]]=p;
 for(int a=0;a<=A;a++){auto u=a==A?shuffle:actions+83*a;for(int p=0;p<83;p++)inverse[a][u[p]]=p;}
 for(int t=0;t<n;t++){
  int shift=0;for(int k=0;k<delay;k++)if(queue[k]>=0)shift+=queue[k]+1;
  int decoded=-1,emitted=-1;
  for(int a=0;a<A;a++)if(loc[cipher[t]]==(rail?2*((a+shift)%41):read[a]))decoded=a;
  int site=rail?2*((plain[t]+shift)%41):read[plain[t]];
  for(int c=0;c<83;c++)if(loc[c]==site)emitted=c;
  if(decoded!=plain[t]||emitted!=cipher[t])return t+1;
  int old=delay?queue[0]:plain[t];if(old<0)old=A;
  for(int c=0;c<83;c++)loc[c]=inverse[old][loc[c]];
  if(delay){for(int k=1;k<delay;k++)queue[k-1]=queue[k];queue[delay-1]=plain[t];}
 }
 return 0;
}
