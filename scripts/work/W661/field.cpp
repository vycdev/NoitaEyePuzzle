#include "poly.hpp"
#include <string>

int bit(const P& x,int j){return (x.v[j/64]>>(j%64))&1;}
P relocate(const P& x,int n,int right,int d,int orientation,int route){
    P a=x;
    U value=0;
    for(int j=0;j<d;j++){
        int idx=j;
        if(orientation==1) idx=d-1-j;
        if(orientation==2) idx=d-8-(j/8)*8+j%8;
        if(orientation==3) idx=j^7;
        value|=U(bit(x,right+idx))<<j;
    }
    if(route==0){
        // Move prefix, suffix and check into an empty buffer.
        a=P();
        for(int i=0;i<right;i++) a.v[(i+d)/64]|=U(bit(x,i))<<((i+d)%64);
        for(int i=right+d;i<n;i++) a.v[i/64]|=U(bit(x,i))<<(i%64);
        a.v[0]|=value;
    }else{
        // Keep prefix intact. Splice a shifted copy into low limbs.
        U prev=value;
        for(int i=0;64*i<right+d;i++){
            int len=min(64,right+d-i*64);
            U low=(len==64)?~U(0):(U(1)<<len)-1;
            a.v[i]=(a.v[i]&~low)|(((x.v[i]<<d)|prev)&low);
            prev=x.v[i]>>(64-d);
        }
    }
    return a;
}
int main(){
    int w,route,lo,hi;
    while(cin>>w>>route>>lo>>hi){
        array<int,9> n;
        array<P,9> raw;
        for(int i=0;i<9;i++){
            string z;cin>>z;
            n[i]=z.size();
            assert(n[i]>=hi&&n[i]<1400);
            for(int j=0;j<n[i];j++) if(z[n[i]-1-j]=='1')
                raw[i].v[j/64]|=U(1)<<(j%64);
        }
        int a=route?7:1,b=route?6:3;
        assert(n[a]-n[b]==w);
        int m=*min_element(n.begin(),n.end());
        for(int j:n) assert((j-m)%w==0&&j+*max_element(n.begin(),n.end())-m<64*(N-1));
        for(int d=lo;d<=hi;d++) for(int ori=0;ori<((d%8==0&&d>8)?4:2);ori++)
            for(int side=0;side<2;side++) for(int t=0;t<=m-d;t++){
                auto panel=[&](int i){
                    return relocate(raw[i],n[i],side?t:n[i]-t-d,d,ori,route);
                };
                P y=panel(b),gap=panel(a);
                gap.add(y,0,n[b]-1);
                P g;
                for(int j=0;j<9;j++){
                    int i=route?8-j:j;
                    if(i==a||i==b) continue;
                    P diff=panel(i);
                    diff.add(y,0,n[b]-1);
                    P v;
                    v.add(diff,n[b]-m,max(n[i],n[b])-1);
                    for(int h=min(n[i],n[b]);h<max(n[i],n[b]);h+=w)
                        v.add(gap,h-m,n[a]-1);
                    g=route?low_gcd(v,g):high_gcd(v,g);
                    if(g.hi()==0) break;
                }
                int q=g.hi()+1;
                cout.put(char(q&255));cout.put(char(q>>8));
            }
    }
}
