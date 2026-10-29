// Independent exhaustive physical census. Single-thread; no historical implementation.
#include <array>
#include <vector>
#include <fstream>
#include <iostream>
#include <cassert>
#include <algorithm>
#include <string>
using namespace std;
using I=array<int,9>;
struct State{I d{},loc{};array<int,3> h{};int nh=0,last=-1;};
struct Key{int N,A;I S{};array<I,4> U{},V{};};
Key key(int N,int A){Key k{};k.N=N;k.A=A;for(int i=0;i<N;i++)k.S[i]=i;for(int a=0;a<A;a++)swap(k.S[a],k.S[a+A]);for(int a=0;a<A;a++){k.U[a]=k.S;int r=(a+1)%A;swap(k.U[a][r],k.U[a][r+A]);for(int p=0;p<N;p++)k.V[a][k.U[a][p]]=p;}return k;}
State reset(Key k){State s;for(int i=0;i<k.N;i++)s.d[i]=s.loc[i]=i;return s;}
struct Frame{I bank{},full{};int active=0,pos=-1;};
Frame frame(const Key&k,const State&s,bool lf,bool guard){Frame f;I tmp=s.d;int pos=-1;if(s.last>=0)pos=s.loc[s.last];f.pos=pos;f.active=guard&&pos>=0&&pos<k.A;if(f.active)swap(tmp[pos],tmp[k.A]);f.full=tmp;int sum=0;for(int i=0;i<s.nh;i++)sum+=s.h[i];for(int a=0;a<k.A;a++){int p=lf?(sum-a+3*k.A)%k.A:a;f.bank[a]=tmp[p];f.full[a]=tmp[p];
 // Independent face-location bank, without gathered deck.
 int site=(guard&&pos==p&&pos>=0&&pos<k.A)?k.A:p;int face=-1;for(int c=0;c<k.N;c++)if(s.loc[c]==site)face=c;assert(face==f.bank[a]);}
 return f;}
State step(const Key&k,State s,int a,bool lf,bool guard,int &c,int &active,int &changed){auto f=frame(k,s,lf,guard);c=f.bank[a];active=f.active;int sum=0;for(int i=0;i<s.nh;i++)sum+=s.h[i];int req=lf?(sum-a+3*k.A)%k.A:a;changed=c!=s.d[req];
 // Independent inverse physical decode.
 int site=s.loc[c];if(guard&&f.active){assert(c!=s.last);if(site==k.A)site=f.pos;}assert(site>=0&&site<k.A);int decoded=lf?(sum-site+3*k.A)%k.A:site;assert(decoded==a);
 State t=s;for(int p=0;p<k.N;p++)t.d[p]=s.d[k.U[a][p]];for(int face=0;face<k.N;face++)t.loc[face]=k.V[a][s.loc[face]];for(int p=0;p<k.N;p++)assert(t.loc[t.d[p]]==p);
 if(t.nh<3)t.h[t.nh++]=a;else{t.h[0]=t.h[1];t.h[1]=t.h[2];t.h[2]=a;}t.last=c;return t;}
struct Counter{I f{},g{},bf{},bg{},raw{},eff{};int first=-1,rawfirst=-1,efffirst=-1,bankfirst=-1;array<int,12> x{},y{};int count=0;long long guards=0,changes=0;Counter(){f.fill(-1);g.fill(-1);bf.fill(-1);bg.fill(-1);}};
void add(Counter &z,const Key&k,const State&l,const State&r,const Frame&fl,const Frame&fr,int a,int t){if(t==0){for(int p=0;p<k.N;p++){z.raw[l.d[p]]=r.d[p];z.eff[fl.full[p]]=fr.full[p];}}
 bool rf=false,ef=false;for(int b=0;b<k.A;b++){rf|=z.raw[fl.bank[b]]!=fr.bank[b];ef|=z.eff[fl.bank[b]]!=fr.bank[b];int x=fl.bank[b],y=fr.bank[b];if((z.bf[x]>=0&&z.bf[x]!=y)||(z.bg[y]>=0&&z.bg[y]!=x)){if(z.bankfirst<0)z.bankfirst=t;}else{z.bf[x]=y;z.bg[y]=x;}}
 if(rf&&z.rawfirst<0)z.rawfirst=t;if(ef&&z.efffirst<0)z.efffirst=t;int x=fl.bank[a],y=fr.bank[a];bool bad=(z.f[x]>=0&&z.f[x]!=y)||(z.g[y]>=0&&z.g[y]!=x),kb=false;for(int j=0;j<z.count;j++)kb|=(z.x[j]==x)!=(z.y[j]==y);if(z.first<0){assert(bad==kb);if(bad)z.first=t;else{z.f[x]=y;z.g[y]=x;}}z.x[z.count]=x;z.y[z.count++]=y;z.guards+=fl.active+fr.active;
 int sumL=0,sumR=0;for(int j=0;j<l.nh;j++)sumL+=l.h[j];for(int j=0;j<r.nh;j++)sumR+=r.h[j]; // changes supplied by requested selection below
}
struct Row{long long paths=0,vis=0,raw=0,eff=0,bank=0,guards=0,changes=0;array<array<long long,13>,4> hist{};};
array<array<Row,12>,2> rows;long long ticks=0;
void visit(const Key&k,State l,State r,bool lf,bool guard,int depth,int H,array<Counter,2> z){
 for(int b=0;b<2;b++){int burn=3*b;if(depth<burn)continue;auto &v=rows[b][depth];auto &c=z[b];v.paths++;v.vis+=c.first>=0;v.raw+=c.rawfirst>=0;v.eff+=c.efffirst>=0;v.bank+=c.bankfirst>=0;v.guards+=c.guards;v.changes+=c.changes;if(depth==H){array<int,4> fs={c.first,c.rawfirst,c.efffirst,c.bankfirst};for(int m=0;m<4;m++)v.hist[m][fs[m]<0?12:fs[m]]++;}}
 if(depth==H)return;auto fl=frame(k,l,lf,guard),fr=frame(k,r,lf,guard);
 for(int a=0;a<k.A;a++){auto zz=z;for(int b=0;b<2;b++)if(depth>=3*b)add(zz[b],k,l,r,fl,fr,a,depth-3*b);int cl,cr,al,ar,xl,xr;auto nl=step(k,l,a,lf,guard,cl,al,xl),nr=step(k,r,a,lf,guard,cr,ar,xr);ticks+=2;for(int b=0;b<2;b++)if(depth>=3*b)zz[b].changes+=xl+xr;
 for(int b=0;b<2;b++)if(depth>=3*b)for(int p=0;p<k.N;p++)assert(zz[b].raw[nl.d[p]]==nr.d[p]);visit(k,nl,nr,lf,guard,depth+1,H,zz);}}
int main(int argc,char**argv){assert(argc==3);string out=argv[1];int pilot=stoi(argv[2]);ofstream csv(out+"/finite.csv"),hist(out+"/finite_hist.csv");csv<<"N,A,mode,guard,burn,depth,paths,visited_conflicts,raw_bank_failures,effective_bank_failures,all_letter_conflicts,guard_activations,selected_changes\n";hist<<"N,A,mode,guard,burn,metric,first_conflict,count\n";array<int,4> Ns={6,7,8,9},As={2,3,4,4},Hs={10,7,6,6};
 for(int cell=0;cell<(pilot?1:4);cell++)for(int lf=0;lf<2;lf++)for(int guard=0;guard<2;guard++){int N=Ns[cell],A=As[cell],H=pilot?6:Hs[cell];auto k=key(N,A);rows={};for(int p=0;p<A*A;p++)for(int q=0;q<A*A;q++){State l=reset(k),r=reset(k);int c,g,x;l=step(k,l,p/A,lf,guard,c,g,x);l=step(k,l,p%A,lf,guard,c,g,x);r=step(k,r,q/A,lf,guard,c,g,x);r=step(k,r,q%A,lf,guard,c,g,x);visit(k,l,r,lf,guard,0,H,{});}
 for(int b=0;b<2;b++)for(int d=3*b;d<=H;d++){auto &v=rows[b][d];csv<<N<<','<<A<<','<<(lf?"LF4":"K0")<<','<<guard<<','<<3*b<<','<<d<<','<<v.paths<<','<<v.vis<<','<<v.raw<<','<<v.eff<<','<<v.bank<<','<<v.guards<<','<<v.changes<<'\n';if(d==H)for(int m=0;m<4;m++)for(int t=0;t<13;t++)if(v.hist[m][t])hist<<N<<','<<A<<','<<(lf?"LF4":"K0")<<','<<guard<<','<<3*b<<','<<array<string,4>{"visited","raw","effective","all_letter"}[m]<<','<<(t==12?"censored":to_string(t))<<','<<v.hist[m][t]<<'\n';}
 cerr<<"cell "<<N<<' '<<lf<<' '<<guard<<" completed\n";}
 ofstream meta(out+"/finite_validation.json");meta<<"{\"dual_physical_ticks\":"<<ticks<<",\"inverse_roundtrips\":"<<ticks<<",\"visited_counters_agree\":true,\"all_shorter_prefixes\":true,\"weighting\":\"none\"}\n";
}
