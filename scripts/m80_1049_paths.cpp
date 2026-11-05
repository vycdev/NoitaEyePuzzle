// Crib-free necessary card-path constraints for the Noita card puzzle.
// Each projection permits its own unknown source word. A surviving projection
// is NOT a complete common-word/key witness.
#include <algorithm>
#include <array>
#include <cstdint>
#include <numeric>
#include <vector>
using namespace std;
using Bits=__uint128_t;
static Bits bit(int p){return Bits(1)<<p;}
static int count(Bits x){return __builtin_popcountll(uint64_t(x))+__builtin_popcountll(uint64_t(x>>64));}
static int first(Bits x){return uint64_t(x)?__builtin_ctzll(uint64_t(x)):64+__builtin_ctzll(uint64_t(x>>64));}
static Bits inverse_union(Bits x,const Bits*pre){
 Bits out=0;while(x){int p=first(x);x&=x-1;out|=pre[p];}return out;
}
static Bits card_body(int N,int A,const int*ct,int len,int label,
                      const int*rs,const int*move,int fault,int&death){
 Bits pre[2][83]{};Bits all=(bit(N)-1);
 for(int a=0;a<A;a++)for(int s=0;s<N;s++){
  int d=move[a*N+s];if(fault==2)d=(d+1)%N;
  pre[s==rs[a]][d]|=bit(s);
 }
 Bits cur=all;
 for(int t=len-1;t>=0;t--){
  bool hit=ct[t]==label;if(fault==1&&hit)hit=false;
  if(!hit&&cur==all&&A>=2)continue;
  cur=inverse_union(cur,pre[hit]);
  if(!cur){death=t;return 0;}
 }
 return cur;
}
extern "C" void card1049(int N,int A,int B,const int*lengths,const int*ct,int label,
                         const int*rs,const int*move,uint8_t*out,int*info,int fault){
 Bits cur=bit(N)-1;int off=0;
 fill(info,info+8,-1);
 for(int b=0;b<B;b++){
  int death=-1;Bits dom=card_body(N,A,ct+off,lengths[b],label,rs,move,fault,death);
  cur&=dom;off+=lengths[b];
  if(!cur){info[0]=1;info[1]=b;info[2]=label;info[3]=death<0?0:death;break;}
 }
 for(int s=0;s<N;s++)out[s]=bool(cur&bit(s));
 info[4]=count(cur);
}
static bool augment(int y,int N,const uint8_t*dom,vector<int>&owner,vector<int>&seen){
 for(int s=0;s<N;s++)if(dom[y*N+s]&&!seen[s]){
  seen[s]=1;if(owner[s]<0||augment(owner[s],N,dom,owner,seen)){owner[s]=y;return true;}
 }return false;
}
extern "C" int hall1049(int N,const uint8_t*dom,int fault){
 if(fault==1)return 1;
 vector<int>owner(N,-1),order(N);iota(order.begin(),order.end(),0);
 stable_sort(order.begin(),order.end(),[&](int x,int y){
  return accumulate(dom+x*N,dom+(x+1)*N,0)<accumulate(dom+y*N,dom+(y+1)*N,0);
 });
 if(fault==2){
  for(int y:order){int s=0;while(s<N&&(!dom[y*N+s]||owner[s]>=0))s++;
   if(s==N)return 0;owner[s]=y;}return 1;
 }
 for(int y:order){vector<int>seen(N,0);if(!augment(y,N,dom,owner,seen))return 0;}
 return 1;
}
extern "C" int one1049(int N,int A,int B,const int*lengths,const int*ct,
                        const int*rs,const int*move,uint8_t*out,int*info,int fault){
 fill(out,out+N*N,1);fill(info,info+8,-1);
 for(int y=0;y<N;y++){
  int z[8];card1049(N,A,B,lengths,ct,y,rs,move,out+y*N,z,fault);
  if(z[4]==0){copy(z,z+8,info);return 0;}
 }
 if(!hall1049(N,out,0)){info[0]=2;return 0;}
 info[0]=0;return 1;
}
static vector<uint8_t> pair_body(int N,int A,const int*ct,int len,int y,int z,
                               const int*rs,const int*move,int fault,int&death){
 int M=N*N;vector<int>read(N,-1);for(int a=0;a<A;a++)read[rs[a]]=a;
 vector<int>dest(A*M);
 for(int a=0;a<A;a++)for(int s=0;s<N;s++)for(int t=0;t<N;t++)
  dest[a*M+s*N+t]=move[a*N+s]*N+move[(fault==2?(a+1)%A:a)*N+t];
 vector<uint8_t>cur(M,1),prev(M);
 for(int s=0;s<N;s++)cur[s*N+s]=0;
 int full=N*(N-1),alive=full;
 for(int k=len-1;k>=0;k--){
  int hit=ct[k]==y?1:ct[k]==z?2:0;
  if(fault==1&&hit==2)hit=0;
  if(!hit&&alive==full&&A>=3)continue;
  fill(prev.begin(),prev.end(),0);alive=0;
  for(int s=0;s<N;s++)for(int t=0;t<N;t++)if(s!=t){
   int p=s*N+t,as=read[s],at=read[t];bool ok=false;
   if(hit){int a=hit==1?as:at;ok=a>=0&&cur[dest[a*M+p]];}
   else for(int a=0;a<A;a++)if(a!=as&&a!=at&&cur[dest[a*M+p]]){ok=true;break;}
   prev[p]=ok;alive+=ok;
  }
  cur.swap(prev);if(!alive){death=k;break;}
 }
 return cur;
}
extern "C" int pair1049(int N,int A,int B,const int*lengths,const int*ct,int y,int z,
                         const int*rs,const int*move,const uint8_t*domains,
                         uint8_t*out,int*info,int fault){
 fill(info,info+8,-1);int off=0;
 for(int s=0;s<N;s++)for(int t=0;t<N;t++)out[s*N+t]=(s!=t)&&domains[y*N+s]&&domains[z*N+t];
 for(int b=0;b<B;b++){
  int death=-1;auto cur=pair_body(N,A,ct+off,lengths[b],y,z,rs,move,fault,death);off+=lengths[b];
  int alive=0;for(int p=0;p<N*N;p++){out[p]&=cur[p];alive+=out[p];}
  if(!alive){info[0]=3;info[1]=b;info[2]=y;info[3]=death<0?0:death;info[4]=z;info[5]=0;return 0;}
  info[5]=alive;
 }
 info[0]=0;return 1;
}
