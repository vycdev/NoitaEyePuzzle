// Independent literal-map and return observer from committed prose. No legacy imports.
#include <algorithm>
#include <array>
#include <numeric>
#include <vector>
using namespace std;
struct UF { vector<int> p,n; UF(int N):p(N),n(N,1){iota(p.begin(),p.end(),0);} int find(int a){return p[a]==a?a:p[a]=find(p[a]);} void join(int a,int b){a=find(a);b=find(b);if(a==b)return;if(n[a]<n[b])swap(a,b);p[b]=a;n[a]+=n[b];}};
static int binof(int lag){return lag<=4?0:lag<=8?1:lag<=16?2:lag<=32?3:4;}
extern "C" void literal_map(const int* a,const int* lens,int* out){
 int off[10]={0};for(int b=0;b<9;b++)off[b+1]=off[b]+lens[b];UF uf(off[9]);int M=0;
 for(int b=0;b<9;b++)for(int c=b+1;c<9;c++){
  for(int shift=1-lens[b];shift<lens[c];shift++){
   if(shift==0)continue;
   int x=max(0,-shift),stop=min(lens[b],lens[c]-shift);
   while(x<stop){if(a[off[b]+x]!=a[off[c]+x+shift]){x++;continue;}int start=x;while(x<stop&&a[off[b]+x]==a[off[c]+x+shift])x++;
    if(x-start>=24){M++;for(int k=start;k<x;k++)uf.join(off[b]+k,off[c]+k+shift);}
   }
  }
 }
 vector<int> size(off[9],0),bodymask(off[9],0);for(int b=0;b<9;b++)for(int k=off[b];k<off[b+1];k++){int r=uf.find(k);size[r]++;bodymask[r]|=1<<b;}
 int J=0,R=0,largest=0,used=0,conf=1;
 for(int k=0;k<off[9];k++)if(size[k]>1){J++;R+=size[k];largest=max(largest,size[k]);used|=bodymask[k];if((bodymask[k]&~7)!=0&&(bodymask[k]&~464)!=0)conf=0;}
 int unused=0;for(int b=0;b<9;b++)unused+=!(used&(1<<b));
 out[0]=M;out[1]=R;out[2]=J;out[3]=largest;out[4]=unused;out[5]=conf;
}
extern "C" void returns899(const int* a,const int* lens,int* out){
 int off[10]={0};for(int b=0;b<9;b++)off[b+1]=off[b]+lens[b];fill(out,out+82,0);
 for(int b=0;b<9;b++)for(int c=b+1;c<9;c++){
  int n=min(lens[b],lens[c]),fork=0;while(fork<n&&a[off[b]+fork]==a[off[c]+fork])fork++;
  if(fork==0||fork==n)continue;
  for(int lag=1;lag<=64&&fork+lag<n;lag++)if(a[off[b]+fork+lag]==a[off[c]+fork+lag])out[lag-1]++;
 }
 for(int b=0;b<9;b++)for(int g=2;g<=12;g++)for(int k=g;k<lens[b];k++)out[64+g-2]+=a[off[b]+k]==a[off[b]+k-g];
 for(int b=0;b<9;b++)for(int k=1;k<lens[b];k++)out[75]+=a[off[b]+k]==a[off[b]+k-1];
}
extern "C" void depths899(const int* a,const int* lens,int* out){
 int off[10]={0};for(int b=0;b<9;b++)off[b+1]=off[b]+lens[b];fill(out,out+5,0);
 for(int b=0;b<9;b++)for(int c=b+1;c<9;c++){
  int n=min(lens[b],lens[c]),fork=0;while(fork<n&&a[off[b]+fork]==a[off[c]+fork])fork++;if(fork==0||fork==n)continue;
  int depth=0;for(int k=0;k<n;k++){depth=a[off[b]+k]==a[off[c]+k]?depth+1:0;int lag=k-fork;if(lag>=1&&lag<=64&&depth>=4)out[binof(lag)]++;}
 }
}
