// Four buckets by Hamming distance between raw windows, conditional on
// identical grouped triples. Either remap a fixed wire or shuffle each panel.
#include <algorithm>
#include <array>
#include <cstdint>
#include <random>
#include <vector>

using U8=uint8_t;
using U64=uint64_t;
struct Count {
    int start[10]{}, n;
    int link[2048], code[2048];
    std::vector<int> head;
    Count(const int *length):head(27000,-1) {
        for(int p=0;p<9;p++) start[p+1]=start[p]+length[p];
        n=start[9];
    }

    void evaluate(const U8 *x, const U8 *g, int *out){
        for(int p=0;p<9;p++){
            int b=start[p], e=start[p+1]-2;
            for(int i=b;i<e;i++){
                code[i]=(g[x[i]]*30+g[x[i+1]])*30+g[x[i+2]];
                for(int j=head[code[i]];j>=0;j=link[j]){
                    int h=(x[i]!=x[j])+(x[i+1]!=x[j+1])+(x[i+2]!=x[j+2]);
                    out[h]++;
                }
            }
            for(int i=b;i<e;i++){
                link[i]=head[code[i]];
                head[code[i]]=i;
            }
        }
        for(int p=0;p<9;p++)
            for(int i=start[p];i<start[p+1]-2;i++) head[code[i]]=-1;
    }
};

// Uniform modulo n after discarding a prefix of size (2^64 mod n).
static int draw(std::mt19937_64 &rng, U64 n){
    U64 low=(-n)%n;
    U64 x=rng();
    while(x<low) x=rng();
    return int(x%n);
}

// Faster whole-panel rejection on skewed histograms. Each accepted legal
// labelled permutation has the same mass, since the non-cancelled product
// over r in 0..(original multiplicity-1) is independent of emission order.
static bool proposal(std::mt19937_64 &rng, const U8 *x, int n, U8 *w){
    U8 stock[2048];
    int freq[83]{};
    for(int i=0;i<n;i++) ++freq[stock[i]=x[i]];
    int prev=-1;
    for(int i=0;i<n;i++){
        int j, t=n-i-1;
        do j=draw(rng,t+1); while(stock[j]==prev);
        prev=w[i]=stock[j];
        stock[j]=stock[t];
        int r=--freq[prev];
        if(!r) continue;
        if(t==r) return false;
        if(t<n-1 && draw(rng,t*(n-1-r)) >= (t-r)*(n-1)) return false;
    }
    return true;
}

extern "C" int spectrum(int n,const U8 *wire,const int *length,
                        const U8 *maps,int *result,int shuffle,U64 seed,
                        int *attempts,U8 *sample){
    Count c(length);
    U8 w[2048];
    std::mt19937_64 rng(seed);
    for(int r=0;r<n;r++){
        if(shuffle && r>0){
            for(int p=0;p<9;p++){
                int b=c.start[p],e=c.start[p+1],tries=0;
                for(;;){
                    if(++tries>1000000) return r;
                    if(shuffle==2){
                        if(proposal(rng,wire+b,e-b,w+b)) break;
                        continue;
                    }
                    std::copy(wire+b,wire+e,w+b);
                    for(int i=e-1;i>b;i--) std::swap(w[i],w[b+draw(rng,i-b+1)]);
                    if(std::adjacent_find(w+b,w+e)==w+e) break;
                }
                attempts[p]+=tries;
            }
            if(r==1) std::copy(w,w+c.n,sample);
        }
        c.evaluate(shuffle && r>0?w:wire, maps+(shuffle?0:r*83), result+r*4);
    }
    return -1;
}
