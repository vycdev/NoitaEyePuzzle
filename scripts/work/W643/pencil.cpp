#include <cassert>
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using namespace std;
#ifndef PRIME
#define PRIME 83
#endif
constexpr int p=PRIME;
int iv[p],sq[p];
struct Mat{
    int a=1,b=0,c=0,d=1;
    Mat operator*(Mat m)const{
        return {(a*m.a+b*m.c)%p,(a*m.b+b*m.d)%p,
                (c*m.a+d*m.c)%p,(c*m.b+d*m.d)%p};
    }
    int apply(int x) const{
        int u=x==p?a:a*x+b,v=x==p?c:(c*x+d)%p;
        if(!v){assert(u%p);return p;}
        return u*iv[v]%p;
    }
};
using Counts=array<long long,9>;
vector<int>w[9];
long long cases[3];
Counts totals[3][2];
int param[6];
void scan(int branch,const Mat *tab){
    cases[branch]++;
    Counts both[2]={};
    for(int dir=0;dir<2;dir++){
        auto &cnt=both[dir];
        cnt[0]=p+(branch!=0);
        Mat first;
        int starts[p+1],n=0;
        for(int j=0;j<9;j++){
            Mat q;
            if(dir)for(int x:w[j])q=q*tab[x];
            else for(int x:w[j])q=tab[x]*q;
            if(!j){first=q;continue;}
            if(j==1){
                // (adj(first) q) fixes the possible starts
                Mat t=Mat{first.d,p-first.b,p-first.c,first.a}*q;
                int a=t.c,b=(p+t.d-t.a)%p,c=(p-t.b)%p;
                if(a){
                    int r=sq[(b*b+4*p*p-4*a*c)%p];
                    if(r>=0){
                        int k=iv[2*a%p];
                        starts[n++]=(p+r-b)*k%p;
                        if(r)starts[n++]=(2*p-r-b)*k%p;
                    }
                }else{
                    if(branch)starts[n++]=p;
                    if(b)starts[n++]=(p-c)*iv[b]%p;
                    else if(!c)for(int h=0;h<p;h++)starts[n++]=h;
                }
            }else{
                int k=0;
                for(int l=0;l<n;l++){
                    int h=starts[l];
                    if(q.apply(h)==first.apply(h))starts[k++]=h;
                }
                n=k;
            }
            cnt[j]=n;
            if(!n)break;
        }
        for(int j=0;j<9;j++)totals[branch][dir][j]+=cnt[j];
        for(int l=0;l<n;l++){
            cout<<"hit "<<branch<<" "<<dir;
            for(int x:param)cout<<" "<<x;
            cout<<" "<<starts[l]<<" "<<first.apply(starts[l])<<"\n";
        }
    }
    if(branch)assert(both[0]==both[1]);
}
int main(int argc,char **argv){
    static_assert(p%4==3);
    int lo=argc>1?atoi(argv[1]):0,hi=argc>2?atoi(argv[2]):p;
    for(auto &s:w){int n;cin>>n;assert(cin&&n>0);s.resize(n);for(int &x:s){cin>>x;assert(cin&&x>=0&&x<p);}}
    fill(sq,sq+p,-1);
    int rx[p]={},ry[p]={};
    for(int a=0;a<p;a++){
        sq[a*a%p]=a;
        for(int b=0;b<p;b++){
            if(a*b%p==1)iv[a]=b;
            int k=(a*a+b*b)%p;
            rx[k]=a;ry[k]=b;
        }
    }
    Mat tab[p];
    if(!lo)for(int branch=0;branch<2;branch++)for(int c=1;c<p;c++)for(int b=0;b<p;b++){
        if(branch==0&&c!=1&&b)continue;
        param[0]=c;param[1]=b;
        for(int x=0;x<p;x++)tab[x]=branch?Mat{(x+b)%p,c,1,0}:Mat{c,(x+b)%p,0,1};
        scan(branch,tab);
    }
    for(int d=lo;d<hi;d++)for(int e=1;e<=p/2;e++){
        param[0]=d;param[1]=e;
        Mat factors[p];
        for(int x=0;x<p;x++)factors[x]={(1+d*x)%p,(p-e)*x%p,e*x%p,(1+d*x)%p};
        for(int u=0;u<=p+1;u++){
            int r=u<p?u:0,s=u==p?1:(u==p+1?0:1);
            if(u==p){r=1;s=0;}
            int norm=(r*r+s*s)%p;
            for(int v=0;v<p;v++){
                if(norm==v||(!norm&&v!=1&&v!=p-1))continue;
                int f=rx[v],g=ry[v];
                param[2]=r;param[3]=s;param[4]=f;param[5]=g;
                Mat A{(r+f)%p,(p+g-s)%p,(s+g)%p,(p+r-f)%p};
                assert((A.a*A.d+p*p-A.b*A.c)%p);
                for(int x=0;x<p;x++)tab[x]=factors[x]*A;
                scan(2,tab);
            }
        }
    }
    for(int b=0;b<3;b++)for(int d=0;d<2;d++){
        cout<<"count "<<b<<" "<<d<<" "<<cases[b];
        for(auto n:totals[b][d])cout<<" "<<n;
        cout<<"\n";
    }
}
