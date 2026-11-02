#include <algorithm>
#include <numeric>
#include <vector>
#include <random>
#include <cmath>
#include <cstdint>
using namespace std;
struct R882{uint32_t s;int below(int n){s+=0x6D2B79F5;uint32_t t=(s^(s>>15))*(1|s);t=t+((t^(t>>7))*(61|t))^t;return int(double(t^(t>>14))/4294967296.*n);}};
static vector<int> bank882(mt19937_64&r,int A,int kind,int n1,int n2,int n3,int n5){
 vector<int>gap;
 if(kind==0){vector<int>v(82-A);iota(v.begin(),v.end(),0);shuffle(v.begin(),v.end(),r);v.resize(A-1);sort(v.begin(),v.end());v.push_back(82-A);int old=-1;for(int c:v){gap.push_back(2+c-old-1);old=c;}}
 else {for(int i=0;i<n1;i++)gap.push_back(1);for(int i=0;i<n2;i++)gap.push_back(2);for(int i=0;i<n3;i++)gap.push_back(3);for(int i=0;i<n5;i++)gap.push_back(5);while((int)gap.size()<A)gap.push_back(4);int extra=83-accumulate(gap.begin(),gap.end(),0);if(extra<0||gap.size()!=A)return {};gap.back()+=extra;shuffle(gap.begin(),gap.end(),r);}
 vector<int>b;int p=r()%83;for(int g:gap){b.push_back(p);p=(p+g)%83;}return b;
}
static bool make882(mt19937_64&r,int A,int whole,int kind,int n1,int n2,int n3,int n5,int mode,vector<int>&b,vector<int>&iv,long long*tries){
 b=bank882(r,A,kind,n1,n2,n3,n5);if(b.empty())return false;bool bank[83]={},F[83]={};for(int p:b)bank[p]=F[p]=true;vector<int>extra;for(int p=0;p<83;p++)if(!bank[p])extra.push_back(p);shuffle(extra.begin(),extra.end(),r);for(int j=0;j<41-A;j++)F[extra[j]]=true;
 vector<int>wf,wn;for(int p=0;p<83;p++)if(bank[p]&&bank[(p+1)%83])wf.push_back(p);for(int p=0;p<83&&wf.size()<max(size_t(14),wf.size());p++){} // filled explicitly below
 for(int p=0;p<83&&wf.size()<14;p++)if(F[p]&&find(wf.begin(),wf.end(),p)==wf.end())wf.push_back(p);sort(wf.begin(),wf.end());for(int p=0;p<83&&wn.size()<13;p++)if(!F[p])wn.push_back(p);
 vector<int>W=wf;W.insert(W.end(),wn.begin(),wn.end());R882 cr{uint32_t(r())};iv.resize(A*83);
 for(int a=0;a<A;a++){
  bool ok=false;
  for(int q=0;q<100000;q++){
   tries[a]++;int T[83];iota(T,T+83,0);bool support=true;
   for(int j=0;j<8;j++){int x=W[cr.below(W.size())];bool cross=cr.below(1000000000)/1e9<.015673386;bool xf=find(wf.begin(),wf.end(),x)!=wf.end();auto&pool=(xf!=cross)?wf:wn;vector<int>ys;for(int p:pool)if(p!=x)ys.push_back(p);int y=ys[cr.below(ys.size())];swap(T[x],T[y]);
    if(mode==1&&bank[x]!=bank[y])support=false;
    if(mode==2&&((bank[x]!=bank[y])||abs(x-y)>4))support=false;
   }
   ok=support;for(int p:b)if(whole?bank[(T[p]+1)%83]:(T[p]+1)%83==b[a])ok=false;
   if(ok){for(int p=0;p<83;p++)iv[a*83+(T[p]+1)%83]=p;break;}
  }
  if(!ok)return false;
 }
 return true;
}
// Exact finite reset G(0,3) unredirected expectation; all t>=1 have a free early letter.
static void kernel882(const vector<int>&b,const vector<int>&iv,int A,int maxg,double*out){
 double base[83]={},v[83],next[83];for(int p:b)base[p]=1;copy(base,base+83,v);
 for(int g=1;g<=maxg;g++){
  double start=0;for(int a=0;a<A;a++)start+=v[iv[a*83+b[a]]]/(A*A);
  fill(next,next+83,0);for(int a=0;a<A;a++)for(int p=0;p<83;p++)next[p]+=v[iv[a*83+p]]/A;copy(next,next+83,v);double stat=0;for(int p:b)stat+=v[p]/(A*A);
  out[g-1]=(1027-9*g-9)*stat+9*start;
 }
}
extern "C" void finite882(const int*b,int A,const int*pull,int maxg,double*out){vector<int>iv(A*83);for(int a=0;a<A;a++)for(int p=0;p<83;p++)iv[a*83+pull[a*83+p]]=p;kernel882(vector<int>(b,b+A),iv,A,maxg,out);}
extern "C" void search882(int A,int whole,int kind,int n1,int n2,int n3,int n5,int mode,int n,uint64_t seed,int maxg,double*out,long long*counts,long long*tries){
 mt19937_64 r(seed);fill(out,out+3*maxg,0);fill(counts,counts+3,0);fill(tries,tries+A,0);double best=1e100;vector<int>b,iv;
 for(int i=0;i<n;i++){
  if(!make882(r,A,whole,kind,n1,n2,n3,n5,mode,b,iv,tries)){counts[2]++;continue;}
  double z[12];kernel882(b,iv,A,maxg,z);counts[1]++;bool box=z[1]>=2&&z[1]<=8&&z[2]>=3&&z[2]<=15;
  if(maxg>=4)box=box&&z[3]>=18&&z[3]<=34;else box=false;counts[0]+=box;
  double loss=0;double lo[]={2,3,18},hi[]={8,15,34};for(int j=0;j<min(3,maxg-1);j++)loss+=pow(max(0.,lo[j]-z[j+1]),2)+pow(max(0.,z[j+1]-hi[j]),2);
  for(int j=0;j<maxg;j++)out[j]+=z[j];if(loss<best){best=loss;for(int j=0;j<maxg;j++)out[maxg+j]=z[j];}for(int j=0;j<maxg;j++)out[2*maxg+j]=max(out[2*maxg+j],z[j]);
 }
 for(int j=0;j<maxg;j++)out[j]/=max(1LL,counts[1]);
}
// Independent exhaustive reset encoder on tiny N; includes the guard's redirection.
extern "C" void brute882(int N,int A,int d,int w,int t,int g,const int*rd,const int*pull,const int*S,int guard,double*out){
 int n=t+g+1;uint64_t total=1;for(int j=0;j<n;j++)total*=A;uint64_t hits=0,sel=0,raw1=0;vector<int>body(n),ct(n),D(N),next(N);int spare=0;while(find(rd,rd+A,spare)!=rd+A)spare++;
 for(uint64_t code=0;code<total;code++){
  auto z=code;for(int j=0;j<n;j++){body[j]=z%A;z/=A;}iota(D.begin(),D.end(),0);int last=-1;
  for(int k=0;k<n;k++){
   int sh=0;for(int h=max(0,k-w);h<k;h++)sh+=body[h]+1;int p=rd[(body[k]+sh)%A];bool collision=D[p]==last;
   if(k==t+1)raw1+=collision;if(guard&&collision){p=spare;if(k==t+1)sel++;}
   ct[k]=D[p];last=ct[k];int a=k>=d?body[k-d]:-1;const int*U=a<0?S:pull+a*N;for(int j=0;j<N;j++)next[j]=D[U[j]];D.swap(next);
  }
  hits+=ct[t]==ct[t+g];
 }
 out[0]=double(hits)/total;out[1]=double(sel)/total;out[2]=double(raw1)/total;out[3]=double(total);
}
extern "C" int build_mode882(const int*S,const int*read,int A,const int*WF,int nf,const int*WN,int nn,uint32_t seed,int whole,int mode,int*actions,int*pairs,int*crosses,int*attempts){
 R882 r{seed};vector<int>W(WF,WF+nf);W.insert(W.end(),WN,WN+nn);bool f[83]={},bank[83]={};for(int i=0;i<nf;i++)f[WF[i]]=true;for(int i=0;i<A;i++)bank[read[i]]=true;
 for(int a=0;a<A;a++){
  bool legal=false;
  for(int attempt=1;attempt<=100000;attempt++){
   int T[83];iota(T,T+83,0);bool support=true;
   for(int j=0;j<8;j++){int x=W[r.below(nf+nn)];bool cross=r.below(1000000000)/1e9<.015673386;const int*pool=(f[x]!=cross)?WF:WN;int np=(f[x]!=cross)?nf:nn;vector<int>ys;for(int k=0;k<np;k++)if(pool[k]!=x)ys.push_back(pool[k]);int y=ys[r.below(ys.size())];swap(T[x],T[y]);pairs[a*16+2*j]=x;pairs[a*16+2*j+1]=y;crosses[a*8+j]=cross;if(mode&&bank[x]!=bank[y])support=false;}
   legal=support;for(int p:vector<int>(read,read+A))if(whole?bank[S[T[p]]]:S[T[p]]==read[a])legal=false;attempts[a]=attempt;
   if(legal){for(int p=0;p<83;p++)actions[a*83+p]=S[T[p]];break;}
  }
  if(!legal)return a+1;
 }return 0;
}
