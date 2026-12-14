#include <cassert>
#include <array>
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;
int p,inv[258];
using Row=array<int,3>;
struct Poly{
    Row v;
    int degree() const{return v[2]?2:v[1]?1:v[0]?0:-1;}
};
Poly gcd_poly(Poly u,Poly v){
    while(v.degree()>=0){
        int n=v.degree();
        while(u.degree()>=n){
            int k=u.degree()-n,m=u.v[n+k]*inv[v.v[n]]%p;
            for(int j=0;j<=n;j++)u.v[j+k]=(u.v[j+k]+(p-m)*v.v[j])%p;
        }
        swap(u,v);
    }
    return u;
}
struct Mat{
    int a=1,b=0,c=0,d=1;
    Mat(const vector<int>&w,int r,int s){
        for(int x:w){
            int t=(r*x+s)%p;
            int y=(a*t+c)%p,z=(b*t+d)%p;
            c=a;d=b;a=y;b=z;
        }
    }
    Row compare(Mat q) const{
        return {(b*q.d+p*p-d*q.b)%p,(a*q.d+b*q.c+2*p*p-c*q.b-d*q.a)%p,
                (a*q.c+p*p-c*q.a)%p};
    }
};
vector<int> w[9];
bool forward(int a,int b){
    Mat m(w[0],a,b);
    bool infinity=true;
    Poly g{{0,0,0}};
    for(int j=1;j<9;j++){
        Poly f{m.compare(Mat(w[j],a,b))};
        infinity&=f.v[2]==0;
        g=gcd_poly(g,f);
        if(!infinity&&g.degree()==0)return false;
    }
    return infinity||g.degree()>0;
}
// Unreversed rows include 66. Right products give reversed words.
array<int,4> reversed_body(int j,int a,int b){
    int u=(a*66+b)%p,v=1,r=1,s=0;
    for(int x:w[j]){
        int k=(a*x+b)%p;
        int i=(u*k+v)%p,l=(r*k+s)%p;
        v=u;s=r;u=i;r=l;
    }
    return {u,v,r,s};
}
bool reverse_rank(int a,int b){
    auto [u,v,r,s]=reversed_body(8,a,b);
    Row basis[3]={};
    int rank=0;
    for(int j=7;j>=0;j--){
        auto [l,m,n,o]=reversed_body(j,a,b);
        Row q={(u*n+p*p-r*l)%p,(v*n+u*o+2*p*p-r*m-s*l)%p,(v*o+p*p-s*m)%p};
        for(int k=0;k<3;k++)if(q[k]){
            if(!basis[k][k]){
                int f=inv[q[k]];
                for(int i=k;i<3;i++)basis[k][i]=q[i]*f%p;
                if(++rank==3)return false;
                break;
            }
            int z=p-q[k];
            for(int i=k;i<3;i++)q[i]=(q[i]+z*basis[k][i])%p;
        }
    }
    if(rank<2)return true;
    int h[3]={};
    for(int k=2;k>=0;k--){
        if(!basis[k][k])h[k]=1;
        else for(int i=k+1;i<3;i++)h[k]=(h[k]+(p-basis[k][i])*h[i])%p;
    }
    return h[0]*h[2]%p==h[1]*h[1]%p;
}
int main(){
    while(cin>>p){
        assert(p>=2&&p<=257);
        for(int i=1;i<p;i++)for(int j=1;j<p;j++)if(i*j%p==1)inv[i]=j;
        for(auto &s:w){
            int n;cin>>n;assert(cin&&n>0);s.resize(n);
            for(int &x:s){cin>>x;assert(cin&&x>=0&&x<83);}
        }
        cout<<p;
        for(int a=1;a<p;a++)for(int b=0;b<p;b++){
            bool q=forward(a,b);assert(q==reverse_rank(a,b));
            if(q)cout<<" "<<a<<" "<<b;
        }
        cout<<"\n";
    }
}
