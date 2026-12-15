// Inclusion certificates for fixed columns in the 30- and 82-column relaxations.
#include <cstdint>
#include <algorithm>
#include <cassert>
using V=__uint128_t;
using U=uint32_t;
using B=uint8_t;
extern "C" void clauses(const B *text,int n,const B *y,const B *Q,const B *inv,
                        int width,const B *C,U *out,int *stop){
    V supported[64]={};
    for(int t=0;t<64;t++){
        for(int r=0;r<=30;r++){
            int v=inv[82*r+y[t]];
            supported[t]|=V(1)<<v;
        }
        V legal=0,forward=0;
        for(int j=0;j<width;j++){
            legal|=V(1)<<C[j];
            for(int r=0;r<=30;r++)if(Q[82*r+C[j]]==y[t])forward|=V(1)<<C[j];
        }
        supported[t]&=legal;
        assert(supported[t]==forward);
    }
    for(int i=0;i+64<=n;i++){
        V dom[30];
        std::fill(dom,dom+30,~V(0));
        U cause=0;
        int first=64;
        for(int t=0;t<64;t++){
            int j=text[i+t];
            if(!(dom[j]&=supported[t])){
                cause|=1u<<j;
                if(first==64)first=t;
            }
        }
        stop[first]++;
        out[i]=cause;
    }
}

// Exhaust cardinalities in increasing order, looking only at letters
// present in some clause. No minimum can contain redundant letters.
extern "C" int smallest(const U *causes,int n,U *witness){
    U active=0,forced=0;
    for(int i=0;i<n;i++){
        assert(causes[i]);
        active|=causes[i];
        if(!(causes[i]&(causes[i]-1)))forced|=causes[i];
    }
    active&=~forced;
    int m=__builtin_popcount(active);
    U work[30]={};
    int j=0;
    for(U q=active;q;q&=q-1)work[j++]=q&-q;
    for(int k=0;k<=m;k++){
        int count=0;
        for(U subset=(1u<<k)-1;subset<(1u<<m);){
            U take=forced;
            for(U q=subset;q;q&=q-1)take|=work[__builtin_ctz(q)];
            int i=0;
            while(i<n && (causes[i]&take))i++;
            if(i==n){count++;*witness=take;}
            if(!subset)break;
            U b=subset&-subset, a=subset+b;
            subset=a|(((a^subset)>>2)/b);
        }
        if(count)return count;
    }
    return 0;
}
