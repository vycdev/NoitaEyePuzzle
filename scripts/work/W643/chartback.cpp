#include <cassert>
#include <vector>
#include <iostream>
#include <algorithm>
using namespace std;
#ifndef PRIME
#define PRIME 83
#endif
constexpr int p=PRIME;
int iv[p],f[p],g[p];
vector<int> w[9];
long long total[5][2][9];
struct Preimage{
    int a=1,b=0,c=0,d=1;
    Preimage(int j,int dir){
        auto &s=w[j];
        int n=s.size();
        for(int i=0;i<n;i++){
            int x=s[dir?n-1-i:i],u=p-f[x],v=g[x];
            int l=(a*v+b*u)%p,r=(c*v+d*u)%p;
            a=b;c=d;b=l;d=r;
        }
    }
    int operator()(int y)const{
        int u=y==p?a:a*y+b,v=y==p?c:(c*y+d)%p;
        if(!v){assert(u%p);return p;}
        return u*iv[v]%p;
    }
};
void count(int type){
    // For constant numerator transposition duality supplies reverse counts.
    for(int dir=0;dir<1+(type==4);dir++){
        auto &t=total[type][dir];
        Preimage q(0,dir),r(1,dir);
        int h[p+1],y[p+1],n=0;
        for(int k=0;k<=p;k++){
            int a=q(k);
            if(a==r(k)){y[n]=k;h[n++]=a;}
        }
        t[0]+=p+1;t[1]+=n;
        for(int j=2;n&&j<9;j++){
            Preimage m(j,dir);
            int k=0;
            for(int i=0;i<n;i++)if(m(y[i])==h[i]){
                h[k]=h[i];y[k++]=y[i];
            }
            n=k;t[j]+=n;
        }
    }
}
void vary(int type,int *base){
    for(int b=0;b<p;b++){
        for(int x=0;x<p;x++)f[x]=(base[x]+b)%p;
        if(type==4)count(type);
        else for(int c=1;c<p;c++){
            fill(g,g+p,c);
            count(type);
        }
    }
}
int main(){
    for(auto &s:w){
        int n;cin>>n;assert(cin&&n>0);s.resize(n);
        for(int &x:s){cin>>x;assert(cin&&x>=0&&x<p);}
    }
    int identity[p],a[p];
    for(int x=0;x<p;x++){
        identity[x]=x;
        for(int j=1;j<p;j++)if(j*x%p==1)iv[x]=j;
    }
    vary(0,identity);
    for(int r=0;r<p;r++){
        for(int x=0;x<p;x++)a[x]=(x+r)*(x+r)%p;
        vary(1,a);
        for(int u=0;u<p;u++){
            for(int x=0;x<p;x++)a[x]=((x+r)*(x+r)*(x+r)+u*x)%p;
            vary(2,a);
        }
        fill(a,a+p,1);
        for(int z=1;z<p;z++){
            bool seen[p]={},permutation=true;
            for(int x=0;x<p;x++){
                a[x]=a[x]*(x+r)%p;
                if(seen[a[x]])permutation=false;
                seen[a[x]]=true;
            }
            if(z>3&&permutation)vary(3,a);
        }
    }
    for(int u=1;u<p;u++)for(int v=0;v<p;v++)for(int z=0;z<p;z++){
        bool valid=true;
        for(int x=0;x<p;x++){
            g[x]=((u*x+v)*x+z)%p;
            if(!g[x]){valid=false;break;}
        }
        if(valid)vary(4,identity);
    }
    for(int t=0;t<5;t++)for(int d=0;d<2;d++){
        cout<<"total "<<t<<" "<<d;
        for(auto n:total[t][d*(t==4)])cout<<" "<<n;
        cout<<"\n";
    }
}
