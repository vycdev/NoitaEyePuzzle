#pragma once
#include "../W714/join.hpp"
#include <ctime>
#include <functional>
#include <memory>
#include <unordered_set>
#include <stdexcept>
using Bits = uint64_t;
constexpr I modp=2147483647;
I jump(I s,int k) {
    for(I g=16807;k;k>>=1,g=g*g%modp) if(k&1) s=s*g%modp;
    return s;
}
inline double seconds(){return double(clock())/CLOCKS_PER_SEC;}
struct Timer {
    double end;
    void check() const {if(seconds()>end) throw runtime_error("CPU cap");}
};
// In A, jump afresh. In B, save a sequential stream, undo the swaps
// from last to first on the inverse list and derive the forward list.
using Row = array<U,82>;
struct Stream {
    vector<Row> list,inv;
    Stream(bool alt, I stop,int length){
        const int size=length*82+1;
        list.resize(size);inv.resize(size);
        vector<I> tape(size+82);
        tape[0]=stop;
        for(int i=1;i<(int)tape.size();i++) tape[i]=tape[i-1]*16807%modp;
        for(int k=0;k<size;k++){
            Row &q=list[k],&qi=inv[k];
            if(!alt){
                I s=jump(stop,k);
                iota(q.begin(),q.end(),0);
                for(int i=81;i>=1;i--){
                    s=s*16807%modp;
                    int j=(i*s+modp/2)/modp;
                    swap(q[i],q[j]);
                }
                for(int i=0;i<82;i++) qi[q[i]]=i;
            }else{
                iota(qi.begin(),qi.end(),0);
                for(int i=1;i<=81;i++){
                    I v=tape[k+82-i]*i;
                    int j=v/modp+(2*(v%modp)>modp);
                    swap(qi[i],qi[j]);
                }
                for(int i=0;i<82;i++) q[qi[i]]=i;
            }
        }
    }
};
using Grid=array<array<U,64>,64>;
struct Observation {
    Grid x{};
    int n;
    Observation(const Stream &st, bool orientation, const Text &y):n(y.size()){
        assert(n<=64);
        for(int i=0;i<n;++i) for(int a=0;a<=i;++a)
            x[i][a]=(orientation?st.list:st.inv)[81*i+a][y[i]];
    }
};
// Actual print check from a partial assignment on a supplied string.
// W714 uses 0 as absent, so store x+1 in the high bits.
void print_check(const U *w,int n,const Key &k,I stop,bool inv,const Text &y){
    bool used[82]={};
    for(int v:k) if(v){int x=v/2-1;assert(!used[x]);used[x]=true;}
    I s=stop;
    for(int t=0;t<n;t++){
        int v=k[w[t]];
        assert(v>=2);
        Row q; iota(q.begin(),q.end(),0);
        for(int j=81;j;j--){
            s=16807*s%modp;
            int k2=((2*j)*s+modp)/(2*modp);
            swap(q[j],q[k2]);
        }
        int x=v/2-1;
        assert(inv ? q[y[t]]==x : q[x]==y[t]);
        if(v&1) s=16807*s%modp;
    }
}
inline Bits bit(int k){return Bits(1)<<k;}
inline Bits through(int t){return ~Bits(0)>>(63-t);}
