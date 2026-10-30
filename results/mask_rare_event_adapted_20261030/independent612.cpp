// Independent scalar exhaustive check: face -> location representation.
// No simulation/transition/automaton functions are shared with adapted612.cpp.
#include <array>
#include <vector>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <cmath>
#include <algorithm>
#include <chrono>
using namespace std;
template<class T>T readv(ifstream&f){T x;f.read((char*)&x,sizeof x);return x;}
struct Machine{int n,a,kind,delay,guard,spare;array<int,83> initial,base;array<int,30>read;array<array<int,83>,30>inverse;};
struct Snapshot{array<int,83>location;array<int,3>history{0,0,0},queue{-1,-1,-1};int previous=-1;};
struct Model{int a;vector<vector<double>>prob;const double* law(int context,int order)const{return &prob[order][(size_t)context*a];}};
Model getmodel(ifstream&f){Model x;x.a=readv<int>(f);int size=1;for(int o=0;o<4;o++){x.prob.emplace_back(size*x.a);f.read((char*)x.prob.back().data(),size*x.a*sizeof(double));size*=x.a;}return x;}
Machine getmachine(ifstream&f){Machine m;m.n=readv<int>(f);m.a=readv<int>(f);m.kind=readv<int>(f);m.delay=readv<int>(f);m.guard=readv<int>(f);m.spare=readv<int>(f);for(int pos=0;pos<m.n;pos++)m.initial[readv<unsigned char>(f)]=pos;for(int pos=0;pos<m.n;pos++)m.base[readv<unsigned char>(f)]=pos;for(int a=0;a<m.a;a++)m.read[a]=readv<unsigned char>(f);for(int a=0;a<m.a;a++)for(int pos=0;pos<m.n;pos++)m.inverse[a][readv<unsigned char>(f)]=pos;return m;}
int face(const Machine&m,const Snapshot&s,int letter){int shift=0;if(m.kind==1){for(int x:s.history)shift+=x;letter=(shift-letter+30*m.a)%m.a;}if(m.kind==2){for(int x:s.queue)if(x!=-1)shift+=x+1;letter=(letter+shift)%m.a;}int pos=m.read[letter];if(m.guard&&s.previous>=0&&s.location[s.previous]==pos)pos=m.spare;for(int f=0;f<m.n;f++)if(s.location[f]==pos)return f;abort();}
Snapshot move(const Machine&m,Snapshot s,int letter,int emitted){int committed=m.delay?s.queue[0]:letter;const auto&inverse=committed<0?m.base:m.inverse[committed];for(int f=0;f<m.n;f++)s.location[f]=inverse[s.location[f]];s.history={s.history[1],s.history[2],letter};if(m.delay)s.queue={s.queue[1],s.queue[2],letter};s.previous=emitted;return s;}
array<unsigned long long,6>paths{};array<long double,6>mass{};
void enumerate(const Model&b,const Machine&l,const Machine&r,const Snapshot&x,const Snapshot&y,int cx,int cy,int depth,long double weight){paths[depth]++;mass[depth]+=weight;if(depth==5)return;bool unequal=depth<4;auto left=b.law(cx,3);array<int,30>lf,rf;for(int a=0;a<b.a;a++){lf[a]=face(l,x,a);rf[a]=face(r,y,a);}for(int a=0;a<b.a;a++)if(left[a]>0){if(!unequal){if(lf[a]==rf[a])enumerate(b,l,r,move(l,x,a,lf[a]),move(r,y,a,rf[a]),(cx%(b.a*b.a))*b.a+a,(cy%(b.a*b.a))*b.a+a,depth+1,weight*left[a]);continue;}
const double*right=b.law(cy,3);int ord=3,context=cy;while(right[a]>=1.-1e-14&&ord>0){ord--;int modulo=1;for(int j=0;j<ord;j++)modulo*=b.a;context%=modulo;right=b.law(context,ord);}long double allowed=0;for(int z=0;z<b.a;z++)if(z!=a)allowed+=right[z];for(int z=0;z<b.a;z++)if(z!=a&&right[z]>0&&lf[a]!=rf[z])enumerate(b,l,r,move(l,x,a,lf[a]),move(r,y,z,rf[z]),(cx%(b.a*b.a))*b.a+a,(cy%(b.a*b.a))*b.a+z,depth+1,weight*left[a]*right[z]/allowed);
}}
int main(int argc,char**argv){auto begin=chrono::steady_clock::now();ifstream f(argv[1],ios::binary);if(readv<int>(f)!=612)return 1;auto b=getmodel(f);auto l=getmachine(f),r=getmachine(f);Snapshot x,y;x.location=l.initial;y.location=r.initial;int length=readv<int>(f),context=0;for(int j=0;j<length;j++){int a=readv<int>(f);x=move(l,x,a,face(l,x,a));y=move(r,y,a,face(r,y,a));context=(context%(b.a*b.a))*b.a+a;}enumerate(b,l,r,x,y,context,context,0,1);cout<<setprecision(19)<<"{\"paths\":"<<paths[5]<<",\"probability\":"<<mass[5]<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<"}\n";}
