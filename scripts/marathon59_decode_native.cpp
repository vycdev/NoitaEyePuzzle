// Step927. Input arrays only: no file, process, thread or network interfaces.
#include <algorithm>
#include <chrono>
#include <cstring>

static int mod(int x,int n){x%=n;return x<0?x+n:x;}
static int inverse(int x,int n){for(int j=1;j<n;++j)if(x*j%n==1)return j;return -1;}
static void initial(int phase,int *x){for(int i=0;i<9;++i){x[i]=phase%3;phase/=3;}}
static void update(int *x,int a){
  int z[9];std::memcpy(z,x,sizeof(z));
  z[0]=(z[0]+a%3)%3;z[4]=(z[4]+a/3%3)%3;z[8]=(z[8]+a/9)%3;
  // Row matrix [[1,1,0],[0,1,1],[1,1,1]], followed by transpose.
  for(int row=0;row<3;++row){
    int u=z[3*row],v=z[3*row+1],w=z[3*row+2];
    x[row]=(u+v)%3;x[3+row]=(v+w)%3;x[6+row]=(u+v+w)%3;
  }
}
static void internal(int model,const int *key,const int *a,int n,int *out){
  int prev=82,carry=key[2],x[9];if(model)initial(key[0],x);
  for(int i=0;i<n;++i){
    if(!model){int t=key[0]*a[i]+key[1]+carry;prev=(prev+1+t%27)%83;carry=t/27;}
    else{
      int b=(a[i]%3+x[0])%3+3*((a[i]/3%3+x[1])%3)+9*((a[i]/9+x[2])%3);
      int code=3*b+(x[3]+2*x[4]+x[5])%3;
      int rank=(code+x[6]+3*x[7]+9*x[8])%82;
      prev=rank+(rank>=prev);update(x,a[i]);
    }
    out[i]=prev;
  }
}
extern "C" int decode927(int model,const int *key,const int *ct,const int *lengths,
                         int bodies,int *out){
  int m=key[model?1:3],h=key[model?2:4],mi=inverse(m,83);
  if(mi<0)return 0;
  int ui=model?0:inverse(key[0],27),off=0;
  if(!model&&ui<0)return 0;
  for(int j=0;j<bodies;++j){
    int prev=82,carry=key[2],x[9];if(model)initial(key[0],x);
    for(int i=0;i<lengths[j];++i){
      int y=mod((ct[off+i]-h)*mi,83),a;
      if(!model){
        int step=mod(y-prev,83);if(step<1||step>27)return 0;
        a=mod(ui*(step-1-key[1]-carry),27);
        int t=key[0]*a+key[1]+carry;
        if(t%27!=step-1)return 0;carry=t/27;
      }else{
        if(y==prev)return 0;
        int rank=y-(y>prev),code=mod(rank-x[6]-3*x[7]-9*x[8],82);
        if(code>80||code%3!=(x[3]+2*x[4]+x[5])%3)return 0;
        int b=code/3;
        a=mod(b%3-x[0],3)+3*mod(b/3%3-x[1],3)+9*mod(b/9-x[2],3);
        update(x,a);
      }
      out[off+i]=a;prev=y;
    }
    off+=lengths[j];
  }
  return 1;
}
extern "C" int solve927(int model,const int *ct,const int *lengths,int bodies,
 const int *crib,int nc,int *keys,int *pts,int capacity,double seconds,long long *stats){
  using Clock=std::chrono::steady_clock;
  auto begin=Clock::now();int total=0;for(int j=0;j<bodies;++j)total+=lengths[j];
  std::fill(stats,stats+6,0);int count=0,internal_y[128],key[5]={0},decoded[2048];
  if(nc<2||nc>128||total>2048)return -2;
  auto trial=[&](){
    ++stats[0];
    if(stats[0]%128==0 && std::chrono::duration<double>(Clock::now()-begin).count()>seconds){stats[3]=1;return false;}
    internal(model,key,crib,nc,internal_y);
    int dy=mod(internal_y[1]-internal_y[0],83),dc=mod(ct[1]-ct[0],83);
    if(!dy||!dc)return true;
    int m=dc*inverse(dy,83)%83,h=mod(ct[0]-m*internal_y[0],83);
    for(int i=0;i<nc;++i)if((m*internal_y[i]+h)%83!=ct[i])return true;
    ++stats[1];key[model?1:3]=m;key[model?2:4]=h;
    if(!decode927(model,key,ct,lengths,bodies,decoded))return true;
    for(int i=0;i<nc;++i)if(decoded[i]!=crib[i])return true;
    if(count>=capacity){stats[4]=1;return false;}
    for(int j=0;j<5;++j)keys[5*count+j]=j<(model?3:5)?key[j]:-1;
    std::copy(decoded,decoded+total,pts+count*total);++count;++stats[2];return true;
  };
  if(!model){
    for(int u=1;u<27;++u)if(inverse(u,27)>0)for(int v=0;v<27;++v)for(int r=0;r<27;++r){
      key[0]=u;key[1]=v;key[2]=r;if(!trial())return count;
    }
  }else for(int phase=0;phase<19683;++phase){key[0]=phase;if(!trial())return count;}
  return count;
}
