// Fast single-panel filter with per-offset rejection certificates.
// Each position uses a new digit, so any injection into the intersections
// is sufficient on a single panel. No assumptions on word boundaries here.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstring>

using U = uint32_t;
using Byte = uint8_t;
constexpr int A=30;
constexpr U FULL=(1u<<A)-1;
static int low(U mask) { assert(mask); return __builtin_ctz(mask); }

struct Match {
    U dom[A], reached, seen;
    int holder[A];

    bool augment(int j){
        reached |= 1u<<j;
        for(U opts=dom[j]; opts & ~seen; ){
            int v=low(opts & ~seen);
            seen |= 1u<<v;
            if(holder[v]<0 || augment(holder[v])){
                holder[v]=j;
                return true;
            }
        }
        return false;
    }

    bool test(U letters){
        std::fill(holder,holder+A,-1);
        for(U js=letters; js; js&=js-1){
            seen=reached=0;
            if(!augment(low(js))) return false;
        }
        return true;
    }
};

// Construct the replay sets from actual forward rows, independent of D.
// For a rejected intersection, check only the named failed letter, by
// visiting every column and requiring a producing row at all visits.
static U forward(const Byte *x, int n, int j, const U allowed[][A]){
    U ok=0;
    for(int col=0;col<A;col++){
        bool possible=true;
        for(int t=n-1;t>=0;t--){
            if(x[t]==j && !allowed[t][col]){ possible=false; break; }
        }
        if(possible) ok|=1u<<col;
    }
    return ok;
}

extern "C" void scan(int size, const Byte *text, int count, const int *offsets,
                     const Byte *ys, const int8_t *D, const Byte *Q, const Byte *C,
                     int first, Byte *out, int *hist){
    assert(first>0 && first<40);
    U supports[64]={}, allowed[64][A]={};
    for(int t=0;t<64;t++){
        int y=ys[t];
        for(int r=0;r<A+(!t);r++){
            int v=D[82*r+y];
            if(v>=0) supports[t]|=1u<<v;
        }
        U check=0;
        for(int col=0;col<A;col++){
            for(int r=0;r<=A;r++)
                if((r<A || !t) && Q[82*r+C[col]]==y)
                    allowed[t][col]|=1u<<r;
            if(allowed[t][col]) check |= 1u<<col;
        }
        assert(check==supports[t]);
    }
    for(int i=0;i<count;i++){
        int off=offsets[i];
        assert(0<=off && off+64<=size);
        const Byte *x=text+off;
        Match m;
        std::fill(m.dom,m.dom+A,FULL);
        U letters=0;
        int stop=64;
        Byte flag=0;
        for(int t=0;t<64;t++){
            int j=x[t];
            assert(j<A);
            letters|=1u<<j;
            m.dom[j]&=supports[t];
            if(!m.dom[j]){
                stop=t;
                assert(forward(x,t+1,j,allowed)==0);
                break;
            }
            if(t+1!=first && t!=39 && t!=63) continue;
            int k=t+1==first?0:t==39?1:2;
            flag|=1u<<(2*k);
            if(m.test(letters)){
                // Verify injection directly with every occurrence.
                int image[A];
                std::fill(image,image+A,-1);
                for(int v=0;v<A;v++) if(m.holder[v]>=0) image[m.holder[v]]=v;
                for(int z=0;z<=t;z++) assert(image[x[z]]>=0 && allowed[z][image[x[z]]]);
                flag|=2u<<(2*k);
            } else {
                // A failed augmentation exhibits a Hall-deficient subset.
                U js=m.reached, cols=0;
                for(U q=js;q;q&=q-1) cols|=forward(x,t+1,low(q),allowed);
                assert((js & ~letters)==0 && __builtin_popcount(js)>__builtin_popcount(cols));
                hist[65+k*A+__builtin_popcount(js)-1]++;
            }
        }
        hist[stop]++;
        out[i]=flag;
    }
}
