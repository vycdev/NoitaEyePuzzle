#include <cassert>
#include <algorithm>
#include <vector>
#include <iostream>
using namespace std;
#ifndef PRIME
#define PRIME 83
#endif
constexpr int p=PRIME;
int iv[p],root[p];
vector<int> words[9];
long long totals[9];
struct Matrix{
    int a=1,b=0,c=0,d=1;
    Matrix mul(Matrix m)const{
        return {(a*m.a+b*m.c)%p,(a*m.b+b*m.d)%p,
                (c*m.a+d*m.c)%p,(c*m.b+d*m.d)%p};
    }
    int apply(int h)const{
        int u=h==p?a:a*h+b,v=h==p?c:(c*h+d)%p;
        if(!v){assert(u%p);return p;}
        return u*iv[v]%p;
    }
};
Matrix tab[p],factor[p];
Matrix whole(int j){
    Matrix q;
    for(int x:words[j])q=tab[x].mul(q);
    return q;
}
template<bool reverse> void test(Matrix m,int t){
    if(reverse){
        Matrix u{m.d,p-m.b,p-m.c,m.a};
        for(int x=0;x<p;x++){
            int z=x*t%p;
            tab[x]=u.mul({1,p-x,p-z,(1+x*z)%p});
        }
    }else{
        for(int x=0;x<p;x++)tab[x]=factor[x].mul(m);
    }
    Matrix u=whole(0),v=whole(1);
    int h[p+1],n=0;
    if(reverse){
        for(int y=0;y<=p;y++)if(u.apply(y)==v.apply(y))h[n++]=y;
    }else{
        Matrix q=Matrix{v.d,p-v.b,p-v.c,v.a}.mul(u);
        int a=q.c,b=(q.d+p-q.a)%p,c=(p-q.b)%p;
        if(!a){
            h[n++]=p;
            if(b)h[n++]=(p-c)*iv[b]%p;
            else if(!c)for(int y=0;y<p;y++)h[n++]=y;
        }else{
            int s=root[(b*b+4*p*p-4*a*c)%p];
            if(s>=0){
                int k=iv[2*a%p];
                h[n++]=(p+s-b)*k%p;
                if(s)h[n++]=(2*p-s-b)*k%p;
            }
        }
    }
    totals[0]+=p+1;totals[1]+=n;
    for(int j=2;n&&j<9;j++){
        Matrix w=whole(j);
        int l=0;
        for(int i=0;i<n;i++)if(u.apply(h[i])==w.apply(h[i]))h[l++]=h[i];
        n=l;totals[j]+=n;
    }
    for(int i=0;i<n;i++){
        int x=h[i],y=u.apply(x);
        if(reverse)swap(x,y);
        cout<<"hit "<<t<<" "<<m.a<<" "<<m.b<<" "<<m.c<<" "<<m.d<<" "<<x<<" "<<y<<"\n";
    }
}
int main(int argc,char**){
    fill(root,root+p,-1);
    for(int i=0;i<p;i++){
        root[i*i%p]=i;
        for(int j=1;j<p;j++)if(i*j%p==1)iv[i]=j;
    }
    for(auto &s:words){
        int n;cin>>n;assert(cin&&n>0);s.resize(n);
        for(int &x:s){cin>>x;assert(cin&&x>=0&&x<p);}
    }
    for(int t=1;t<p;t++){
        for(int x=0;x<p;x++)factor[x]={(1+t*x*x)%p,x,t*x%p,1};
        if(argc==1){
            for(int b=0;b<p;b++)for(int c=0;c<p;c++)for(int d=0;d<p;d++){
                if(d!=b*c%p)test<false>({1,b,c,d},t);
                if(!b&&c)test<false>({0,1,c,d},t);
            }
        }else{
            for(int b=0;b<p;b++)for(int c=1;c<p;c++){
                test<true>({c,b,0,1},t);
                for(int r=0;r<p;r++)test<true>({b,(c+b*r)%p,1,r},t);
            }
        }
    }
    for(auto n:totals)cout<<n<<" ";
    cout<<"\n";
}
