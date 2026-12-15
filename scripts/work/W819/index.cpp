// Index all 25-cell windows by the graph of consecutive equalities.
// Hash collisions add exact comparisons and never discard candidates.
#include <cstdint>
#include <cstring>
#include <cassert>
#include <algorithm>
#include <array>
#include <vector>
#include <numeric>
using Byte=unsigned char;
using U=uint32_t;
constexpr int K=83, N=150, B=2048;
static U rotate(U x,int n){return (x<<n)|(x>>(32-n));}
static const auto H=[](){
    std::array<U,25> key{};
    U x=3913827;
    for(int i=1;i<25;++i){
        x^=x<<13; x^=x>>17; x^=x<<5;
        key[i]=x;
    }
    return key;
}();
static const auto gone=[](){
    std::array<U,25> r{};
    for(int d=1;d<25;d++) r[d]=rotate(H[d],25-d);
    return r;
}();

// Right-maximize from this position. For a count, any successful
// subinterval extends to a maximal one with all three properties.
static bool exact(const Byte*x,const Byte*y,int n) {
    Byte f[K]={},g[K]={};
    int repeats=0;
    bool diff=false;
    for(int j=0;j<n;j++){
        int a=x[j], b=y[j];
        if((f[a] && f[a]!=b+1) || (g[b] && g[b]!=a+1)) return false;
        repeats+=f[a]!=0;
        f[a]=b+1; g[b]=a+1; diff|=a!=b;
        if(j>=24 && repeats>=3 && diff) return true;
    }
    return false;
}
struct Record { U hash; int next,p,a; };
static int count(const Byte* flat,const Byte*lens) {
    Record index[9*N];
    int head[B]={},ptr=0,count=0;
    const Byte *row[9];
    std::array<uint64_t,(81*2*N+63)/64> accepted{};
    for(int p=0;p<9;p++) {
        const Byte *x=row[p]=flat;
        flat+=lens[p];
        int prev[K];
        std::fill_n(prev,K,-N);
        U h=0,remove[N+25]={};
        const int before=ptr;
        for(int t=0;t<lens[p];t++){
            // Encode the predecessor distances within the last 25 places.
            int d=t-prev[x[t]];
            prev[x[t]]=t;
            h=rotate(h,1)^remove[t];
            if(d<25) {
                h^=H[d];
                remove[t+25-d]=gone[d];
            }
            if(t<24) continue;
            const int a=t-24;
            int k=h&(B-1);
            for(int i=head[k];i;i=index[i].next){
                auto s=index[i];
                if(s.hash!=h || s.a==a) continue;
                int q=s.p, off=a-s.a;
                int id=(p*9+q)*2*N+off+N;
                uint64_t bit=1ULL<<(id%64);
                if(accepted[id/64]&bit) continue;
                if(exact(x+a,row[q]+s.a,std::min(lens[p]-a,lens[q]-s.a))){
                    accepted[id/64]|=bit; ++count;
                }
            }
            index[++ptr]={h,0,p,a};
        }
        // Exclude all same-panel comparisons.
        for(int i=before+1;i<=ptr;i++) {
            int k=index[i].hash&(B-1);
            index[i].next=head[k]; head[k]=i;
        }
    }
    return count;
}

constexpr int P=2147483647;
static int next_state(int x) {
    // Schrage decomposition, with no 64-bit product or division by P.
    int v=16807*(x%127773)-2836*(x/127773);
    return v>0 ? v : v+P;
}
struct Clock {Byte f[82],g[82];};
struct Board {
    std::vector<Clock> table;
    int start;
    Board(int seed,int offset,int width,int n):table(width+81*(n-1)),start(offset){
        std::vector<int> states(table.size()+81);
        for(int i=0;i<offset;i++) seed=next_state(seed);
        for(auto& x:states) x=seed=next_state(seed);
        for(size_t t=0;t<table.size();t++) {
            auto &m=table[t];
            std::iota(m.f,m.f+82,0);
            for(int k=0;k<81;k++) {
                int i=81-k,j=int((double(i)*states[t+k])/P+0.5);
                std::swap(m.f[i],m.f[j]);
            }
            for(int i=0;i<82;i++) m.g[m.f[i]]=i;
        }
    }
};
extern "C" Board *make_table(int s,int offset,int width,int length) {
    return new Board(s,offset,width,length);
}
extern "C" void drop_table(Board *table) {delete table;}
extern "C" void permutation(Board *table,int offset,int t,Byte *dest){
    auto &m=table->table.at(offset-table->start+81*t);
    std::memcpy(dest,m.f,82);
}

struct Input {
    Byte rank[9*N],lookup[83][83],after[83][82];
    bool good=true;
    Input(const Byte* order,const Byte* sizes,const Byte* print){
        for(int i=0;i<83;i++){
            int t=0;
            for(int j=0;j<83;j++) if(i!=j){
                lookup[order[i]][order[j]]=t;
                after[i][t++]=j;
            }
        }
        int a=0;
        for(int p=0;p<9;p++){
            int prev=order[0];
            for(int j=0;j<sizes[p];j++,a++){
                if(prev==print[a]) {good=false;return;}
                rank[a]=lookup[prev][print[a]];
                prev=print[a];
            }
        }
    }
    void apply(const Board &b,int offset,int direction,const Byte*sizes,Byte* out) const {
        int a=0;
        for(int p=0;p<9;p++){
            int prev=0;
            const Clock *m=b.table.data()+(offset-b.start);
            for(int j=0;j<sizes[p];j++,a++){
                auto &q=m[81*j];
                int z=(direction?q.f:q.g)[rank[a]];
                out[a]=prev=after[prev][z];
            }
        }
    }
};
extern "C" void scores(const Byte *order, const Byte*sizes,const Byte*print,
                        const Board*b,int first,int width,int *out) {
    Input in(order,sizes,print);
    if(!in.good) {
        std::fill_n(out,width*2,-1);
        return;
    }
    for(int k=first;k<first+width;k++) for(int d=0;d<2;d++) {
        Byte slots[9*N];
        in.apply(*b,k,d,sizes,slots);
        *out++=count(slots,sizes);
    }
}
extern "C" int get_slots(const Byte *order,const Byte*sizes,const Byte*print,
                        const Board*b,int first,int direction,Byte *out) {
    Input in(order,sizes,print);
    if(!in.good) return 0;
    in.apply(*b,first,direction,sizes,out);
    return 1;
}
