#include <array>
#include <cstdint>
#include <iostream>
using namespace std;
uint32_t seed=8742301; int r(int n){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed%n;}
struct Path{array<int,49> a;array<array<int,3>,50> s;};
Path trace(array<int,49>&w,int dir,int m){Path x{};int q=0,h=0,z=0;x.s[0]={q,h,z};for(int t=0;t<49;t++){int a=w[t];x.a[t]=(q+h+a)%83;z=(z+a)%m;bool c=dir?a<=h:a>=h;q=(q+27+(c?z:0))%83;if(c)z=0;h=a;x.s[t+1]={q,h,z};}return x;}
int main(){cout.setf(ios::unitbuf);bool found[2][2][4]={}; for(int n=0;n<20000000;n++){array<int,49>a,b;for(int t=0;t<49;t++)a[t]=b[t]=(t<24?9:r(10));for(int t: {24,25,26,27,32,33,34,35}) b[t]=r(10);if(a[24]==b[24]||a[32]==b[32])continue;for(int d=0;d<2;d++)for(int mi=0;mi<2;mi++){int m=mi?24:2;auto x=trace(a,d,m),y=trace(b,d,m);bool ok=true;for(int t=0;t<49;t++){bool f=(t>=24&&t<28)||(t>=32&&t<36);if((x.a[t]==y.a[t])==f){ok=false;break;}}if(!ok)continue;int cls=(x.s[32]==y.s[32]?2:0)+(x.s[49]==y.s[49]?1:0);if(!found[d][mi][cls]){found[d][mi][cls]=true;cout<<d<<' '<<m<<' '<<cls<<' ';for(auto v:a)cout<<v;cout<<' ';for(auto v:b)cout<<v;cout<<'\n';}}} }
