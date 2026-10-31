#include <algorithm>
#include <numeric>
using namespace std;
struct H {int i,j,s,u,n,rich;};
static int L[9]={98,102,117,101,136,123,118,119,113},B[9]={0,98,200,317,418,554,677,795,914};
extern "C" int short763(const int*S,int minimum,int richness,H*out,int cap){
 int cut[9]={},count=0;for(int j=1;j<9;j++)for(int i=0;i<j;i++){int c=0;while(c<min(L[i],L[j])&&S[B[i]+c]==S[B[j]+c])c++;cut[j]=max(cut[j],c);}
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int d=1-L[i];d<L[j];d++){
  int begin=max(cut[i],cut[j]-d),end=min(L[i],L[j]-d);
  for(int s=begin;s+minimum<=end;s++){
   int f[83],inv[83];fill(f,f+83,-1);fill(inv,inv+83,-1);int t=s,distinct=0,lit=0;
   for(;t<end;t++){int x=S[B[i]+t],y=S[B[j]+t+d];if((f[x]>=0&&f[x]!=y)||(inv[y]>=0&&inv[y]!=x))break;if(f[x]<0){distinct++;f[x]=y;inv[y]=x;}lit+=x==y;}
   int n=t-s;if(n<minimum||n-distinct<richness||4*lit>n)continue;
   if(s>begin){int x=S[B[i]+s-1],y=S[B[j]+s-1+d];if((f[x]<0||f[x]==y)&&(inv[y]<0||inv[y]==x))continue;}
   if(count>=cap)return -1;out[count++]={i,j,s,s+d,n,n-distinct};
  }
 }return count;
}
extern "C" int branch763(const int*input,int n,const int*deck,const int*read,const int*action,int A,int first,const int*second,int decode,int*out){
 int D[83],next[83],last=-1,route=0;copy(deck,deck+83,D);int spare=0;while(find(read,read+A,spare)!=read+A)spare++;
 // K0's spare is the first position outside its reader bank, checked against every key.
 for(int c=0;c<n;c++){
  int face[30];for(int a=0;a<A;a++)face[a]=D[read[a]];for(int a=0;a<A;a++)if(face[a]==last){face[a]=D[spare];break;}
  int a=input[c];if(decode){a=0;while(a<A&&face[a]!=input[c])a++;}if(a<0||a>=A)return c+1;
  int v=face[a];out[c]=decode?a:v;if(c==2&&a==first)route=1;if(c==5&&route!=1)route=second[a]<0?2:second[a];
  const int*U=action+(route*A+a)*83;for(int p=0;p<83;p++)next[p]=D[U[p]];copy(next,next+83,D);last=v;
 }return 0;
}
