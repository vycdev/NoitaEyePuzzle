// Second route to matched nulls. Walk backward by direct modular powers.
// Each queue is the shortest forward prefix from a possible starting seed
// containing q distinct labels. No recency lists and no use of p-x symmetry.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <unordered_map>
#include <vector>
using U=uint32_t;
using L=uint64_t;
constexpr U B=1<<17, mask=B-1;
constexpr int ks[]={1,27,30,74,82,83};

static U read_value() {
    U x;
    if(std::fread(&x,4,1,stdin)!=1) std::abort();
    return x;
}

struct Menu {
    std::vector<uint8_t> flags;
    std::array<std::unordered_map<U,U>,60> routes;
    U target;
    void mark(U x,U bit) { flags[x/4] |= bit << (2*(x%4)); }
    int get(U x) const { return (flags[x/4] >> (2*(x%4)))&3; }
    void read(U p) {
        target=read_value();
        flags.resize(p/4+1);
        U total=read_value();
        for(U i=0;i<total;++i) mark(read_value(),1);
        U m=read_value();
        for(U i=0;i<m;++i) for(auto& d:routes) {
            U x=read_value();
            assert(get(x)&1);
            ++d[x];
            mark(x,2);
        }
    }
};

struct Totals {
    L support=0, matched=0, whole=0, retry=0, same=0, at_target=0;
    L same_count=0, shared=0, shared_seeds=0;
    U until=0, pos=0, bits=0;
    void flush(U t) {
        U weight=t-until;
        if(bits&1) whole+=weight;
        if(bits&2) retry+=weight;
        if(bits&4) same+=weight;
        if(bits&8) at_target+=weight;
    }
    void enter(U t,U y,U x,const Menu& menu,int id) {
        if(t>B) flush(t);
        until=std::max(B+1,t);
        pos=y;
        bits=menu.get(x);
        U mult=0;
        if(bits&2) {
            auto& d=menu.routes[id];
            auto it=d.find(x);
            if(it!=d.end()) {
                mult=it->second;
                bits|=4;
            }
        }
        if(x==menu.target) bits|=8;
        if(t>B) {
            ++support;
            matched+=bits&1;
            same_count+=mult!=0;
            shared+=mult>1;
            if(mult>1) shared_seeds+=mult;
        }
    }
    void print(int n,int r,int f,int k) {
        std::printf("%d %d %d %d",n,r,f,k);
        for(L z:{support,matched,at_target,whole,retry,same,same_count,shared,shared_seeds})
            std::printf(" %llu",(unsigned long long)z);
        std::puts("");
    }
};

struct Window {
    U freq[83]{}, left=1, unique=0;
    std::vector<U> jump=std::vector<U>(B);
    Totals out[6];
    template<bool multi>
    void move(U t, const uint8_t* label, const U* state,U required,const Menu& menu,int id) {
        unique+=(freq[label[t&mask]]++==0);
        if(unique<required) {
            assert(t<B);
            return;
        }
        assert(t-left<mask);
        // Consume time in reverse order. Adding at the near end can remove an
        // arbitrary prefix of the old queue at its far end, but never re-add it.
        while(true) {
            U& count=freq[label[left&mask]];
            if(count==1 && unique==required) break;
            assert(count);
            unique-=(--count==0);
            ++left;
        }
        U pos=left-1;
        if(multi) jump[t&mask]=pos;
        if(t<B || (t>B && pos==out[0].pos)) return;
        int depth=1;
        for(int i=0;i<(multi?6:1);++i) {
            while(depth<ks[i]) {
                assert(t-pos<B && pos>0);
                pos=jump[pos&mask];
                ++depth;
            }
            if(t>B && pos==out[i].pos) break;
            assert(t-pos<B && pos>0);
            out[i].enter(t,pos,state[(pos+1)&mask],menu,id+i);
        }
    }
};

template<U p,U inverse,bool multi>
void run(const Menu& menu,int which,int n,int r) {
    auto before=std::chrono::steady_clock::now();
    const int base=which<3 ? 4*which+r*2 : 12+24*(which-3)+12*r;
    std::vector<U> states(B);
    std::vector<uint8_t> labels(B);
    Window full,forced;
    // At tick t the new draw is x, and the seed being counted is x/A.
    U x=1, initial=0;
    constexpr U end=B+p-1;
    for(U t=1;t<=end;++t) {
        if(t==B+1) initial=x;
        states[t&mask]=x;
        L a=L(n-r)*x;
        U j=a/p;
        if(r && 2*(a-j*L(p))>p) ++j;
        labels[t&mask]=j;
        full.move<multi>(t,labels.data(),states.data(),n,menu,base);
        forced.move<multi>(t,labels.data(),states.data(),n-1,menu,base+(multi?6:1));
        x=(L(x)*inverse)%p;
    }
    assert(x==initial);
    for(int f:{0,1}) for(int i=0;i<(multi?6:1);++i) {
        auto& stat=(f?forced:full).out[i];
        stat.flush(end+1);
        stat.print(n,r,f,ks[i]);
    }
    std::printf("seconds %.6f\n",std::chrono::duration<double>(std::chrono::steady_clock::now()-before).count());
    std::fflush(stdout);
}

template<U p,U inv> void batch(int r) {
    Menu menu;
    menu.read(p);
    for(int i=0;i<5;++i) {
        const int n=p<100 ? i+3 : std::array<int,5>{27,30,74,82,83}[i];
        if(i<3) run<p,inv,false>(menu,i,n,r);
        else run<p,inv,true>(menu,i,n,r);
    }
}

int main(int argc,char** argv) {
    if(argc!=3) return 1;
    U p=std::atoi(argv[1]),r=std::atoi(argv[2]);
    assert(r<=1);
    if(p==31) batch<31,21>(r);
    else if(p==43) batch<43,29>(r);
    else if(p==2147483647) batch<2147483647,1407677000>(r);
    else return 1;
}
