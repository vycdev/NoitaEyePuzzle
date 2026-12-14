// Count start multiplicities for retry endpoints without materializing the PM cycle.
// Usage: cycle p multiplier target first_tick count (little-endian menu u32 via stdin).
// One tick processes two states s,p-s. Complementing the stream preserves recency ranks.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

using U = uint32_t;
using L = uint64_t;
constexpr int B = 1<<18;   // verified on every actual jump before reading
constexpr int ks[] = {1,27,30,74,82,83};

struct Stat {
    L endpoints=0, mass=0, hits=0, matched_endpoints=0, target_mass=0;
    int peak=0, witness=0, longest=0;
    void add(U x, int w, int flags, int d) {
        endpoints+=2;
        mass+=2*w;
        hits+=w*(flags&3);
        matched_endpoints+=flags&3;
        if(flags&4) target_mass+=w;
        if(w>peak) { peak=w; witness=x; }
        longest=std::max(longest,d);
    }
};

// For completion of one row by time t, G(t)=latest possible start tick.
// For k rows the analogous upper envelope is G^k(t). Its increments give
// the number of starts finishing at t. Only update compositions on changes.
struct Envelope {
    std::vector<int> ring;
    int previous[6]{};
    Stat stats[6];
    void init(bool many) {
        if(many) ring.resize(B);
        std::fill_n(previous,6,-1);
    }
    template<bool many> int tick(int t, int upper, U x, int flags) {
        if(many) ring[t&(B-1)] = upper;
        if(upper==previous[0]) return 0;
        int pos=upper, count=0, step=1;
        for(int i=0;i<(many?6:1);++i){
            for(;step<ks[i] && pos>0;++step) {
                assert(t-pos<B);
                pos = ring[pos&(B-1)];
            }
            if(pos<=0) {
                assert(t<=B);
                break;
            }
            if(pos==previous[i]) break;
            if(t>B) {
                assert(previous[i]>0 && pos>previous[i] && t-previous[i]<B);
                stats[i].add(x,pos-previous[i],flags,t-previous[i]-1);
                ++count;
            }
            previous[i]=pos;
        }
        return count;
    }
};

// Circular list of bins in order of last occurrence, oldest first.
// At any instant the two oldest timestamps give both required upper bounds.
struct Window {
    int older[83]{}, newer[83]{}, last[83]{}, head=0;
    Envelope rule[2];
    void init(int n,bool many) {
        for(int i=0;i<n;++i) {
            older[i]=(i+n-1)%n;
            newer[i]=(i+1)%n;
        }
        for(auto& q:rule) q.init(many);
    }
    template<bool many> int tick(int x,int j,int t,int flags) {
        int left=older[j], right=newer[j];
        newer[left]=right; older[right]=left;
        if(head==j) head=right;
        int tail=older[head];
        older[j]=tail; newer[tail]=j; newer[j]=head; older[head]=j;
        last[j]=t;
        return rule[0].tick<many>(t,last[head]-1,x,flags)
             + rule[1].tick<many>(t,last[newer[head]]-1,x,flags);
    }
};

U power(U a, U d, U p) {
    U y=1;
    for(;d;d>>=1,a=L(a)*a%p) if(d&1) y=L(y)*a%p;
    return y;
}

template<U p,U a> int run(U target,U first,U count) {
    const auto t0=std::chrono::steady_clock::now();
    constexpr U period=p-1;
    assert(L(first)+count<=period/2 && power(a,period/2,p)==p-1);
    std::vector<unsigned char> menu((L(p)+31)/32 * 8,0);
    U value, menu_size=0;
    while(std::fread(&value,sizeof(U),1,stdin)) {
        assert(value>0 && value<p);
        const U slot=std::min(value,p-value);
        auto &v=menu[slot>>2];
        v+=1u<<((slot&3)*2);
        ++menu_size;
    }
    assert(!std::ferror(stdin));
    int bins[5] = {27,30,74,82,83};
    if(p<100) for(int i=0;i<5;++i) bins[i]=i+3;
    Window win[10];
    for(int i=0;i<10;++i) win[i].init(bins[i/2],i>=6);
    U x=power(a,(L(first)+period-(B%period))%period,p);
    L histogram[61]{};
    int target_seen=0;
    for(int t=1;t<=int(count)+B;++t) {
        x=L(x)*a%p;
        U slot=std::min(x,p-x);
        int flags=(menu[slot>>2]>>((slot&3)*2))&3;
        if(x==target || p-x==target) {
            flags+=4;
            target_seen+=t>B;
        }
        int supported=0;
        for(int i=0;i<10;++i) {
            int r=i%2;
            int j=(L(bins[i/2]-r)*x + (r?p/2:0))/p;
            supported += i<6 ? win[i].tick<false>(x,j,t,flags)
                             : win[i].tick<true>(x,j,t,flags);
        }
        if(t>B) histogram[supported]+=2;
    }
    assert(x==power(a,first+count,p));
    std::printf("slice %u %u %u %u %d\n",first,count,menu_size,x,target_seen);
    std::printf("hist");
    for(L x:histogram) std::printf(" %llu",(unsigned long long)x);
    std::printf("\n");
    for(int i=0;i<10;++i) for(int f:{0,1}) for(int m=0;m<(i>=6?6:1);++m) {
        const auto& s=win[i].rule[f].stats[m];
        std::printf("%d %d %d %d %llu %llu %llu %llu %llu %d %d %d\n",
            bins[i/2],i%2,f,ks[m],(unsigned long long)s.endpoints,
            (unsigned long long)s.mass,(unsigned long long)s.hits,
            (unsigned long long)s.matched_endpoints,(unsigned long long)s.target_mass,
            s.peak,s.witness,s.longest);
    }
    std::printf("seconds %.6f\n",std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count());
    return 0;
}

int main(int argc,char** argv) {
    if(argc!=6) return 1;
    U p=std::atoi(argv[1]),a=std::atoi(argv[2]),s=std::atoi(argv[3]);
    U first=std::atoi(argv[4]),count=std::atoi(argv[5]);
    if(p==31 && a==3) return run<31,3>(s,first,count);
    if(p==43 && a==3) return run<43,3>(s,first,count);
    if(p==2147483647 && a==16807) return run<2147483647,16807>(s,first,count);
    return 1;
}
