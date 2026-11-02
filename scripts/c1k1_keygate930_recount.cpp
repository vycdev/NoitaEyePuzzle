// Independent forward-table census; no production module or source included.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <chrono>
static int residue(int v,int base){return (v%base+base)%base;}
static uint64_t fingerprint(const int *k,int nk,const int *v,int n){
 uint64_t result=1469598103934665603ULL;
 for(int i=0;i<nk;i++)for(int b=0;b<4;b++){result^=uint8_t(uint32_t(k[i])>>(b*8));result*=1099511628211ULL;}
 for(int i=0;i<n;i++){result^=uint8_t(v[i]);result*=1099511628211ULL;}
 return result;
}
static std::vector<int> organ_letter,organ_after;
static void make_organ(){
 if(!organ_letter.empty())return;
 organ_letter.assign(19683*82,-1);organ_after.resize(19683*82);
 const int matrix[3][3]={{1,1,0},{0,1,1},{1,1,1}};
 for(int state=0;state<19683;state++){
  int board[3][3],z=state;for(int i=0;i<9;i++){board[i/3][i%3]=z%3;z/=3;}
  for(int a=0;a<27;a++){
   int trit[3]={a%3,a/3%3,a/9};int coded=0,power=1;
   for(int i=0;i<3;i++){coded+=((trit[i]+board[0][i])%3)*power;power*=3;}
   int tag=(board[1][0]+2*board[1][1]+board[1][2])%3;
   int rank=(3*coded+tag+board[2][0]+3*board[2][1]+9*board[2][2])%82;
   int injected[3][3];for(int r=0;r<3;r++)for(int c=0;c<3;c++)injected[r][c]=(board[r][c]+(r==c?trit[r]:0))%3;
   int next[3][3];for(int r=0;r<3;r++)for(int c=0;c<3;c++){
    next[c][r]=0;for(int j=0;j<3;j++)next[c][r]+=matrix[c][j]*injected[r][j];next[c][r]%=3;
   }
   int number=0;power=1;for(int r=0;r<3;r++)for(int c=0;c<3;c++){number+=next[r][c]*power;power*=3;}
   organ_letter[state*82+rank]=a;organ_after[state*82+rank]=number;
  }
 }
}
extern "C" int recount930(int which,const int *cipher,const int *sizes,int nb,
 const double *table,double minimum,int *keys,int *texts,double *scores,int capacity,
 double maxseconds,uint64_t *receipt){
 using Clock=std::chrono::steady_clock;auto start=Clock::now();
 std::fill(receipt,receipt+6,0);int size=0;for(int b=0;b<nb;b++)size+=sizes[b];
 if(which)make_organ();
 int inverse[83];for(int a=1;a<83;a++)for(int b=1;b<83;b++)if(a*b%83==1)inverse[a]=b;
 int saved=0,plain[2048],wire[2048],key[5];
 for(int scale=1;scale<83;scale++)for(int intercept=0;intercept<83;intercept++){
  for(int i=0;i<size;i++)wire[i]=residue(inverse[scale]*(cipher[i]-intercept),83);
  if(!which){
   bool valid=true;int at=0;
   for(int b=0;b<nb;b++){int previous=82;for(int t=0;t<sizes[b];t++){
    int step=residue(wire[at]-previous,83);previous=wire[at++];if(step<1||step>27)valid=false;
   }}
   if(!valid)continue;
   for(int multiplier=1;multiplier<27;multiplier++){
    if(multiplier%3==0)continue;
    for(int addition=0;addition<27;addition++){
     // Literal forward alphabet, indexed by observed digit and current carry.
     int letter[27][27],carry_next[27][27];
     for(int r=0;r<27;r++)for(int a=0;a<27;a++){
      int value=multiplier*a+addition+r;letter[r][value%27]=a;carry_next[r][value%27]=value/27;
     }
     for(int initial=0;initial<27;initial++){
      if(std::chrono::duration<double>(Clock::now()-start).count()>maxseconds){receipt[5]=1;return saved;}
      key[0]=multiplier;key[1]=addition;key[2]=initial;key[3]=scale;key[4]=intercept;
      int position=0;
      for(int b=0;b<nb;b++){int r=initial,previous=82;for(int t=0;t<sizes[b];t++){
       int y=wire[position],digit=residue(y-previous,83)-1;
       plain[position++]=letter[r][digit];r=carry_next[r][digit];previous=y;
      }}
      receipt[0]++;auto f=fingerprint(key,5,plain,size);receipt[3]^=f;receipt[4]+=f;
      double score=0;position=0;for(int b=0;b<nb;b++){for(int t=0;t<sizes[b]-3;t++){
       int ix=0;for(int q=0;q<4;q++)ix=27*ix+plain[position+t+q];score+=table[ix];
      }position+=sizes[b];}
      if(score<minimum){receipt[1]++;continue;}receipt[2]++;
      if(saved>=capacity){receipt[5]=2;return saved;}
      for(int q=0;q<5;q++)keys[saved*5+q]=key[q];
      std::copy(plain,plain+size,texts+saved*size);scores[saved++]=score;
     }
    }
   }
  }else for(int board=0;board<19683;board++){
   if((board&4095)==0&&std::chrono::duration<double>(Clock::now()-start).count()>maxseconds){receipt[5]=1;return saved;}
   int position=0;bool valid=true;
   for(int b=0;b<nb&&valid;b++){
    int state=board,previous=82;
    for(int t=0;t<sizes[b];t++){
     int y=wire[position];if(y==previous){valid=false;break;}
     int index=state*82+y-(y>previous);int a=organ_letter[index];
     if(a<0){valid=false;break;}plain[position++]=a;state=organ_after[index];previous=y;
    }
   }
   if(!valid)continue;
   key[0]=board;key[1]=scale;key[2]=intercept;key[3]=key[4]=-1;
   receipt[0]++;auto f=fingerprint(key,3,plain,size);receipt[3]^=f;receipt[4]+=f;
   int position2=0;double score=0;for(int b=0;b<nb;b++){for(int t=0;t<sizes[b]-3;t++){
    int index=0;for(int q=0;q<4;q++)index=27*index+plain[position2+t+q];score+=table[index];
   }position2+=sizes[b];}
   if(score<minimum){receipt[1]++;continue;}receipt[2]++;
   if(saved==capacity){receipt[5]=2;return saved;}
   std::copy(key,key+5,keys+saved*5);std::copy(plain,plain+size,texts+saved*size);scores[saved++]=score;
  }
 }
 return saved;
}
