// W727, anchored paths. Compile twice, once with -DDIRECT.
// Indexed: rising roots, occurrence lists per aligned block, range OR.
// Direct: falling roots within each slab, actual chronological consumption.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
using U = uint64_t;
using Mask = __uint128_t;
using Row = vector<int>;
constexpr unsigned P = 2147483647;
constexpr int N = 83;
constexpr Mask FULL = (Mask(1)<<N)-1;
constexpr int WAIT = 4096;
constexpr Mask bit(int x){return Mask(1)<<x;}
using Graph = array<Mask,N>;
int first(Mask x){
    return U(x)?__builtin_ctzll(U(x)):64+__builtin_ctzll(U(x>>64));
}
int sizeOf(Mask x){
    return __builtin_popcountll(U(x))+__builtin_popcountll(U(x>>64));
}

struct Generator {
    int s, deck[N], pack[N], m=0;
    bool refill;
    int draw(int n){
#ifdef DIRECT
        // Schrage decomposition, error in nearest rounding below 1/(2P).
        int v = 16807*(s%127773)-2836*(s/127773);
        s = v>0 ? v : v+int(P);
        return int(double(s)/P*(n-1)+0.5);
#else
        s = 16807ULL*s%P;
        return (U(s)*(n-1)+P/2)/P;
#endif
    }
    Generator(int stop,bool refill):s(234899046),refill(refill){
        for(int i=0;i<N;++i) deck[i]=i;
        for(int t=0;t<stop;++t) swap(deck[N-1-t],deck[draw(N-t)]);
        assert(s==(stop==9?1465118639:stop==82?278659395:1914101305));
    }
    int next(){
        if(!refill) return deck[draw(N)];
        if(m==0){
            copy(deck,deck+N,pack);
            m=N;
        }
        int j = draw(m);
        int x = pack[j];
        --m;
        pack[j]=pack[m];
        return x;
    }
};

// One bit per position for each label within a word. Links bypass empty words.
// Skipped intervals use an idempotent sparse table over blocks of 16.
struct Index {
    struct Block { unsigned mask, next; };
    vector<array<Block,N>> links;
    vector<Mask> head,tail;
    vector<vector<Mask>> range;
    const vector<uint8_t>& tape;
    Index(const vector<uint8_t>& tape):tape(tape){
#ifndef DIRECT
        int n = tape.size();
        int b = (n+31)/32;
        links.resize(b);
        head.resize(n);
        tail.resize(n);
        range.emplace_back((n+15)/16);
        for(int i=0;i<n;++i){
            int x = tape[i];
            links[i>>5][x].mask |= 1U<<(i&31);
            range[0][i>>4] |= bit(x);
            head[i] = bit(x) | ((i&15)?head[i-1]:0);
        }
        for(int i=n-1;i>=0;--i)
            tail[i]=bit(tape[i]) | ((i&15)==15 || i==n-1?0:tail[i+1]);
        array<unsigned,N> next;
        next.fill(n);
        for(int i=b-1;i>=0;--i){
            for(int x=0;x<N;++x){
                auto& w=links[i][x];
                w.next=next[x];
                if(w.mask) next[x]=32*i+__builtin_ctz(w.mask);
            }
        }
        for(int k=1; k<256 && k<int(range.back().size()); k<<=1){
            auto& prev=range.back();
            vector<Mask> row(prev.size()-k);
            for(size_t i=0;i<row.size();++i) row[i]=prev[i]|prev[i+k];
            range.push_back(std::move(row));
        }
#endif
    }
    int event(int pos,int x,int y,Mask& mask) const {
        int a=pos+1;
#ifdef DIRECT
        mask=0;
        int j=a;
        for(; j<int(tape.size()) && j<=pos+WAIT; ++j){
            int z=tape[j];
            if(z==y) return j;
            if(z!=x) mask |= bit(z);
        }
        return -1;
#else
        if(a>=int(tape.size())) return -1;
        auto w=links[a>>5][y];
        unsigned z=w.mask & (~0U<<(a&31));
        int b=z?((a&~31)+__builtin_ctz(z)):int(w.next);
        if(b>=int(tape.size()) || b-pos>WAIT) return -1;
        int l=(a>>4)+1,r=(b-1)>>4;
        Mask skipped=0;
        if(l<=r){
            skipped=tail[a] | head[b-1];
            if(l<r){
                int k=31-__builtin_clz(r-l);
                skipped |= range[k][l] | range[k][r-(1<<k)];
            }
        }else for(int i=a;i<b;++i) skipped |= bit(tape[i]);
        mask = skipped & ~bit(x);
        return b;
#endif
    }
};

struct Path {
    Row word, stops;
    vector<Mask> masks;
    Path(const Row& w):word(w),stops(w.size(),-1),masks(w.size()){}
    // If the emission lands on the old endpoint, all later events start
    // identically. Replace the incoming interval even in that case.
    bool extend(int i,const Index& idx){
        for(size_t t=1;t<word.size();++t){
            int j=idx.event(i,word[t-1],word[t],masks[t]);
            if(j<0) return false;
            if(j==stops[t]) break;
            stops[t]=j;
            i=j;
        }
        return true;
    }
    void add(Graph& g)const{
        for(size_t i=1;i<word.size();++i) g[word[i]] |= masks[i];
    }
};

#ifdef OVERLAP
#include "overlap.h"
#endif

struct Totals {
    U count=0, hist[3404]{}, check=0, xorcheck=0, fallback=0;
    int minimum=N;
#ifdef OVERLAP
    void eventBound(U start,const vector<Path>& paths){
        int c=findClique(paths);
        ++hist[c]; ++count;
        minimum=min(minimum,c);
        U h=(start+1)*0x9e3779b97f4a7c15ULL+U(c);
        check+=h;
        xorcheck^=h;
    }
#endif
    void add(U start,const Graph& g){
        // Count absent unordered edges twice independently by row direction.
        int absent=0;
        U fingerprint=(start+1)*0x9e3779b97f4a7c15ULL;
        for(int x=0;x<N;++x){
            Mask row=g[x];
            assert(!(row & bit(x)));
            fingerprint=(fingerprint^U(row))*0x100000001b3ULL+U(row>>64);
#ifdef DIRECT
            Mask z=(bit(x)-1) & ~row;
#else
            Mask z=FULL & ~(bit(x+1)-1) & ~row;
#endif
            while(z){
                int y=first(z);
                z&=z-1;
                absent+=!(g[y]&bit(x));
            }
        }
        ++hist[absent]; ++count; check+=fingerprint; xorcheck^=fingerprint;
        int bound=N-absent;
        if(bound<=37){
            ++fallback;
            Mask left=FULL;
            for(int x=0;x<N;++x) if(left&bit(x)){
                Mask missing=left & ~g[x] & ~(bit(x+1)-1);
                while(missing){
                    int y=first(missing);
                    if(!(g[y]&bit(x))) left &= ~bit(y);
                    missing&=missing-1;
                }
            }
            for(int x=0;x<N;++x) if(left&bit(x))
                for(int y=0;y<x;++y) if(left&bit(y))
                    assert((g[x]&bit(y)) || (g[y]&bit(x)));
            bound=sizeOf(left);
        }
        minimum=min(minimum,bound);
    }
};

void run(int stop,int refill,U length,const vector<int>& small,const vector<Row>& words){
    Generator gen(stop,refill);
    const int initial=gen.s;
#ifdef DIRECT
    constexpr int slab=196608;
#else
    constexpr int slab=262144;
#endif
    int wmax=0;
    for(auto& row:words) wmax=max(wmax,int(row.size()));
    const int overlap=small.empty()?32768:wmax*int(small.size());
    U slot[N]{}, last[N]{};
    U gap=0, generated=0;
    bool cycled=false;
    Totals sums;
    vector<uint8_t> v;
    int tick=0;
    for(U offset=0;offset<length;offset+=slab){
        int n=min<U>(slab,length-offset);
        while(v.size()<size_t(n+overlap)){
            int a=small.empty()?gen.next():small[generated%small.size()];
            v.push_back(a);
            ++generated;
            if(generated<=length) ++slot[a];
            if(generated==P-1 && small.empty()){
                assert(gen.s==initial);
                cycled=true;
            }
            if(last[a]) gap=max(gap,generated-last[a]);
            last[a]=generated;
        }
        Index idx(v);
        vector<Path> paths;
        for(auto& word:words) paths.emplace_back(word);
        for(int u=0;u<n;++u){
#ifdef DIRECT
            int i=n-1-u;
#else
            int i=u;
#endif
            if(v[i]!=words.front()[0]) continue;
#ifndef OVERLAP
            Graph g{};
#endif
            for(auto& path:paths){
                if(!path.extend(i,idx)){
                    cerr<<"UNKNOWN wait or slab overlap"<<endl;
                    exit(3);
                }
#ifndef OVERLAP
                path.add(g);
#endif
            }
#ifdef OVERLAP
            sums.eventBound(offset+i,paths);
#else
            sums.add(offset+i,g);
#endif
        }
        v.erase(v.begin(),v.begin()+n);
        if(double(clock())/CLOCKS_PER_SEC>=1190){
            cerr<<"UNKNOWN CPU"<<endl;
            exit(4);
        }
        if(int((offset+n)>>28)>tick){
            ++tick;
            cerr<<stop<<" slabs "<<tick<<" cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
        }
    }
    if(length>=P-1 && small.empty()) assert(cycled);
    assert(sums.count==slot[words[0][0]]);
    cout<<length<<" "<<sums.count<<" "<<gap<<" "<<sums.minimum<<" "<<sums.fallback
        <<" "<<sums.check<<" "<<sums.xorcheck<<"\n";
    for(auto c:slot) cout<<c<<" ";
    cout<<"\n";
    for(int i=0;i<=3403;++i) if(sums.hist[i]) cout<<i<<" "<<sums.hist[i]<<" ";
    cout<<-1<<endl;
}

int main(){
    ios::sync_with_stdio(false);
    int stop,refill,n,m;
    U length;
    while(cin>>stop>>refill>>length>>n>>m){
        Row tape(n);
        for(auto& x:tape) cin>>x;
        vector<Row> words(m);
        for(auto& row:words){
            int len;cin>>len;
            row.resize(len);
            for(auto& x:row) cin>>x;
            assert(row[0]==words.front()[0] && adjacent_find(row.begin(),row.end())==row.end());
        }
        run(stop,refill,length,tape,words);
    }
    cerr<<"CPU "<<double(clock())/CLOCKS_PER_SEC<<endl;
}
