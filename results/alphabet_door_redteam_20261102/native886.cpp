#include <algorithm>
#include <cstdint>
#include <numeric>
// Independently written codec: explicit three-slot naming and FIFO history.
extern "C" int cipher886(const int* text,int n,const int* deck,const int* bank,
 const int* frame,const int* actions,int A,int delay,int spare,int guard,
 int* cipher,int* counts){
 int cards[83],tmp[83],last=-1;std::copy(deck,deck+83,cards);counts[0]=counts[1]=0;
 for(int t=0;t<n;++t){
  int shift=0;for(int h=std::max(0,t-3);h<t;++h)shift+=text[h]+1;
  int p=bank[(text[t]+shift)%A];bool live=false;
  for(int a=0;a<A;++a)live|=cards[bank[a]]==last;
  if(live){++counts[0];if(guard&&cards[p]==last){p=spare;++counts[1];}}
  cipher[t]=cards[p];if(cipher[t]==last)return t+1;last=cipher[t];
  const int*pull=(delay&&t<delay)?frame:actions+83*text[t-delay];
  for(int q=0;q<83;++q)tmp[q]=cards[pull[q]];
  std::copy(tmp,tmp+83,cards);
 }return 0;
}
// K0P eight-transposition proposal, with its declared mulberry32 prior.
// Support is supplied by the independent Python bank/support constructor.
struct Stream886{
 uint32_t state;
 uint32_t next(){state+=0x6D2B79F5u;uint32_t x=(state^(state>>15))*(1u|state);x^=x+((x^(x>>7))*(61u|x));return x^(x>>14);}
 int choice(int n){return int(double(next())*double(n)/4294967296.);}
};
extern "C" void sample886(const int*R,int A,const int*F,int nf,const int*N,int nn,
 uint32_t seed,int whole,int*U,int*pairs,int*attempts){
 Stream886 rng{seed};bool bank[83]={},isf[83]={};for(int a=0;a<A;++a)bank[R[a]]=true;
 for(int i=0;i<nf;++i)isf[F[i]]=true;
 for(int a=0;a<A;++a){
  attempts[a]=0;
  while(true){
   ++attempts[a];int perm[83];std::iota(perm,perm+83,0);
   for(int s=0;s<8;++s){
    int k=rng.choice(nf+nn),x=k<nf?F[k]:N[k-nf];
    bool cross=double(rng.choice(1000000000))/1e9<.015673386;
    bool sameF=(isf[x]!=cross);const int*pool=sameF?F:N;int np=sameF?nf:nn;
    int options[83],m=0;for(int j=0;j<np;++j)if(pool[j]!=x)options[m++]=pool[j];
    int y=options[rng.choice(m)];std::swap(perm[x],perm[y]);pairs[a*16+2*s]=x;pairs[a*16+2*s+1]=y;
   }
   bool ok=true;for(int j=0;j<A;++j){int v=(perm[R[j]]+1)%83;if(whole?bank[v]:v==R[a])ok=false;}
   if(!ok)continue;
   for(int p=0;p<83;++p)U[a*83+p]=(perm[p]+1)%83;
   break;
  }
 }
}
