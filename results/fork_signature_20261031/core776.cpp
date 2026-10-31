#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <vector>
using namespace std;
static bool entry=false;
static void marker(){if(!entry){fprintf(stderr,"776_NATIVE_ENTRY faulthandler=parent_python\n");fflush(stderr);entry=true;}}
struct Rng{uint64_t x;uint64_t next(){uint64_t z=(x+=0x9e3779b97f4a7c15ULL);z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}int below(int n){return next()%n;}};
struct Key{int N,A,d,kind,guard,spare;const int *deck,*read,*action,*S,*X;int nx;};
struct State{int D[83],q[16],h[3],hn,last;};
static State initial(const Key&k){State s;copy(k.deck,k.deck+k.N,s.D);fill(s.q,s.q+16,-1);s.hn=0;s.last=-1;return s;}
static int site(const Key&k,const State&s,int a){int shift=0;
 if(k.kind==3){for(int j=0;j<s.hn;j++)shift+=s.h[j];return k.read[((shift-a)%k.A+k.A)%k.A];}
 for(int j=0;j<k.d;j++)if(s.q[j]>=0)shift+=s.q[j]+1;
 if(k.kind==1)return 2*((a+shift)%(k.N/2));
 if(k.kind==2)return k.read[(a+shift)%k.A];
 if(k.kind==4)return k.X[(a+shift)%k.nx];return k.read[a];}
static int emit(const Key&k,const State&s,int a){int c=s.D[site(k,s,a)];return k.guard&&c==s.last?s.D[k.spare]:c;}
static void advance(const Key&k,State&s,int a,int c){int old=k.d?s.q[0]:a;const int*U=old<0?k.S:k.action+k.N*old;int z[83];for(int p=0;p<k.N;p++)z[p]=s.D[U[p]];copy(z,z+k.N,s.D);
 if(k.d){for(int j=1;j<k.d;j++)s.q[j-1]=s.q[j];s.q[k.d-1]=a;}
 if(k.kind==3){if(s.hn<3)s.h[s.hn++]=a;else{s.h[0]=s.h[1];s.h[1]=s.h[2];s.h[2]=a;}}s.last=c;}
static Key key(int N,int A,int d,int kind,int guard,int spare,const int*deck,const int*read,const int*action,const int*S,const int*X,int nx){return{N,A,d,kind,guard,spare,deck,read,action,S,X,nx};}
extern "C" void encrypt776(int N,int A,int d,int kind,int guard,int spare,const int*deck,const int*read,const int*action,const int*S,const int*X,int nx,const int*pt,int n,int*out){marker();auto k=key(N,A,d,kind,guard,spare,deck,read,action,S,X,nx);auto s=initial(k);for(int t=0;t<n;t++){int c=emit(k,s,pt[t]);out[t]=c;advance(k,s,pt[t],c);}}
static int altletter(Rng&r,const int*freq,int A,const int*seq,int t,int excluded){int ctx=0;for(int j=t-3;j<t;j++)ctx=ctx*A+(j<0?A-1:seq[j]);const int*p=freq+ctx*A;int total=0;for(int a=0;a<A;a++)if(a!=excluded)total+=p[a];if(!total){int a=r.below(A-1);return a>=excluded?a+1:a;}int x=r.below(total);for(int a=0;a<A;a++)if(a!=excluded){x-=p[a];if(x<0)return a;}return 0;}
static void beat(){const char*p=getenv("CPU776_PATH");if(p){ofstream f(p);f<<double(clock())/CLOCKS_PER_SEC;}}
// Counts indexed [S][segment], trials indexed [S]. Hits are recorded with deterministic seed/source offset and two full plaintext bodies.
extern "C" uint64_t census776(int N,int A,int d,int kind,int guard,int spare,const int*deck,const int*read,const int*action,const int*S,const int*X,int nx,const int*book,int booklen,const int*freq,int fork,int end,const int*mask,const uint64_t*sets,int ns,const int*segment_ends,int nseg,uint64_t seed,int draws,uint64_t*counts,uint64_t*hitdraws,int hitcap,int*outleft,int*outright,int*lagcounts){
 marker();auto k=key(N,A,d,kind,guard,spare,deck,read,action,S,X,nx);uint64_t totalhits=0;
 for(int z=0;z<draws;z++){
  Rng base{seed+uint64_t(z)*0xd1342543de82ef95ULL};int at=base.below(booklen-end);const int*pt=book+at;State prefix=initial(k);for(int t=0;t<fork;t++){int c=emit(k,prefix,pt[t]);advance(k,prefix,pt[t],c);}State a=prefix;int ca[64];for(int t=fork;t<=end;t++){ca[t]=emit(k,a,pt[t]);advance(k,a,pt[t],ca[t]);}
  for(int si=0;si<ns;si++){
   Rng r{seed^uint64_t(z+1)*0xa0761d6478bd642fULL^sets[si]*0xe7037ed1a0b428dbULL};State b=prefix;int seq[64];copy(pt,pt+end+1,seq);int seg=0;bool good=true;
   for(int t=fork;t<=end;t++){
    if(sets[si]>>t&1ULL)seq[t]=altletter(r,freq,A,seq,t,pt[t]);int cb=emit(k,b,seq[t]);bool eq=ca[t]==cb;
    if(lagcounts){lagcounts[(t-fork)*2]++;lagcounts[(t-fork)*2+1]+=eq;}
    if(eq!=bool(mask[t-fork])){good=false;break;}
    if(seg<nseg&&t==segment_ends[seg]){counts[si*nseg+seg]++;seg++;}
    advance(k,b,seq[t],cb);
   }
   if(good){uint64_t id=totalhits++;if(id<(uint64_t)hitcap){hitdraws[id]=uint64_t(z)*ns+si;copy(pt,pt+end+1,outleft+id*(end+1));copy(seq,seq+end+1,outright+id*(end+1));}}
  }
  if(z%32==0)beat();
 }
 beat();return totalhits;
}
// Full paired strings, independently scanned in Python: no early abort.
extern "C" void fullpair776(int N,int A,int d,int kind,int guard,int spare,const int*deck,const int*read,const int*action,const int*S,const int*X,int nx,const int*left,const int*right,int n,int*outa,int*outb){encrypt776(N,A,d,kind,guard,spare,deck,read,action,S,X,nx,left,n,outa);encrypt776(N,A,d,kind,guard,spare,deck,read,action,S,X,nx,right,n,outb);}
// Independent inverse-card implementation, with separately written reader arithmetic.
extern "C" int inverse776(int N,int A,int d,int kind,int guard,int spare,const int*deck,const int*read,const int*action,const int*S,const int*X,int nx,const int*pt,int n,int*out){marker();int loc[83],inv[31][83],queue[16],hist[3],hn=0,last=-1;fill(queue,queue+16,-1);for(int x=0;x<N;x++)loc[deck[x]]=x;for(int a=0;a<=A;a++){const int*u=a==A?S:action+a*N;for(int x=0;x<N;x++)inv[a][u[x]]=x;}
 for(int t=0;t<n;t++){int shift=0;for(int j=0;j<d;j++)if(queue[j]!=-1)shift+=queue[j]+1;int hs=0;for(int j=0;j<hn;j++)hs+=hist[j];int sites[30];for(int a=0;a<A;a++){sites[a]=kind==1?((a+shift)%(N/2))*2:kind==2?read[(shift+a)%A]:kind==3?read[((hs-a)%A+A)%A]:kind==4?X[(shift+a)%nx]:read[a];}
 int selected=sites[pt[t]],c=-1;for(int label=0;label<N;label++)if(loc[label]==selected){c=label;break;}if(guard&&c==last)for(int label=0;label<N;label++)if(loc[label]==spare){c=label;break;}out[t]=c;
 int old=d?queue[0]:pt[t];for(int label=0;label<N;label++)loc[label]=inv[old<0?A:old][loc[label]];if(d){rotate(queue,queue+1,queue+d);queue[d-1]=pt[t];}if(kind==3){if(hn<3)hist[hn++]=pt[t];else{hist[0]=hist[1];hist[1]=hist[2];hist[2]=pt[t];}}last=c;
 }return 0;}
extern "C" double lowpredict776(int A,const int*read,const int*action,const double*pi){marker();int inv[30][83];for(int a=0;a<A;a++)for(int p=0;p<83;p++)inv[a][action[a*83+p]]=p;double rho[83]={},v[83]={};for(int a=0;a<A;a++){rho[read[a]]+=pi[a];v[inv[a][read[a]]]+=pi[a];}double total=0;for(int g=1;g<=12;g++){double prob=0;for(int p=0;p<83;p++)prob+=v[p]*rho[p];if(g>=2)total+=prob*(1027-9*g);double w[83]={};for(int a=0;a<A;a++)if(pi[a])for(int p=0;p<83;p++)w[inv[a][p]]+=pi[a]*v[p];copy(w,w+83,v);}return total;}
