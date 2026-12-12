// At bit k of row i, candidate start base+k has a space in cell i.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cassert>
#include <random>
using U = uint64_t;
using B = unsigned char;

extern "C" void scan(const B *text,int n,const int *ends,int runs,
                     const B *wire,int w,int panels,int *counts,B *flags) {
    std::vector<U> row(n);
    U bits=0;
    for(int i=n-1;i>=0;--i) row[i]=bits=(bits<<1)|text[i];
    for(int p=0;p<panels;p++){
        int width=wire[0];
        const B *y=wire+1;
        int first[83],a[256],b[256],edges=0;
        std::fill(first,first+83,-1);
        for(int i=0;i<width;i++){
            int v=y[i];
            if(first[v]<0) first[v]=i;
            else {a[edges]=first[v]; b[edges++]=i;}
        }
        int pure=0,alt=0;
        for(int r=0,start=0;r<runs;start=ends[r++]){
            int stop=ends[r]-width+1;
            for(int j=start;j<stop;j+=64){
                U ok=~U(0) >> (64-std::min(64,stop-j));
                auto mask=row.data()+j;
                for(int e=0;e<edges && ok;e++) ok &= ~(mask[a[e]] ^ mask[b[e]]);
                while(ok){
                    int s=j+__builtin_ctzll(ok);
                    ok &= ok-1;
                    ++pure;
                    bool good=true;
                    int seen[2]={-1,-1}, k=0;
                    for(int i=0;i<width;i++) if(text[s+i]){
                        int &sign=seen[k%2];
                        if(sign<0) sign=y[i];
                        if(sign!=y[i] || seen[0]==seen[1]) {good=false;break;}
                        k++;
                    }
                    alt+=good;
                    if(flags) flags[p*n+s]=1+good;
                }
            }
        }
        counts[2*p]=pure; counts[2*p+1]=alt;
        wire+=w;
    }
}

// Shuffle word indices by Fisher-Yates. Each word retains its length.
// Only the spaces are needed for scanning, so equal lengths remain exchangeable.
extern "C" void permute(const int *lengths,const int *ends,int runs,
                        const uint32_t *seed,B *out) {
    std::seed_seq init(seed,seed+8);
    std::mt19937 gen(init);
    std::vector<int> words(lengths,lengths+ends[runs-1]);
    for(int r=0,lo=0;r<runs;lo=ends[r++]){
        for(int i=ends[r]-1;i>lo;i--){
            uint32_t m=i-lo+1,cut=(-m)%m,x;
            do{x=gen();}while(x<cut);
            std::swap(words[i],words[lo+x%m]);
        }
        for(int i=lo;i<ends[r];i++){
            if(i!=lo) *out++=1;
            out+=words[i];
        }
    }
}
