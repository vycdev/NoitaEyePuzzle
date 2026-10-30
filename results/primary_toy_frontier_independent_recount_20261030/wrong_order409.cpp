#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using P=array<int,9>;
struct Bank {int n,a; P u[4],inv[4];};
Bank bank(int n,int a,int q,int bits,int core){ Bank z{};z.n=n;z.a=a; for(int s=0;s<a;s++){P t{};iota(t.begin(),t.end(),0);int b=(bits>>s)&1;for(int j=0;j<core;j++){int x=(s+j*(b+1))%n;int y=(x+1+(s+j+b)%(n-1))%n;swap(t[x],t[y]);}for(int i=0;i<n;i++)z.u[s][i]=(t[i]+q)%n;if(core==8){bool found=false,used[9]={};for(int i=0;i<a;i++){used[z.u[s][i]]=true;found|=z.u[s][i]==s;}if(found){int other=0;while(used[other])other++;for(int i=0;i<n;i++){if(z.u[s][i]==s)z.u[s][i]=other;else if(z.u[s][i]==other)z.u[s][i]=s;}}}for(int i=0;i<n;i++)z.inv[s][z.u[s][i]]=i;}return z;}
struct State {P p;int hist[3],len,last;};
State init(){State s{};iota(s.p.begin(),s.p.end(),0);s.last=-1;return s;}
int step(State &s,const Bank &b,int tok,bool lf,bool inverse){int read=tok;if(lf){int sum=0;for(int i=0;i<s.len;i++)sum+=s.hist[i];read=(sum-tok+b.a*4)%b.a;}P premature{};if(!inverse){for(int i=0;i<b.n;i++)premature[i]=s.p[b.u[tok][i]];}else{for(int i=0;i<b.n;i++)premature[i]=b.inv[tok][s.p[i]];}s.p=premature;int out;if(!inverse)out=s.p[read];else {out=0;while(s.p[out]!=read)out++;}if(lf && out==s.last){if(!inverse)out=s.p[b.a];else{out=0;while(s.p[out]!=b.a)out++;}}if(lf){if(s.len<3)s.hist[s.len++]=tok;else{s.hist[0]=s.hist[1];s.hist[1]=s.hist[2];s.hist[2]=tok;}s.last=out;}return out;}
struct Sums{uint64_t draws=0,sp=0,r=0,early=0,total=0,aligned=0,asp=0,ar=0;uint64_t pmf[6]={};};
void add(Sums &v,const int x[8],const int y[8]){int mask=0,support=0,repeat=0;bool aligned=true;for(int i=3;i<8;i++){if(!(mask&(1<<x[i])))support++;mask|=1<<x[i];if(i>3&&(x[i]==x[i-1]||(i>4&&x[i]==x[i-2])))repeat++;for(int j=3;j<i;j++)if((x[i]==x[j])!=(y[i]==y[j]))aligned=false;}v.draws++;v.sp+=support;v.r+=repeat;v.pmf[support]++;for(int i=0;i<8;i++)if(x[i]==y[i]){v.total++;if(i<2)v.early++;}if(aligned){v.aligned++;v.asp+=support;v.ar+=repeat;}}
int main(int argc,char **argv){if(argc!=4)return 2;int n=atoi(argv[1]),a=atoi(argv[2]),arm=atoi(argv[3]);bool lf=arm!=0;int core=arm==1?1:8;int words=1;for(int i=0;i<8;i++)words*=a;Sums v;for(int q=0;q<n;q++)for(int bits=0;bits<(1<<a);bits++){Bank b=bank(n,a,q,bits,core);for(int w=0;w<words;w++){State d[2]={init(),init()}, inv[2]={init(),init()};for(int k=0;k<2;k++){int x=step(d[k],b,k,lf,false),y=step(inv[k],b,k,lf,true);if(x!=y)return 3;}int code=w,x[8],y[8];for(int i=0;i<8;i++){int t=code%a;code/=a;for(int k=0;k<2;k++){int o=step(d[k],b,t,lf,false),p=step(inv[k],b,t,lf,true);if(o!=p)return 4;(k?y:x)[i]=o;}}add(v,x,y);}}cout<<"{\"N\":"<<n<<",\"A\":"<<a<<",\"arm\":"<<arm<<",\"keys\":"<<(n*(1<<a))<<",\"words\":"<<words<<",\"draws\":"<<v.draws<<",\"support_sum\":"<<v.sp<<",\"repeat_sum\":"<<v.r<<",\"early\":"<<v.early<<",\"total\":"<<v.total<<",\"aligned\":"<<v.aligned<<",\"aligned_support_sum\":"<<v.asp<<",\"aligned_repeat_sum\":"<<v.ar<<",\"pmf\":[";for(int i=0;i<6;i++)cout<<(i?",":"")<<v.pmf[i];cout<<"]}\n";}
