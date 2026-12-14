#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
#ifndef PRIME
#define PRIME 83
#endif
constexpr int p=PRIME;
int iv[p],root[p],f[p],g[p],label[5];
long long totals[5][2][9];
vector<int> w[9];
struct Map{
    int a=1,b=0,c=0,d=1;
    Map(int j,int r){
        const auto &s=w[j];
        for(int i=0;i<int(s.size());i++){
            int x=s[r?s.size()-1-i:i],t=f[x],v=g[x];
            int u=(t*a+v*c)%p,z=(t*b+v*d)%p;
            c=a;d=b;a=u;b=z;
        }
    }
    int apply(int h)const{
        int u=h==p?a:a*h+b,v=h==p?c:(c*h+d)%p;
        if(!v){assert(u%p);return p;}
        return u*iv[v]%p;
    }
};
void scan(int branch){
    for(int dir=0;dir<2;dir++){
        auto &q=totals[branch][dir];
        Map u(0,dir),v(1,dir);
        int a=(u.a*v.c+p*p-u.c*v.a)%p;
        int b=(u.b*v.c+u.a*v.d+2*p*p-u.d*v.a-u.c*v.b)%p;
        int c=(u.b*v.d+p*p-u.d*v.b)%p;
        int h[p+1],n=0;
        if(a==0){
            h[n++]=p;
            if(b)h[n++]=(p-c)*iv[b]%p;
            else if(!c)for(int j=0;j<p;j++)h[n++]=j;
        }else{
            int s=root[(b*b+4*p*p-4*a*c)%p];
            if(s>=0){
                int z=iv[2*a%p];
                h[n++]=(p+s-b)*z%p;
                if(s)h[n++]=(2*p-s-b)*z%p;
            }
        }
        q[0]+=p+1;q[1]+=n;
        for(int j=2;n&&j<9;j++){
            Map m(j,dir);
            int k=0;
            for(int i=0;i<n;i++)if(m.apply(h[i])==u.apply(h[i]))h[k++]=h[i];
            n=k;q[j]+=n;
        }
        for(int i=0;i<n;i++){
            cout<<"hit "<<branch<<" "<<dir;
            for(int z:label)cout<<" "<<z;
            cout<<" "<<h[i]<<" "<<u.apply(h[i])<<"\n";
        }
    }
}
void constant(int branch,int k,int r,int t){
    label[0]=k;label[1]=r;label[2]=t;
    int chart[p];
    for(int x=0;x<p;x++){
        int y=1;
        for(int j=0;j<k;j++)y=y*(branch==3?x+r:x)%p;
        chart[x]=(y+(branch==3?0:r*x+t*x*x))%p;
    }
    for(int b=0;b<p;b++){
        label[3]=b;
        for(int x=0;x<p;x++)f[x]=(chart[x]+b)%p;
        for(int c=1;c<p;c++){
            label[4]=c;fill(g,g+p,c);
            scan(branch);
        }
    }
}
int main(){
    fill(root,root+p,-1);
    for(int i=0;i<p;i++){
        root[i*i%p]=i;
        for(int j=1;j<p;j++)if(i*j%p==1)iv[i]=j;
    }
    for(auto &s:w){
        int n;cin>>n;assert(cin&&n>0);s.resize(n);
        for(int &x:s){cin>>x;assert(cin&&x>=0&&x<p);}
    }
    constant(0,1,0,0);
    for(int r=0;r<p;r++){
        constant(1,2,r,0);
        for(int t=0;t<p;t++)constant(2,3,r,t);
        for(int k=4;k<p;k++)if(gcd(k,p-1)==1)constant(3,k,r,0);
        for(int n=1;n<p;n++)if(root[n]<0)for(int c=1;c<p;c++){
            for(int x=0;x<p;x++)g[x]=c*((x-r)*(x-r)+p-n)%p;
            for(int b=0;b<p;b++){
                for(int x=0;x<p;x++)f[x]=x+b;
                label[0]=1;label[1]=r;label[2]=n;label[3]=b;label[4]=c;
                scan(4);
            }
        }
    }
    for(int i=0;i<5;i++)for(int j=0;j<2;j++){
        cout<<"total "<<i<<" "<<j;
        for(int k=0;k<9;k++){
            if(i<4)assert(totals[i][0][k]==totals[i][1][k]);
            cout<<" "<<totals[i][j][k];
        }
        cout<<"\n";
    }
}
