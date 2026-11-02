// Independently derived literal inverse, no production includes or modules.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <vector>
static int mod(int a,int n){return (a%n+n)%n;}
static std::vector<int16_t> nextstate;
static std::vector<int8_t> reason;
static void tables(){
 if(!reason.empty())return;
 nextstate.resize(19683*82);reason.resize(19683*82);
 for(int s=0;s<19683;s++){
  int board[3][3],v=s;
  for(int r=0;r<3;r++)for(int c=0;c<3;c++){board[r][c]=v%3;v/=3;}
  int rotate=board[2][0]+3*board[2][1]+9*board[2][2];
  int tag=mod(board[1][0]+2*board[1][1]+board[1][2],3);
  for(int rank=0;rank<82;rank++){
   int at=s*82+rank,code=mod(rank-rotate,82);
   if(code==81){reason[at]=1;continue;}
   if(code%3!=tag){reason[at]=2;continue;}
   int a[3],b=code/3;
   for(int j=0;j<3;j++){a[j]=mod(b%3-board[0][j],3);b/=3;}
   int injected[3][3];for(int r=0;r<3;r++)for(int c=0;c<3;c++)injected[r][c]=mod(board[r][c]+(r==c?a[r]:0),3);
   int out[3][3];
   // Row shear matrix [[1,1,0],[0,1,1],[1,1,1]], followed by transpose.
   for(int r=0;r<3;r++){
    out[0][r]=mod(injected[r][0]+injected[r][1],3);
    out[1][r]=mod(injected[r][1]+injected[r][2],3);
    out[2][r]=mod(injected[r][0]+injected[r][1]+injected[r][2],3);
   }
   int ns=0,power=1;for(int r=0;r<3;r++)for(int c=0;c<3;c++){ns+=power*out[r][c];power*=3;}
   nextstate[at]=ns;reason[at]=0;
  }
 }
}
// receipt: total literal keys, code failures, tag failures, equal-label failures,
// complete physically legal decodes, cap. depth histogram counts first failures.
extern "C" int recount933(const int *cipher,const int *sizes,int bodies,
 uint64_t *receipt,uint64_t *depth,double seconds){
 auto start=std::chrono::steady_clock::now();tables();
 std::fill(receipt,receipt+6,0);std::fill(depth,depth+1028,0);
 int n=0;for(int b=0;b<bodies;b++)n+=sizes[b];if(n>1027)return -1;
 std::vector<int> wire(n);
 for(int m=1;m<83;m++){
  int mi=1;while(m*mi%83!=1)mi++;
  for(int h=0;h<83;h++){
   for(int t=0;t<n;t++)wire[t]=mod((cipher[t]-h)*mi,83);
   for(int initial=0;initial<19683;initial++){
    if((initial&4095)==0&&std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()>seconds){receipt[5]=1;return 0;}
    int at=0,fail=0;
    for(int b=0;b<bodies&&!fail;b++){
     int s=initial,previous=82;
     for(int t=0;t<sizes[b];t++){
      int y=wire[at];
      if(y==previous){fail=3;break;}
      int ix=s*82+y-(y>previous);fail=reason[ix];
      if(fail)break;
      s=nextstate[ix];previous=y;at++;
     }
    }
    receipt[0]++;
    if(fail){receipt[fail]++;depth[at]++;}else receipt[4]++;
   }
  }
 }
 return 0;
}
