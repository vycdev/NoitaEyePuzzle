// Exact inverse-location transcription for the two frozen d=3/window=3/form=0
// machines. Does not call either encoder. Python decoder remains audit oracle.
#include <vector>
extern "C" int inverse_fast894(const int* ct,int n,const int* deck,const int* read,const int* actions,const int* S,int A,int kind,int spare,int* pt,int* stats){
 if(A<1||A>41||kind<0||kind>1)return 1;
 int pos[83],ri[83];for(int i=0;i<83;i++){pos[deck[i]]=i;ri[i]=-1;}
 for(int a=0;a<A;a++)ri[read[a]]=a;
 std::vector<int> inv((A+1)*83);
 for(int a=0;a<=A;a++)for(int j=0;j<83;j++)inv[a*83+(a==A?S[j]:actions[a*83+j])]=j;
 int guards=0,selected=0;
 for(int t=0;t<n;t++){
  if(ct[t]<0||ct[t]>=83)return 2;
  int site=pos[ct[t]];
  if(kind==1&&t&&ri[pos[ct[t-1]]]>=0){guards++;if(site==spare){site=pos[ct[t-1]];selected++;}}
  if(ri[site]<0)return 3;
  int shift=0;for(int j=t-3;j<t;j++)if(j>=0)shift+=pt[j]+1;
  pt[t]=((ri[site]-shift)%A+A)%A;
  int old=t>=3?pt[t-3]:A;
  for(int c=0;c<83;c++)pos[c]=inv[old*83+pos[c]];
 }
 stats[0]=guards;stats[1]=selected;return 0;
}
