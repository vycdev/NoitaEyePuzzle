// Fixed 83-sign alphabet. Emit row 0 (observation) and B conditional shuffles.
// No joins across gaps, panels or packets.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <random>
#include <vector>
#include <cstring>

namespace {
constexpr int N=83, D=N*(N-1)/2;
using byte=uint8_t;
using Bits=__uint128_t;
int index_of(int a,int b) {
    if(a>b) std::swap(a,b);
    return a*(2*N-a-1)/2+b-a-1;
}
struct Panel {
    std::vector<byte> x,orig,bag;
    std::vector<int> free,edges;
    Panel(const byte *m,int n,const byte *mask):x(m,m+n),orig(x) {
        for(int i=0;i<n;++i) {
            assert(x[i]<N && (!i || x[i]!=x[i-1]));
            if(mask[i]) {
                free.push_back(i); bag.push_back(x[i]);
                if(i && mask[i-1]) edges.push_back(i-1);
            }
        }
    }
    void shuffle(std::mt19937_64 &engine) {
        for(;;) {
            for(unsigned i=bag.size();i>1;--i) {
                uint64_t v;
                do { v=engine(); } while(v<(-uint64_t(i))%i);
                std::swap(bag[i-1],bag[v%i]);
            }
            for(size_t j=0;j<bag.size();++j) x[free[j]]=bag[j];
            if(std::adjacent_find(x.begin(),x.end())==x.end()) break;
        }
    }
};
int pop(Bits x) {return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
void count(const std::vector<Panel>& panels,byte *out,bool audit) {
    Bits pred[N]={},succ[N]={};
    for(auto &p:panels) for(int i:p.edges) {
        int a=p.x[i],b=p.x[i+1];
        pred[b]|=Bits(1)<<a; succ[a]|=Bits(1)<<b;
    }
    int z=0;
    for(int a=0;a<N;++a) for(int b=a+1;b<N;++b)
        out[z++]=pop(pred[a]&pred[b])+pop(succ[a]&succ[b]);
    if(!audit) return;
    // Independent sparse joins by center and direction. Rebuild adjacency
    // directly from free indices, ignoring duplicate directed arcs.
    byte joined[D]={};
    bool seen[N][N]={};
    int degree[2*N]={}, fan[2*N][N];
    for(auto &p:panels) {
        int inv[N]={},last=-2;
        for(int j:p.free) {
            ++inv[p.orig[j]]; --inv[p.x[j]];
            if(j==last+1) {
                int a=p.x[last],b=p.x[j];
                if(!seen[a][b]) {
                    seen[a][b]=true;
                    for(auto u:{a,b+N}) {
                        int v=u==a?b:a;
                        for(int k=0;k<degree[u];++k) ++joined[index_of(fan[u][k],v)];
                        fan[u][degree[u]++]=v;
                    }
                }
            }
            last=j;
        }
        for(int v:inv) assert(!v);
        for(int j=0;j<(int)p.x.size();++j) {
            if(!std::binary_search(p.free.begin(),p.free.end(),j)) assert(p.x[j]==p.orig[j]);
            if(j) assert(p.x[j]!=p.x[j-1]);
        }
    }
    assert(std::memcmp(out,joined,D)==0);
}
}
extern "C" void scores(int np,const int* lengths,const byte *mask,const byte *wire,
                       const uint32_t *words,int B,byte *out,int audit) {
    std::seed_seq seed(words,words+8);
    std::mt19937_64 engine(seed);
    std::vector<Panel> panels;
    for(int p=0;p<np;p++) {
        panels.emplace_back(wire,lengths[p],mask);
        wire+=lengths[p]; mask+=lengths[p];
    }
    for(int j=0;j<=B;j++) {
        if(j) for(auto &p:panels) p.shuffle(engine);
        count(panels,out+j*D,audit || j<=1);
    }
}
