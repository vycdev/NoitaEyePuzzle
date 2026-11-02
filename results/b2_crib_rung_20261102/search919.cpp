// Step919 exact crib extension. Base tables/route and stable-order semantics898.
// Single-threaded, no score, source, answers or file access.
#include "../small_key_solver_20261102/search898.cpp"
extern "C" int labels919(const int* cipher,const int* known,int* out,uint64_t* stats){
 vector<array<int,3>> tests;
 for(int t=0;t<4;t++)for(int b=0;b<9;b++){
  int want=-1;bool have=known;
  if(known)for(int j=0;j<=t;j++)if(known[offs[b]+j]<0)have=false;
  if(have){int s=0;for(int j=max(0,t-3);j<t;j++)s+=known[offs[b]+j]+1;want=(known[offs[b]+t]+s)%alpha;}
  array<int,3> q={cipher[offs[b]+t],t,want};if(find(tests.begin(),tests.end(),q)==tests.end())tests.push_back(q);
 }
 uint64_t checks=0,probes=0;int found=0;
 for(int r=0;r<720;r++)for(int m=1;m<83;m++)for(int off=0;off<83;off++){
  checks++;bool ok=true;int inv=invs[m];
  for(auto q:tests){probes++;int p=mod83(iroute[r][mod83(inv*(q[0]-off))]-q[1]);if(bank[p]<0||(q[2]>=0&&bank[p]!=q[2])){ok=false;break;}}
  if(ok){out[3*found]=r;out[3*found+1]=m;out[3*found+2]=off;found++;}
 }
 stats[0]=checks;stats[1]=probes;stats[2]=tests.size();return found;
}
static bool crib_eval(const int* cipher,const int* known,const int* offsetword,int nword,int r,int m,int off,const int* w,int* plain){
 const unsigned char* ptr[30];pointers(w,ptr);int inv=invs[m];
 for(int b=0;b<9;b++){
  int last[83],pos[83];fill(last,last+83,-1);unsigned viable=65535u;
  int o=offs[b];
  for(int t=0;t<lens[b];t++){
   int c=cipher[o+t],p;
   if(last[c]<0){p=iroute[r][mod83(inv*(c-off))];last[c]=0;}else p=pos[c];
   for(int s=last[c];s<t;s++)p=s<3?(p+82)%83:ptr[plain[o+s-3]][p];
   last[c]=t;pos[c]=p;int idx=bank[p];if(idx<0)return false;
   int shift=0;for(int j=max(0,t-3);j<t;j++)shift+=plain[o+j]+1;
   int a=(idx-shift)%alpha;if(a<0)a+=alpha;plain[o+t]=a;
   if(known&&known[o+t]>=0&&a!=known[o+t])return false;
   if(b==0&&offsetword){for(int j=max(0,t-nword+1);j<=min(15,t);j++)if(a!=offsetword[t-j])viable&=~(1u<<j);if(!viable)return false;}
  }
 }
 return true;
}
extern "C" int eval919(const int* c,const int* known,const int* ow,int nw,const int* w,int m,int off,int* pt){
 int cs[6]={0,1,2,3,4,5};sort(cs,cs+6,[&](int x,int y){return w[x]!=w[y]?w[x]<w[y]:x<y;});int r=0;for(;r<720;r++)if(equal(cs,cs+6,col[r]))break;
 return crib_eval(c,known,ow,nw,r,m,off,w,pt);
}
extern "C" int search919(const int* cipher,const int* known,const int* ow,int nw,const int* labels,int nl,double seconds,void (*emit)(const int*,const int*),uint64_t* stats){
 auto start=chrono::steady_clock::now();bool capped=false;uint64_t words=0,found=0;int w[8],plain[1027];
 for(int li=0;li<nl;li++){
  int r=labels[3*li],m=labels[3*li+1],off=labels[3*li+2];
  function<void(int,int)> visit=[&](int depth,int lo){
   if(capped)return;
   if(depth==6){
    if((words&1023)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=seconds){capped=true;return;}
    words++;if(crib_eval(cipher,known,ow,nw,r,m,off,w,plain)){found++;w[6]=m;w[7]=off;emit(w,plain);}return;
   }
   int j=col[r][depth],low=lo+(depth&&col[r][depth-1]>j);
   for(int x=low;x<alpha;x++){w[j]=x;visit(depth+1,x);}
  };visit(0,0);if(capped)break;
 }
 stats[0]=words;stats[1]=found;stats[2]=capped;return (int)found;
}
