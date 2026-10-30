// Synthetic persistent-key path census and fully adapted one-step SMC, one thread.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
struct Key {int N,A,kind,d,guard,spare; array<uint8_t,83> deck,S,read; array<array<uint8_t,83>,30> U;};
struct State {array<uint8_t,83>D;array<int,3> h{0,0,0},q{-1,-1,-1};int last=-1;};
struct Particle {State l,r;int cx,cy,edit=1,phase=0,len=0,count=0,runm=-1,runplain=0,runticks=0,e1=-1,e2=-1;};
struct Book {int A;vector<vector<double>> p;const double* dist(int c,int order=3)const{return &p[order][(size_t)c*A];}};
template<class T>T rd(ifstream&f){T x;f.read((char*)&x,sizeof x);if(!f)throw runtime_error("packet read");return x;}
Key readkey(ifstream&f){Key k;k.N=rd<int>(f);k.A=rd<int>(f);k.kind=rd<int>(f);k.d=rd<int>(f);k.guard=rd<int>(f);k.spare=rd<int>(f);f.read((char*)k.deck.data(),k.N);f.read((char*)k.S.data(),k.N);f.read((char*)k.read.data(),k.A);for(int a=0;a<k.A;a++)f.read((char*)k.U[a].data(),k.N);return k;}
Book readbook(ifstream&f){Book b;b.A=rd<int>(f);int rows=1;for(int o=0;o<4;o++){b.p.emplace_back(rows*b.A);f.read((char*)b.p.back().data(),rows*b.A*sizeof(double));rows*=b.A;}return b;}
int emit(const Key&k,const State&s,int a){int z=a;if(k.kind==1)z=((s.h[0]+s.h[1]+s.h[2]-a)%k.A+k.A)%k.A;if(k.kind==2)for(int q:s.q)if(q>=0)z+=q+1;int raw=s.D[k.read[z%k.A]];return (k.guard&&raw==s.last)?s.D[k.spare]:raw;}
void update(const Key&k,State&s,int a,int out){int old=k.d?s.q[0]:a;auto &u=old<0?k.S:k.U[old];auto D=s.D;for(int j=0;j<k.N;j++)s.D[j]=D[u[j]];if(k.kind==1){s.h[0]=s.h[1];s.h[1]=s.h[2];s.h[2]=a;}if(k.d){s.q[0]=s.q[1];s.q[1]=s.q[2];s.q[2]=a;}s.last=out;}
State warm(const Key&k,const vector<int>&op){State s;s.D=k.deck;for(int a:op){int o=emit(k,s,a);update(k,s,a,o);}return s;}
// Same pure automata as step600. target4 is prefix of T1, target5 all unequal.
bool autom(int target,int t,int horizon,bool eq,const Particle&p,int&phase,int&len,int&count,int&stage){phase=p.phase;len=p.len;count=p.count;stage=min(p.phase,3);if(target==1||target==4){stage=t<4?0:t<8?1:t<12?2:3;return eq==!(t<4||(t>=8&&t<12));}if(target==5){stage=0;return !eq;}
if(target==7){stage=3;bool wanted=t<24||!((t-24)<4||((t-24)>=8&&(t-24)<12));return eq==wanted;}if(target==2){if(t==0&&eq)return false;int old=phase;bool same=(eq&&(old==1||old==3))||(!eq&&(old==0||old==2));bool trans=!same&&old<4;if(trans)phase++;len=same?len+1:trans?1:len;int limits[]={6,8,6,13,99};bool alive=len<=limits[min(phase,4)];alive &= !(old==3&&!eq);if(phase==3&&len>=13)phase=4;if(old==4){phase=4;alive=true;}if(t==horizon-1)alive &= phase==4;return alive;}
if(target==3){if(t>0)count+=eq;stage=3;return count+horizon-t-1>=18;}
if(target==6){len=eq?len+1:0;phase=max(phase,(int)(len>=13));stage=3;return (phase>0||len+horizon-t-1>=13)&&(t!=horizon-1||phase>0);}
throw runtime_error("target");}
struct Choice {int a,b,e;double mass;};
// Enumerates the full source law, including forced-unequal fallback and S2 transitions.
vector<Choice> choices(const Book&b,const Particle&p,int source,int t,double rate,bool mutation=false){
 vector<Choice>v;double pe=source==1?(t<4||(t>=8&&t<12)?1:0):source==3?(t==0?1:0):source==4?(t==p.e1||t==p.e2?1:0):source==5?(t==24||t==32?1:0):source==6?((t>=24&&(t<28||(t>=32&&t<36)))?1:0):t==0?1:p.edit?2./3:rate;
 const double*pl=b.dist(p.cx);int A=b.A;
 for(int a=0;a<A;a++)if(pl[a]>0){if(pe<1)v.push_back({a,a,0,pl[a]*(1-pe)});if(pe>0){int order=source==3?0:3,c=source==3?0:p.cy;const double*pr=b.dist(c,order);while(pr[a]>=1.-1e-14&&order>0){order--;int mod=1;for(int j=0;j<order;j++)mod*=A;c%=mod;pr=b.dist(c,order);}double den=1.-pr[a];if(den<=0)throw runtime_error("unequal source");for(int z=0;z<A;z++)if(z!=a&&(source==4||pr[z]>0))v.push_back({a,z,1,pl[a]*pe*(source==4?1./(A-1):pr[z]/(mutation?1:den))});}}
 return v;
}
struct Alive {Choice c;bool eq;int ph,len,ct,stage,ol,orr;};
vector<Alive> alive_options(const Book&b,const Key&k,const Key&other,const Particle&p,int source,int target,int t,int horizon,double rate,bool mutation,double&mass,array<double,4>&loss){
 auto ch=choices(b,p,source,t,rate,mutation);array<int,30>l,r;for(int a=0;a<b.A;a++){l[a]=emit(k,p.l,a);r[a]=emit(other,p.r,a);}vector<Alive>v;mass=0;loss.fill(0);
 for(auto c:ch){int ph,len,ct,stage;bool eq=l[c.a]==r[c.b];if(autom(target,t,horizon,eq,p,ph,len,ct,stage)){mass+=c.mass;v.push_back({c,eq,ph,len,ct,stage,l[c.a],r[c.b]});}else loss[stage]+=c.mass;}return v;
}
Particle advance(const Key&k,const Key&other,const Particle&p,const Alive&a,int A,int target){Particle x=p;if(target==2){if(p.phase==2&&a.eq){x.runm=0;for(int j=0;j<k.N;j++)x.runm+=p.l.D[j]!=p.r.D[j];}bool inrun=a.ph==3||(a.ph==4&&p.phase!=4);if(inrun){x.runplain+=a.c.a==a.c.b;x.runticks++;}}update(k,x.l,a.c.a,a.ol);update(other,x.r,a.c.b,a.orr);x.cx=(p.cx%(A*A))*A+a.c.a;x.cy=(p.cy%(A*A))*A+a.c.b;x.edit=a.c.e;x.phase=a.ph;x.len=a.len;x.count=a.ct;return x;}
Particle root(const Key&k,const Key&other,const Book&b,const vector<int>&op){Particle p;p.l=warm(k,op);p.r=warm(other,op);p.cx=0;for(int j=max(0,(int)op.size()-3);j<(int)op.size();j++)p.cx=p.cx*b.A+op[j];p.cy=p.cx;return p;}
uint64_t nodes,cap;double timelimit;chrono::steady_clock::time_point census_begin;bool capped;vector<uint64_t>cnt;vector<long double>mass;long double omitted=0;
void dfs(const Book&b,const Key&k,const Key&o,const Particle&p,int source,int target,int t,int horizon,long double w,double rate){
 if(capped){omitted+=w;return;}nodes++;if(nodes>=cap||(nodes%65536==0&&chrono::duration<double>(chrono::steady_clock::now()-census_begin).count()>timelimit)){capped=true;omitted+=w;return;}
 cnt[t]++;mass[t]+=w;if(t==horizon)return;double z;array<double,4>loss;auto opts=alive_options(b,k,o,p,source,target,t,horizon,rate,false,z,loss);
 for(auto a:opts){
 // Exact terminal-prefix aggregation: no materialized next deck is needed to prove
 // that no source-supported shared token can emit equally on the following tick.
 // Prefix counts/masses are retained even when the continuation is empty.
 bool prune=false;
 if(source==1&&(target==1||target==4)&&k.kind==0&&o.kind==0&&t+1<horizon&&!(t+1<4||(t+1>=8&&t+1<12))){
   prune=true;int cx=(p.cx%(b.A*b.A))*b.A+a.c.a;const double*pr=b.dist(cx);
   const auto&ul=k.U[a.c.a];const auto&ur=o.U[a.c.b];
   for(int x=0;x<b.A;x++)if(pr[x]>0){int l=p.l.D[ul[k.read[x]]],r=p.r.D[ur[o.read[x]]];if(k.guard&&l==a.ol)l=p.l.D[ul[k.spare]];if(o.guard&&r==a.orr)r=p.r.D[ur[o.spare]];if(l==r){prune=false;break;}}
 }
 if(prune){cnt[t+1]++;mass[t+1]+=w*a.c.mass;}
 else dfs(b,k,o,advance(k,o,p,a,b.A,target),source,target,t+1,horizon,w*a.c.mass,rate);
}
}
void census(const Book&b,const Key&k,const Key&o,Particle p,int source,int target,int horizon,uint64_t limit,double secs,double rate){census_begin=chrono::steady_clock::now();nodes=0;cap=limit;timelimit=secs;capped=false;omitted=0;cnt.assign(horizon+1,0);mass.assign(horizon+1,0);dfs(b,k,o,p,source,target,0,horizon,1,rate);cout<<"{\"capped\":"<<(capped?"true":"false")<<",\"nodes\":"<<nodes<<",\"count_by_depth\":[";for(int t=0;t<=horizon;t++)cout<<(t?",":"")<<cnt[t];cout<<"],\"mass_by_depth\":[";for(int t=0;t<=horizon;t++)cout<<(t?",":"")<<mass[t];cout<<"],\"omitted_prefix_mass_upper\":"<<omitted<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-census_begin).count()<<"}\n";}
void smc(const Book&b,const Key&k,const Key&o,Particle p,int source,int target,int horizon,int n,uint64_t seed,double rate,bool mutation){
 auto start=chrono::steady_clock::now();mt19937_64 gen(seed);auto unif=[&](){return generate_canonical<double,53>(gen);};vector<Particle>ps(n,p),next(n);if(source==4)for(auto &x:ps){x.e1=uniform_int_distribution<int>(0,24)(gen);x.e2=uniform_int_distribution<int>(0,23)(gen);if(x.e2>=x.e1)x.e2++;}double estimate=1;vector<double>fractions;array<double,4>bits{};int dead=-1;
 for(int t=0;t<horizon;t++){vector<double>w(n),cum(n);vector<vector<Alive>>opts(n);array<double,4>deaths{};double sum=0;
 for(int i=0;i<n;i++){array<double,4>loss;opts[i]=alive_options(b,k,o,ps[i],source,target,t,horizon,rate,mutation,w[i],loss);sum+=w[i];cum[i]=sum;for(int j=0;j<4;j++)deaths[j]+=loss[j];}
 double avg=sum/n;fractions.push_back(avg);estimate*=avg;if(sum==0){dead=t;break;}double loss=0;for(double d:deaths)loss+=d;if(avg<1&&loss>0)for(int j=0;j<4;j++)bits[j]+=-log2(avg)*deaths[j]/loss;
 // Parent weighted by exact incremental mass; conditional option from that parent.
 for(int i=0;i<n;i++){double u=unif()*sum;int parent=upper_bound(cum.begin(),cum.end(),u)-cum.begin();if(parent>=n)parent=n-1;auto &op=opts[parent];double pick=unif()*w[parent],run=0;size_t j=0;for(;j+1<op.size();j++){run+=op[j].c.mass;if(pick<run)break;}next[i]=advance(k,o,ps[parent],op[j],b.A,target);}ps.swap(next);
 }
 cout<<"{\"estimate\":"<<estimate<<",\"extinct\":"<<(estimate==0?"true":"false")<<",\"dead_tick\":";if(dead<0)cout<<"null";else cout<<dead;cout<<",\"particles\":"<<n<<",\"survival\":[";for(size_t i=0;i<fractions.size();i++)cout<<(i?",":"")<<fractions[i];cout<<"],\"stage_bits\":[";for(int j=0;j<4;j++)cout<<(j?",":"")<<bits[j];cout<<"]";
 if(target==2&&estimate>0){double moved=0,id=0,plain=0,ticks=0;for(auto &x:ps){moved+=x.runm;id+=x.runm==0;plain+=x.runplain;ticks+=x.runticks;}cout<<",\"diagnostic\":{\"moved_mean\":"<<moved/n<<",\"identity_fraction\":"<<id/n<<",\"plaintext_equal_fraction\":"<<(ticks?plain/ticks:0)<<"}";}
 cout<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
}
int main(int argc,char**argv){try{cout<<setprecision(19);ifstream f(argv[1],ios::binary);if(rd<int>(f)!=612)throw runtime_error("magic");auto b=readbook(f);auto k=readkey(f);auto o=readkey(f);int sz=rd<int>(f);vector<int>op(sz);for(auto&a:op)a=rd<int>(f);auto p=root(k,o,b,op);string mode=argv[2];int source=atoi(argv[3]),target=atoi(argv[4]),horizon=atoi(argv[5]);if(mode=="census")census(b,k,o,p,source,target,horizon,strtoull(argv[6],0,10),atof(argv[7]),atof(argv[8]));else smc(b,k,o,p,source,target,horizon,atoi(argv[6]),strtoull(argv[7],0,10),atof(argv[8]),argc>9&&atoi(argv[9]));}catch(exception&e){cerr<<e.what()<<endl;return 1;}}
