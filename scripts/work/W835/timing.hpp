#pragma once
#include "core.hpp"
constexpr int Calls=64*82;
struct Tables {
    I states[Calls+1];
    Deck offsets[Calls+1];
    vector<array<Deck,166>> dest;
    Tables(I seed):dest(Calls-81){
        I s=seed;
        for(int q=0;q<=Calls;++q){
            states[q]=jump(seed,q);
            assert(s==states[q]);
            for(int i=1;i<=81 && q+i<=Calls;++i)offsets[q+i][i]=(s*i+P/2)/P;
            s=s*G%P;
        }
        for(int q=0;q<=Calls-82;++q)for(int r=1;r<83;++r)for(int e:{0,1}){
            Deck &map=dest[q][2*r+e];
            iota(map.begin(),map.end(),0);
            int base=e?r:1,n=e?83-r:r;
            for(int i=1;i<n;++i){
                I z=states[q+n-i]*i;
                int j=z/P+(z%P>P/2);
                swap(map[base+i],map[base+j]);
            }
            swap(map[0],map[r]);
        }
    }
};
