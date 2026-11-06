// REDCOUNT separate literal puzzle engine. No inherited checker code.
#include <algorithm>
#include <array>
#include <numeric>
#include <vector>
#include <functional>
#include <cstdint>
#include <unordered_set>
#include <string>
using namespace std;
int md(int x,int n){x%=n;return x<0?x+n:x;}
struct State {array<int,83> deck;array<int,27> rot,order;int q=0,b=-1,c=-1,tag=0,w=0,vow=0,ch=0,h=0,v0=0,v1=0,j=0,dir=1,g1=0,g2=0,run=0,sheet=0,align=0;State(){iota(deck.begin(),deck.end(),0);rot.fill(0);iota(order.begin(),order.end(),0);}};
// kind: 0 finite,1 deck,2 old transducer,3 context/feedback,4 wrapped operator.
// old design ids follow the18member1131/1133 catalogue; new ids the24member1137catalogue.
int site(int kind,int model,int k,State&s,int a,int t,int n,int A,const int*act,const int*sz,const int*ctx){
 if(kind==0)return (s.q+3*a)%n;
 if(kind==1)return s.deck[3*a];
 if(kind==4)return s.deck[a];
 if(kind==2){
  if(model==4||model==5||model==14){int col=model==5?(a+s.b+1)%A:model==14?(a+(k+1)*s.sheet)%A:a;return act[col*n+s.q];}
  int m=sz[a],off=accumulate(sz,sz+a,0),r=0;
  if(model==12||model==13)return off+s.rot[a];
  if(model==0)r=t+(a%3+1)*s.w+k*a;
  if(model==1)r=t+(a%3+1)*s.w+(a%2+1)*s.vow+k*a;
  if(model==2)r=t+(a%3+1)*s.ch+k*a;
  if(model==3)r=t+(s.b+1)*(a+1)+(s.b+1)*(s.b+1)+k*a;
  if(model==6||model==7||model==8||model==15)r=t+k*a;
  if(model==9)r=a==s.b?s.tag+1:t+k*a;
  if(model==10)r=a==s.b?0:1+md(s.b+1+k,max(1,m-1));
  if(model==11)r=t*(t+1)/2+k*a;
  if(model==16||model==17)r=t+k*a+(1+a%3)*s.w+(model==17?(1+a%2)*s.vow:0);
  return off+md(r,m);
 }
 int M=n-1;static array<vector<int>,84>cache;auto&units=cache[n];if(units.empty())for(int x=1;x<M;x++)if(gcd(x,M)==1)units.push_back(x);int mul=units[k%units.size()];
 if(model>=16){int r=0;
  if(model==16||model==17||model==18)r=ctx[(((k*(A+1)+s.b+1)*(A+1)+s.c+1)*A)+a];
  if(model==19)r=md(units[md(s.b+1+k,4)%units.size()]*a+(s.b+1)*(s.c+2),M);
  if(model==20)r=md(mul*a+(s.b+1)*(s.b+1)+k*(s.b+1),M);
  if(model==21)r=md(mul*a+(s.b+1)*(s.b+2)/2+k*md(s.b+1,3),M);
  if(model==22)r=md(mul*(a+s.b-s.c),M);
  if(model==23)r=md(mul*a+(s.b+1)*(1+min(4,s.run)),M);
  return (s.q+r+1)%n;
 }
 int h=0;
 if(model==0)h=s.g1*(s.g1+1)/2+s.g1*s.g2+k*t;
 if(model==1)h=s.h;
 if(model==2)h=(s.g1-s.g2)*(s.g1-s.g2)+(s.g1+1)*(s.g1>s.g2?1:-1)+k*t;
 if(model==3||model==4||model==12||model==13)h=s.j?s.v1:s.v0;
 if(model==5)h=(s.b+1)*(s.c+1)+(s.b-s.c)*(s.b-s.c)+t;
 if(model==6||model==7)h=s.h;
 if(model==8)h=t;
 if(model==9)h=t*(t+1)/2;
 if(model==10)h=(s.b+1)*(s.b+1)+k*(s.b+1);
 if(model==11)h=(s.b+1)*(s.b+2)/2+k*md(s.b+1,3);
 if(model==14)h=s.b+1+k*(s.c+1)*(s.c+1);
 if(model==15)h=(s.b+1)*(s.b+2);
 int aa=a;if(model==15)aa=find(s.order.begin(),s.order.begin()+A,a)-s.order.begin();int rank=md(mul*aa+h,M);return rank>=s.q?rank+1:rank;
}
void update(int kind,int model,int k,State&s,int a,int z,int g,int t,int n,int A,const int*act,const int*sz){
 if(kind==0){s.q=act[(a%2)*n+s.q];return;}
 if(kind==1||kind==4){auto old=s.deck;int c=kind==1?a%2:a;for(int x=0;x<n;x++)s.deck[x]=old[act[c*n+x]];return;}
 if(kind==2){
  if(model==12){for(int j=0;j<A;j++)s.rot[j]=md(s.rot[j]+(j==a?1:1+(j+1)*(s.b+1)+(a+1)*(a+1)+k*j),sz[j]);}
  if(model==13){s.rot[a]=md(s.rot[a]+1+(sz[a]>1?s.h%(sz[a]-1):0),sz[a]);s.h=(37*s.h+a+1)%n;if(a==A-1){s.rot.fill(0);s.h=0;}}
  if(model==14)s.sheet^=a%2;
  s.tag=z-accumulate(sz,sz+a,0);s.w+=a==A-1;s.vow+=(a==0||a==4||a==8||a==14||a==20);s.ch+=s.b>=0&&s.b!=a;
 }else{
  int M=n-1;
  if(model==1)s.h=(s.h+g+1)%M;
  if(model==3||model==4||model==12||model==13){int&v=s.j?s.v1:s.v0;v=md(v+1+(a+1)*(a+1)+s.b+1,M);if(model==3)s.j^=a==A-1;if(model==4)s.j=((a==0||a==4||a==8||a==14||a==20)+(a!=s.b))%2;if(model==12)s.j^=1;if(model==13)s.j^=(a==A-1||s.b==A-1);}
  if(model==6)s.h=md(s.h+1+(a+1)*(a+1)+k*(a==0||a==4||a==8||a==14||a==20),M);
  if(model==7){if(s.b>=0&&a<s.b)s.dir=-s.dir;s.h=md(s.h+s.dir*(a+1),M);}
  auto old=s.order;int at=1;s.order[0]=a;for(int j=0;j<A;j++)if(old[j]!=a)s.order[at++]=old[j];s.g2=s.g1;s.g1=g;s.run=a==s.b?s.run+1:1;
 }
 s.q=z;s.c=s.b;s.b=a;
}
extern "C" int rc_hist(int kind,int model,int n,int A,int K,const int*acts,const int*sz,const int*ctx,const int*ct,int H,int*hist,int*reach){
 fill(hist,hist+H+1,0);int rmin=A,rmax=0;
 for(int k=0;k<K;k++)for(int u=1;u<n;u++)if(gcd(u,n)==1)for(int v=0;v<n;v++){
  State s;if(kind==3)s.q=n-1;int t=0;const int*act=acts+k*(kind==0||kind==1?2:A)*n;
  for(;t<H;t++){int chosen=-1,zchoice=-1;array<bool,83>seen{};int r=0;
   for(int a=0;a<A;a++){int z=site(kind,model,k,s,a,t,n,A,act,sz,ctx);if(!seen[z])r++;seen[z]=true;if(md(u*z+v,n)==ct[t]){chosen=a;zchoice=z;}}
   rmin=min(rmin,r);rmax=max(rmax,r);if(chosen<0)break;update(kind,model,k,s,chosen,zchoice,ct[t],t,n,A,act,sz);
  }hist[t]++;
 }reach[0]=rmin;reach[1]=rmax;return 0;
}
// Full source branching, no inverse or trie; return the complete accepted key set.
extern "C" int rc_dfs(int family,int n,int A,const int*act,const int*ct,int H,int*out){
 int count=0;for(int u=1;u<n;u++)if(gcd(u,n)==1)for(int v=0;v<n;v++){
  function<bool(int,State)>visit=[&](int t,State s){if(t==H)return true;for(int a=0;a<A;a++){int z=family?s.deck[3*a]:(s.q+3*a)%n;if(ct[t]>=0&&md(u*z+v,n)!=ct[t])continue;State ns=s;update(family,0,0,ns,a,z,ct[t],t,n,A,act,nullptr);if(visit(t+1,ns))return true;}return false;};
  if(visit(0,State())){out[2*count]=u;out[2*count+1]=v;count++;}
 }return count;
}
#include <chrono>
extern "C" int rc_partial(int kind,int model,int n,int A,int K,const int*acts,const int*sz,const int*ctx,const int*ct,int H,double cap,int*out,int64_t*info){
 auto began=chrono::steady_clock::now();int64_t nodes=0;int count=0;bool capped=false;
 for(int k=0;k<K;k++)for(int u=1;u<n;u++)if(gcd(u,n)==1)for(int v=0;v<n;v++){
  const int*act=acts+k*(kind==0||kind==1?2:A)*n;State start;if(kind==3)start.q=n-1;unordered_set<string>failed;
  function<bool(int,State)>visit=[&](int t,State s){nodes++;if((nodes&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-began).count()>cap){capped=true;return false;}if(t==H)return true;
   // Plain forward DFS still considers every source letter. Cache only an
   // already exhausted, byte-identical physical state for this exact key.
   // FINITE/DECK have no source-history register beyond q/the current deck.
   string signature;if(kind<2){signature.push_back(char(t));if(kind==0)signature.push_back(char(s.q));else for(int j=0;j<n;j++)signature.push_back(char(s.deck[j]));if(failed.count(signature))return false;}
   for(int a=0;a<A;a++){int z=site(kind,model,k,s,a,t,n,A,act,sz,ctx);int g=md(u*z+v,n);if(ct[t]>=0&&g!=ct[t])continue;State ns=s;update(kind,model,k,ns,a,z,g,t,n,A,act,sz);if(visit(t+1,ns))return true;if(capped)return false;}if(kind<2)failed.insert(signature);return false;};
  if(visit(0,start)){out[3*count]=k;out[3*count+1]=u;out[3*count+2]=v;count++;}if(capped){info[0]=nodes;info[1]=count;return -1;}
 }info[0]=nodes;info[1]=count;return 0;
}
extern "C" int rc_mask(int model,int n,int A,const int*sz,const int*ctx,double cap,int*out){
 auto began=chrono::steady_clock::now();bool capped=false;int64_t nodes=0;State x,y;x.q=y.q=n-1;int dummy=0;array<int,49>aout{},bout{};
 function<bool(int,State,State)>dfs=[&](int t,State s,State r){nodes++;if((nodes&1023)==0&&chrono::duration<double>(chrono::steady_clock::now()-began).count()>cap){capped=true;return false;}if(t==49)return true;bool eq=t<24||(t>=28&&t<32)||t>=36;
  // Fixed common zero prefix is a positive witness restriction only.
  int lim=t<24?1:A;for(int a=0;a<lim;a++){int z=site(3,model,0,s,a,t,n,A,&dummy,sz,ctx);for(int b=0;b<lim;b++){int zz=site(3,model,0,r,b,t,n,A,&dummy,sz,ctx);if((z==zz)!=eq)continue;State ns=s,nr=r;update(3,model,0,ns,a,z,z,t,n,A,&dummy,sz);update(3,model,0,nr,b,zz,zz,t,n,A,&dummy,sz);aout[t]=a;bout[t]=b;if(dfs(t+1,ns,nr))return true;if(capped)return false;}}return false;};
 if(dfs(0,x,y)){copy(aout.begin(),aout.end(),out);copy(bout.begin(),bout.end(),out+49);return 1;}return capped?-1:0;
}
extern "C" int rc_packet(int model,int n,int A,const int*ctx,const int*charts,const int*lens,int B,const int*ct,double cap,int*out,int*textout,int*info){
 auto began=chrono::steady_clock::now();int tested=0;int count=0,dummy=0;array<int,27>sz{};int total=accumulate(lens,lens+B,0);vector<int>text(total);
 for(int k=0;k<4;k++)for(int u=1;u<n;u++)if(gcd(u,n)==1)for(int v=0;v<n;v++){
  if((tested&127)==0&&chrono::duration<double>(chrono::steady_clock::now()-began).count()>cap){info[0]=tested;info[1]=count;return -1;}tested++;
  bool good=true;int at=0;for(int body=0;body<B&&good;body++){State s;s.q=n-1;const int*C=charts+(k*B+body)*n;
   for(int t=0;t<lens[body];t++,at++){
    int chosen=-1,raw=-1,phys=-1;for(int a=0;a<A;a++){int z=site(3,model,k,s,a,t,n,A,&dummy,sz.data(),ctx);int p=z;
     if(t>=49){if(model>=16)p=(C[z]+s.align)%n;else{int rank=z-(z>s.q),j=0;for(int i=0;i<n;i++)if(C[i]!=s.q){if(j++==rank){p=C[i];break;}}}}
     if(md(u*p+v,n)==ct[at]){chosen=a;raw=z;phys=p;break;}
    }if(chosen<0){good=false;break;}text[at]=chosen;
    update(3,model,k,s,chosen,model>=16?raw:phys,ct[at],t,n,A,&dummy,sz.data());if(model>=16&&t==48)s.align=md(phys-C[raw],n);
   }
  }if(good){out[3*count]=k;out[3*count+1]=u;out[3*count+2]=v;copy(text.begin(),text.end(),textout+count*total);count++;}
 }info[0]=tested;info[1]=count;return 0;
}
