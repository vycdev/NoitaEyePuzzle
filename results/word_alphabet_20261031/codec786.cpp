#include <algorithm>
#include <vector>
using namespace std;
static int site(const int*R,int A,int mode,int a,int shift){return mode==1?2*((a+shift)%41):R[mode==2?(a+shift)%A:a];}
extern "C" int encode786(const int*in,int n,const int*deck,const int*R,const int*U,const int*S,int A,int delay,int mode,int decode,int*out){
 vector<int>D(deck,deck+83),next(83),q(delay,-1);
 for(int t=0;t<n;t++){int sh=0;for(int a:q)if(a>=0)sh+=a+1;int a=in[t];if(decode){a=-1;for(int j=0;j<A;j++)if(D[site(R,A,mode,j,sh)]==in[t])a=j;}if(a<0||a>=A)return t+1;out[t]=decode?a:D[site(R,A,mode,a,sh)];int old=delay?q[0]:a;const int*p=old<0?S:U+83*old;for(int x=0;x<83;x++)next[x]=D[p[x]];D.swap(next);if(delay){rotate(q.begin(),q.begin()+1,q.end());q.back()=a;}}
 return 0;
}
// Written separately: labelled card locations, inverse pulls and direct bank scans.
extern "C" int physical786(const int*plain,const int*cipher,int n,const int*deck,const int*read,const int*actions,const int*shuffle,int A,int delay,int mode){
 int loc[83];vector<vector<int>>inv(A+1,vector<int>(83));vector<int>history(delay,-1);
 for(int p=0;p<83;p++)loc[deck[p]]=p;
 for(int a=0;a<=A;a++){const int*p=a==A?shuffle:actions+83*a;for(int x=0;x<83;x++)inv[a][p[x]]=x;}
 for(int t=0;t<n;t++){int shift=0;for(int v:history)if(v>=0)shift+=v+1;int decoded=-1,emitted=-1;
  for(int j=0;j<A;j++){int p=mode==1?2*((j+shift)%41):read[mode==2?(j+shift)%A:j];if(loc[cipher[t]]==p)decoded=j;if(j==plain[t])for(int c=0;c<83;c++)if(loc[c]==p)emitted=c;}
  if(decoded!=plain[t]||emitted!=cipher[t])return t+1;int old=delay?history.front():plain[t];if(old<0)old=A;for(int c=0;c<83;c++)loc[c]=inv[old][loc[c]];
  if(delay){for(int j=1;j<delay;j++)history[j-1]=history[j];history.back()=plain[t];}}
 return 0;
}
