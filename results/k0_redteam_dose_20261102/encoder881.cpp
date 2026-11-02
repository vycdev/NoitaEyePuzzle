#include <algorithm>
#include <cstdint>
extern "C" int encode881(const int* text,int n,const int* deck,const int* read,const int* acts,const int* S,int A,int delay,int rotating,int guard,int spare,int* out,int* guards){
 int cards[83],next[83],pending[3]={-1,-1,-1},last=-1;std::copy(deck,deck+83,cards);*guards=0;
 for(int t=0;t<n;t++){
  int a=text[t];if(a<0||a>=A)return 1;int naming=0;
  if(rotating)for(int j=0;j<delay;j++)if(pending[j]>=0)naming+=pending[j]+1;
  int site=read[(a+naming)%A];bool active=false;
  if(guard&&last>=0)for(int j=0;j<A;j++)if(cards[read[j]]==last)active=true;
  if(active){++*guards;if(cards[site]==last)site=spare;}
  int c=cards[site];if(c==last)return 2;out[t]=c;last=c;
  int due=delay?pending[0]:a;const int* U=due<0?S:acts+83*due;
  for(int p=0;p<83;p++)next[p]=cards[U[p]];std::copy(next,next+83,cards);
  if(delay){for(int j=1;j<delay;j++)pending[j-1]=pending[j];pending[delay-1]=a;}
 }
 return 0;
}
extern "C" int sample881(const int* S,const int* read,int A,const int* WF,int nf,const int* WN,int nn,uint32_t state,int whole,int faulty,int* actions,int* tapes,int* attempts){
 int W[83];std::copy(WF,WF+nf,W);std::copy(WN,WN+nn,W+nf);bool R[83]={},F[83]={};for(int j=0;j<A;j++)R[read[j]]=true;for(int j=0;j<nf;j++)F[WF[j]]=true;
 auto below=[&](uint64_t n){state+=0x6d2b79f5;uint32_t t=state;t=(t^(t>>15))*(t|1);t^=t+(t^(t>>7))*(t|61);return int(uint64_t(t^(t>>14))*n>>32);};
 for(int a=0;a<A;a++){
  for(int attempt=1;attempt<=100000;attempt++){
   int T[83];for(int j=0;j<83;j++)T[j]=j;
   for(int j=0;j<8;j++){
    int x=W[below(nf+nn)];bool cross=below(1000000000)<15673386;bool toF=F[x]^cross;const int* pool=toF?WF:WN;int len=toF?nf:nn;int choices[83],m=0;for(int p=0;p<len;p++)if(pool[p]!=x)choices[m++]=pool[p];int y=choices[below(m)];std::swap(T[x],T[y]);tapes[(a*8+j)*2]=x;tapes[(a*8+j)*2+1]=y;
   }
   bool legal=true;for(int j=0;j<A;j++){int p=read[j],v=S[T[p]];if(faulty==2){int z=T[S[p]];if(whole?R[z]:z==read[a])legal=false;}else if(faulty==1){if(R[S[T[read[a]]]])legal=false;}else if(whole?R[v]:v==read[a])legal=false;}
   if(legal){for(int p=0;p<83;p++)actions[a*83+p]=S[T[p]];attempts[a]=attempt;break;}
   if(attempt==100000)return a+1;
  }
 }
 return 0;
}
