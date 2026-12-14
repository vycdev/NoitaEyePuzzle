#define LARGE_PROJECT
#include "poly.hpp"
#include <string>
#include <functional>
using Mask=unsigned;
int degree(U a){return a?63-__builtin_clzll(a):-1;}
U smallgcd(U a,U b){
    while(a&&b){
        if(a<b) swap(a,b);
        a ^= b<<(degree(a)-degree(b));
    }
    return a|b;
}
struct Equation {
    U a=0;
    P c;
};
void xor_times(P& u,const P& v,U a,int w){
    int top=v.hi();
    if(top<0) return;
    assert(top+w*degree(a)<(N-1)*64);
    while(a){
        u.add(v,w*__builtin_ctzll(a),top);
        a &= a-1;
    }
}
int main(){
    int n,w,k,lo;
    while(cin>>n>>w>>k>>lo){
        assert(n<=8&&k<=n&&k>=3);
        vector<string> bits(n+1);
        int m=10000;
        for(auto& b:bits) {cin>>b;m=min(m,int(b.size()));}
        vector<Equation> eq(1<<n);
        for(int i=1;i<=n;i++){
            auto& e=eq[1<<(i-1)];
            for(int j:{0,i}){
                int len=bits[j].size();
                assert((len-m)%w==0&&(len-m)/w<64&&len<1400);
                e.a^=U(1)<<((len-m)/w);
                for(int h=0;h<len;h++) if(bits[j][len-1-h]=='1')
                    e.c.v[h/64]^=U(1)<<(h%64);
            }
        }
        for(int v=1;v<(1<<n);v++){
            auto& e=eq[v];
            if(v&(v-1)){
                e=eq[v&(v-1)];
                auto& f=eq[v&-v];
                e.a^=f.a;
                e.c.add(f.c,0,1399);
            }
            assert(e.a);
        }
        vector<P> minors(1<<(2*n));
        for(int i=1;i<(1<<n);i++) for(int j=1;j<i;j++){
            P& p=minors[(i<<n)+j];
            xor_times(p,eq[i].c,eq[j].a,w);
            xor_times(p,eq[j].c,eq[i].a,w);
            minors[(j<<n)+i]=p;
        }
        vector<int> basis(k),pivot(k);
        vector<long long> hist(N*64+1);
        long long total=0;
        // Column reduction updates one accumulator and gcd of zero rows.
        // An existing unit residual stays a unit after adding rows.
        function<void(int,int,Equation,P)> visit=[&](int level,int pm,Equation acc,P r){
            if(level<k){
                int b=pivot[level];
                int freebits=((1<<n)-(2<<b))&~pm;
                for(int z=freebits;;z=(z-1)&freebits){
                    int y=basis[level]=(1<<b)|z;
                    Equation u=acc,v=eq[y];
                    P g=r;
                    if(!level) u=v;
                    else if(r.hi()!=0){
                        while(v.a){
                            if(degree(u.a)<degree(v.a)) swap(u,v);
                            int d=degree(u.a)-degree(v.a);
                            u.a^=v.a<<d;
                            int h=v.c.hi();
                            if(h>=0){
                                assert(h+d*w<64*(N-1));
                                u.c.add(v.c,d*w,h);
                            }
                        }
                        g=low_gcd(r,v.c);
                    }
                    visit(level+1,pm,u,g);
                    if(!z) break;
                }
                return;
            }
            // Independent calculation from all minors, no Euclidean row updates.
            U d=0;
            P h;
            for(int i=0;i<k;i++){
                d=smallgcd(d,eq[basis[i]].a);
                for(int j=0;j<i;j++) h=high_gcd(h,minors[(basis[i]<<n)+basis[j]]);
            }
            d >>= __builtin_ctzll(d);
            P check;
            xor_times(check,r,d,w);
            assert(h.v==check.v);
            int dr=r.hi();
            total++;
            hist[dr+1]++;
            if(dr>=lo||dr<0){
                cout<<"C "<<dr;
                for(int x:basis) cout<<' '<<x;
                cout<<'\n';
            }
        };
        for(int mask=1;mask<(1<<n);mask++) if(__builtin_popcount(mask)==k){
            int pos=0;
            for(int j=n-1;j>=0;j--) if(mask>>j&1) pivot[pos++]=j;
            visit(0,mask,Equation(),P());
        }
        cout<<"T "<<total<<'\n';
        for(int i=0;i<int(hist.size());i++) if(hist[i]) cout<<"H "<<i-1<<' '<<hist[i]<<'\n';
    }
}
