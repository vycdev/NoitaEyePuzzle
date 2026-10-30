// Exact quenched-key finite toy laws. Single thread, no data/file dependencies.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using P=array<int,9>;
struct Key {int N,A,kind,H; array<P,4> U;array<array<pair<int,int>,8>,4> tape;};
P ident(int N){P p{};for(int i=0;i<N;i++)p[i]=i;return p;}
P eject(P p,int a,int N,int A){bool origins[9]={};for(int j=0;j<A;j++)origins[p[j]]=true;if(origins[a]){int z=0;while(origins[z])z++;for(int j=0;j<N;j++)if(p[j]==a)p[j]=z;else if(p[j]==z)p[j]=a;}for(int j=0;j<A;j++)assert(p[j]!=a);return p;}
// kind 0=K0/full8; 1=LF4/core1; 2=LF4/core2; 3=LF4/TC8; 4=AS2; 5=AS3.
Key key(int N,int A,int q,int bits,int kind){
 Key k{};k.N=N;k.A=A;k.kind=kind;k.H=kind==0?0:kind==4?2:3;
 for(int a=0;a<A;a++){
  for(int j=0;j<8;j++){
   int b=(bits>>(2*a))&3,x=(a+j*(b+1))%N,y=(x+1+((a+j+b)%(N-1)))%N;
   assert(x!=y);k.tape[a][j]={x,y};
  }
  int dose=kind==1?1:kind==2?2:8;P T=ident(N);
  for(int j=0;j<dose;j++){auto [x,y]=k.tape[a][j];swap(T[x],T[y]);}
  P u{};for(int j=0;j<N;j++)u[j]=(T[j]+q)%N;
  // Full cores have the same positional no-double completion in all arms.
  k.U[a]=u; // raw exact k-swap core; full8 legality filtered below
 }
 return k;
}
struct State {P D;array<int,3> h{};int used=0,last=-1;};
State init(int N){State s{};s.D=ident(N);return s;}
int tick(const Key& k,State& s,int a){
 int N=k.N,A=k.A,h=0;for(int j=0;j<s.used;j++)h+=s.h[j];
 int site=(k.kind>=1&&k.kind<=3)?((h-a)%A+A)%A:a;
 int c=s.D[site];
 if(k.kind>=1&&k.kind<=3&&c==s.last)c=s.D[A];
 assert(c!=s.last);
 int action=(k.kind>=4)?(a+h)%A:a;
 P u=k.U[action];if(k.kind>=4)u=eject(u,a,N,A);
 State z=s;for(int j=0;j<N;j++)z.D[j]=s.D[u[j]];
 if(k.H){if(z.used<k.H)z.h[z.used++]=a;else{for(int j=1;j<k.H;j++)z.h[j-1]=z.h[j];z.h[k.H-1]=a;}}
 z.last=c;s=z;return c;
}
// Independently written inverse-site engine, guard is a temporary face-position swap.
struct InvState {P pos;vector<int> h;int last=-1;};
int tick_inv(const Key&k,InvState&s,int a){
 int h=0;for(int x:s.h)h+=x;int r=(k.kind>=1&&k.kind<=3)?((h-a)%k.A+k.A)%k.A:a;
 P pos=s.pos;if(k.kind>=1&&k.kind<=3&&s.last>=0&&pos[s.last]<k.A){int z=0;while(pos[z]!=k.A)z++;swap(pos[z],pos[s.last]);}
 int c=0;while(pos[c]!=r)c++;assert(c!=s.last);
 int aa=k.kind>=4?(a+h)%k.A:a;P u=k.U[aa];
 if(k.kind>=4){bool O[9]={};for(int j=0;j<k.A;j++)O[u[j]]=true;if(O[a]){int e=0;while(O[e])e++;for(int j=0;j<k.N;j++)if(u[j]==a)u[j]=e;else if(u[j]==e)u[j]=a;}}
 P v{};for(int j=0;j<k.N;j++)v[u[j]]=j;for(int j=0;j<k.N;j++)s.pos[j]=v[s.pos[j]];
 s.h.push_back(a);if(int(s.h.size())>k.H)s.h.erase(s.h.begin());s.last=c;return c;
}
struct Obs{double S=0,rho=0,early=0,total=0,iso=0;};
Obs obs(const array<int,8>&x,const array<int,8>&y){
 Obs z;int mask=0,local=0;for(int t=3;t<8;t++){mask|=1<<x[t];bool rep=false;for(int j=max(3,t-2);j<t;j++)rep|=x[j]==x[t];local+=rep;}
 z.S=__builtin_popcount(unsigned(mask));z.rho=local/4.0;
 for(int t=0;t<8;t++){bool eq=x[t]==y[t];z.total+=eq;if(t<2)z.early+=eq;}
 z.iso=1;for(int t=3;t<8;t++)for(int u=3;u<t;u++)if((x[t]==x[u])!=(y[t]==y[u]))z.iso=0;
 return z;
}
struct Sum{
 long double count=0,S=0,SS=0,rho=0,rhorho=0,early=0,total=0,ee=0,tt=0,et=0,iso=0,isoS=0,isorho=0;array<long double,10>hist{};
 void add(Obs z){count++;S+=z.S;SS+=z.S*z.S;rho+=z.rho;rhorho+=z.rho*z.rho;early+=z.early;total+=z.total;ee+=z.early*z.early;tt+=z.total*z.total;et+=z.early*z.total;iso+=z.iso;isoS+=z.iso*z.S;isorho+=z.iso*z.rho;hist[int(z.S)]++;}
};
void dfs(const Key&k,int t,State x,State y,array<int,8>&xx,array<int,8>&yy,Sum&sum){
 if(t==8){sum.add(obs(xx,yy));return;}
 for(int a=0;a<k.A;a++){State u=x,v=y;xx[t]=tick(k,u,a);yy[t]=tick(k,v,a);dfs(k,t+1,u,v,xx,yy,sum);}
}
int main(int argc,char**argv){
 assert(argc==2);ofstream out(argv[1]);out<<setprecision(16);mt19937_64 rng(397000003);
 for(int N=6;N<=9;N++)for(int A=2;A<=4;A++)for(int arm=0;arm<=5;arm++){
  Sum exact,sim;int nk=0;vector<Key>keys;
  for(int q=0;q<N;q++)for(int bits=0;bits<(1<<(2*A));bits++){
   Key full=key(N,A,q,bits,0);bool legal=true;
   for(int a=0;a<A;a++)for(int r=0;r<A;r++)if(full.U[a][r]==a)legal=false;
   if(!legal)continue;
   Key k=key(N,A,q,bits,arm);keys.push_back(k);State x=init(N),y=init(N);tick(k,x,0);tick(k,y,1);array<int,8>xx{},yy{};dfs(k,0,x,y,xx,yy,exact);
  }
  // Brute force simulation uses inverse sites; uniform bounded sampling, no modulo bias.
  nk=int(keys.size());assert(nk>0);const int MC=100000;uniform_int_distribution<int>kd(0,nk-1),ad(0,A-1);
  for(int draw=0;draw<MC;draw++){
   const Key&k=keys[kd(rng)];InvState x{ident(N),{},-1},y=x;tick_inv(k,x,0);tick_inv(k,y,1);array<int,8>xx{},yy{};
   for(int t=0;t<8;t++){int a=ad(rng);xx[t]=tick_inv(k,x,a);yy[t]=tick_inv(k,y,a);}sim.add(obs(xx,yy));
  }
  auto mean=[](long double s,long double n){return double(s/n);};
  double ES=mean(exact.S,exact.count),ER=mean(exact.rho,exact.count),E=double(exact.early/exact.total);
  double seS=sqrt(max(0.0,mean(sim.SS,sim.count)-pow(mean(sim.S,sim.count),2))/MC);
  double seR=sqrt(max(0.0,mean(sim.rhorho,sim.count)-pow(mean(sim.rho,sim.count),2))/MC);
  double ehat=double(sim.early/sim.total),v=mean(sim.ee-2*ehat*sim.et+ehat*ehat*sim.tt,sim.count);
  double seE=sqrt(max(0.0,v)/MC)/mean(sim.total,sim.count);
  auto zscore=[](double diff,double se){return se>0?abs(diff)/se:(abs(diff)<1e-14?0:1e99);};
  double zS=zscore(mean(sim.S,sim.count)-ES,seS),zR=zscore(mean(sim.rho,sim.count)-ER,seR),zE=zscore(ehat-E,seE);
  bool pass=max({zS,zR,zE})<=3.0;
  out<<"{\"N\":"<<N<<",\"A\":"<<A<<",\"arm\":"<<arm<<",\"keys\":"<<nk<<",\"exact_draws\":"<<double(exact.count)<<",\"L\":5,\"support\":"<<ES<<",\"delta\":"<<ES/5<<",\"rho2\":"<<ER<<",\"E2of8\":"<<E<<",\"aligned_probability\":"<<double(exact.iso/exact.count)<<",\"aligned_support\":"<<double(exact.isoS/exact.iso)<<",\"aligned_rho2\":"<<double(exact.isorho/exact.iso)<<",\"MC\":"<<MC<<",\"simulation_support\":"<<mean(sim.S,sim.count)<<",\"simulation_rho2\":"<<mean(sim.rho,sim.count)<<",\"simulation_E\":"<<ehat<<",\"se_support\":"<<seS<<",\"se_rho\":"<<seR<<",\"se_E\":"<<seE<<",\"z_support\":"<<zS<<",\"z_rho\":"<<zR<<",\"z_E\":"<<zE<<",\"pass\":"<<(pass?"true":"false")<<",\"support_pmf\":[";
  for(int s=0;s<=N;s++){if(s)out<<",";out<<double(exact.hist[s]/exact.count);}out<<"]}\n";out.flush();
  cerr<<"N"<<N<<" A"<<A<<" arm"<<arm<<" exact="<<double(exact.count)<<" maxz="<<max({zS,zR,zE})<<" "<<(pass?"PASS":"FAILED_CONTROL")<<endl;
 }
}
