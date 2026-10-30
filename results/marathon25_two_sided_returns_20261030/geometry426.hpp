#include <algorithm>
#include <array>
#include <numeric>
#include <string>
#include <vector>
using P=std::vector<int>;
P ids(int n){P p(n);std::iota(p.begin(),p.end(),0);return p;}
int mod(int x,int m){return (x%m+m)%m;}
P unique(P v,int m){P s;for(int x:v){x=mod(x,m);while(std::find(s.begin(),s.end(),x)!=s.end())x=(x+1)%m;s.push_back(x);}return s;}
P inverse(P p){P q(p.size());for(int i=0;i<int(p.size());i++)q[p[i]]=i;return q;}
void cycle(P&p,P v,bool rev=false){if(rev)std::reverse(v.begin(),v.end());P old;for(int x:v)old.push_back(p[x]);for(int j=0;j<int(v.size());j++)p[v[j]]=old[(j+1)%v.size()];}
P scaffold(int n,int b){int m=(n-1)/2,d=b?7:1;if(n<83){d=b?m-1:1;while(d>1&&std::gcd(d,m)!=1)d--; }P order;for(int i=0;i<m;i++){order.push_back(2*i);order.push_back(2*mod(d*i,m)+1);}for(int i=2*m;i<n;i++)order.push_back(i);P q=ids(n);for(int i=0;i<n;i++)q[order[i]]=order[(i+1)%n];return q;}
P generator(std::string f,int n,int a,int hi){int m=(n-1)/2,h=mod(5*a,m),modules=std::min(hi?2:1,m/3);P p=ids(n);
 auto tri=[&](P v,int r,bool rev=false){v=unique(v,m);for(int&x:v)x=2*x+r;cycle(p,v,rev);};
 if(f=="DS") {for(int j=0;j<modules;j++)for(int r=0;r<2;r++)tri({h+11*j,h+11*j+1,h+11*j+4},r);}
 else if(f=="FL"){std::vector<P>lines={{0,1,3},{1,2,4},{2,3,5},{3,4,6},{4,5,0},{5,6,1},{6,0,2}};for(int j=0;j<(hi?2:1);j++)for(int r=0;r<2;r++){P v=lines[(a+j)%7];for(int&x:v)x+=7*(h/7);tri(v,r,r==1);}}
 else if(f=="IC"){for(int r=0;r<2;r++){std::vector<P>vs={{h,h+1,h+2},{h+2,h+3,h+4}};if(r==1)std::reverse(vs.begin(),vs.end());for(int j=0;j<(hi?2:1);j++)tri(vs[j],r,r==1);}}
 else if(f=="GS"||f=="DB"){P off=f=="GS"?P{0,1,4,9,15,22,32,34}:P{0,1,2,3,4,5,6,7};off.resize(std::min(hi?8:4,2*(m/2)));for(int&x:off)x+=h;P v=unique(off,m);for(int r=0;r<2;r++)for(int j=0;j<int(v.size());j+=2)std::swap(p[2*v[j]+r],p[2*v[j+1]+r]);}
 else if(f=="ZW"){for(int j=0;j<modules;j++){int x=mod(a*a+3*a+13*j,m);tri({x,2*x+1,-3*x-1},0);tri({-x,-2*x-1,3*x+1},1,true);}}
 else if(f=="OR"||f=="AP"||f=="SA"){int sz=std::min(hi?5:3,m),at=f=="SA"?h:0;for(int r=0;r<2;r++){P v;for(int j=0;j<sz;j++)v.push_back(2*mod(at+j,m)+r);cycle(p,v,f=="OR"&&r==1);}}
 else if(f=="NT"){for(int j=0;j<modules;j++)for(int r=0;r<2;r++)tri({h+3*j,h+3*j+1,h+3*j+2},r);}
 else exit(11);return p;
}
P permutation(std::string f,int n,int a,int hi,int c){P g=generator(f,n,a,hi);return c==0?ids(n):c==1?g:inverse(g);}
