#include <algorithm>
#include <array>
#include <vector>
#include <iostream>
#include <cassert>
using namespace std;
#ifndef PRIME
#define PRIME 83
#endif
constexpr int p=PRIME;
int iv[p],root[p];
struct M {
    int a=1,b=0,c=0,d=1;
    M inverse()const{return {d,p-b,p-c,a};}
    M operator*(M z)const{
        return {(a*z.a+b*z.c)%p,(a*z.b+b*z.d)%p,
                (c*z.a+d*z.c)%p,(c*z.b+d*z.d)%p};
    }
    int operator()(int h)const{
        int u=h==p?a:a*h+b,v=h==p?c:(c*h+d)%p;
        if(!v){assert(u%p);return p;}
        return u*iv[v]%p;
    }
};
using Graph=array<M,4>;
vector<int> words[9];
M tab[p];
int branch;
long long tally[3][9],rules[3];
template<bool back> Graph graph(int j){
    M f,r;
    if(back){
        for(int x:words[j]){
            M z=tab[x].inverse();
            f=f*z;r=z*r;
        }
        M head=tab[66%p].inverse();
        return {f,r,head*f,r*head};
    }
    for(int x:words[j]){f=tab[x]*f;r=r*tab[x];}
    return {f,r,f*tab[66%p],tab[66%p]*r};
}
struct List{
    int n=0,key[4*(p+1)];
    void append(int x,int y){
        if(!branch&&(x==p||y==p))return;
        int k=(p+1)*x+y;
        for(int i=0;i<n;i++)if(key[i]==k)return;
        assert(n<4*(p+1));key[n++]=k;
    }
    void intersect(M m,M q){
        M z=q.inverse()*m;
        int a=z.c,b=(p+z.d-z.a)%p,c=(p-z.b)%p;
        auto hit=[&](int h){append(h,m(h));};
        if(!a){
            hit(p);
            if(b)hit((p-c)*iv[b]%p);
            else if(!c)for(int h=0;h<p;h++)hit(h);
        }else{
            int s=root[(b*b+4*p*p-4*a*c)%p];
            if(s==-1)return;
            int k=iv[2*a%p];hit((p+s-b)*k%p);
            if(s)hit((2*p-s-b)*k%p);
        }
    }
    void filter(const Graph &g){
        int l=0;
        for(int i=0;i<n;i++){
            int h=key[i]/(p+1),y=key[i]%(p+1);
            for(M m:g)if(m(h)==y){key[l++]=key[i];break;}
        }
        n=l;
    }
};
template<bool back> void test(array<int,6> label){
    rules[branch]++;
    Graph u=graph<back>(back?8:0),v=graph<back>(back?7:1);
    List s;
    if(back){
        for(int y=0;y<p+int(branch!=0);y++){
            int h[4];
            for(int i=0;i<4;i++)h[i]=u[i](y);
            for(M m:v){
                int x=m(y);
                if(x==h[0]||x==h[1]||x==h[2]||x==h[3])s.append(y,x);
            }
        }
    }else for(M m:u)for(M z:v)s.intersect(m,z);
    tally[branch][1]+=s.n;
    for(int j=2;s.n&&j<9;j++){
        s.filter(graph<back>(back?8-j:j));
        tally[branch][j]+=s.n;
    }
    for(int i=0;i<s.n;i++){
        int h=s.key[i]/(p+1),y=s.key[i]%(p+1);
        if(back)swap(h,y);
        cout<<"fit "<<branch;
        for(int k:label)cout<<" "<<k;
        cout<<" "<<h<<" "<<y<<"\n";
    }
}
template<bool back> void run(){
    int fx[p],fy[p];
    for(int x=0;x<p;x++)for(int y=0;y<p;y++){
        int k=(x*x+y*y)%p;
        fx[k]=x;fy[k]=y;
    }
    for(branch=0;branch<2;branch++)for(int c=1;c<p;c++)for(int b=0;b<p;b++){
        if(!branch&&b&&c!=1)continue;
        for(int x=0;x<p;x++)tab[x]=branch?M{(x+b)%p,c,1,0}:M{c,(x+b)%p,0,1};
        test<back>({c,b,0,0,0,0});
    }
    branch=2;
    for(int d=0;d<p;d++)for(int e=1;e<=p/2;e++)
    for(int t=0;t<=p+1;t++)for(int n=0;n<p;n++){
        int a=t<p?t:int(t==p),b=t<p;
        if((a*a+b*b)%p==n||(t==p+1&&n!=1&&n!=p-1))continue;
        int r=fx[n],s=fy[n];
        M init{(a+r)%p,(p+s-b)%p,(b+s)%p,(p+a-r)%p};
        M slope=M{d,p-e,e,d}*init;
        for(int x=0;x<p;x++)
            tab[x]={(init.a+x*slope.a)%p,(init.b+x*slope.b)%p,
                    (init.c+x*slope.c)%p,(init.d+x*slope.d)%p};
        test<back>({d,e,a,b,r,s});
    }
    for(int j=0;j<3;j++){
        cout<<"counts "<<j<<" "<<rules[j];
        for(int k=1;k<9;k++)cout<<" "<<tally[j][k];
        cout<<"\n";
    }
}
int main(int argc,char**){
    static_assert(p%4==3);
    fill(root,root+p,-1);
    for(int i=0;i<p;i++){
        root[i*i%p]=i;
        for(int j=1;j<p;j++)if(i*j%p==1)iv[i]=j;
    }
    for(auto &s:words){
        int n;cin>>n;assert(cin&&n>0);s.resize(n);
        for(int &x:s){cin>>x;assert(cin&&x>=0&&x<p);}
    }
    if(argc>1)run<true>();else run<false>();
}
