// Step960 independent two-representation equivariance checks.
// The copied949 specification supplies only positional action definitions.
#include "deck960_reference949.cpp"

extern "C" void maps960(int A,int rule,const int*k,int*out){
 int maps[30][83];pairmap(A,rule,k,maps);
 for(int a=0;a<A;a++)for(int p=0;p<83;p++)out[a*83+p]=(maps[a][p]+1)%83;
}

// Literal deck pulls versus inverse face locations. Neither calls942/946.
// h is supplied independently by Python; bad h/read/deck faults must fail.
extern "C" uint64_t check960(int A,int rule,const int*k,const int*d0,const int*d1,const int*h,
                            const int*plain,int length,int count,int badread,uint64_t*stats){
 int maps[30][83];pairmap(A,rule,k,maps);uint64_t errors=0,chars=0;
 int bodies=count<0?9:count,offset=0;
 for(int b=0;b<bodies;b++){
  int n=count<0?lengths[b]:length;
  int deck[83],position[83];copy(d0,d0+83,deck);
  for(int p=0;p<83;p++)position[d1[p]]=p;
  for(int t=0;t<n;t++){
   int a=plain[offset+t],shift=0;
   for(int s=max(0,t-3);s<t;s++)shift+=plain[offset+s]+1;
   int site=83*((a+shift)%A)/A,other=(site+badread)%83;
   int f0=deck[site],f1=0;while(position[f1]!=other)f1++;
   if(h[f0]!=f1)errors++;chars++;
   int next[83];
   if(t<3){
    for(int p=0;p<83;p++)next[p]=deck[(p+1)%83];
    for(int f=0;f<83;f++)position[f]=(position[f]+82)%83;
   }else{
    int previous=plain[offset+t-3];
    for(int p=0;p<83;p++)next[p]=deck[(maps[previous][p]+1)%83];
    for(int f=0;f<83;f++)position[f]=maps[previous][(position[f]+82)%83];
   }
   copy(next,next+83,deck);
  }
  offset+=n;
 }
 stats[0]=bodies;stats[1]=chars;stats[2]=errors;return errors;
}
