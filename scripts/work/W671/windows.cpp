// All contiguous 9-card windows. Two directions at once by reflected labels.
// The target set and its reflection are disjoint. A deck has no repetitions,
// so nine consecutive target members certify exact unordered equality.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
using namespace std;
constexpr uint32_t P=2147483647;
using Board=array<unsigned char,83>;
constexpr int wanted[]={50,80,36,76,63,34,27,77,33};
constexpr unsigned pat=0x15555;
constexpr unsigned mask=0x3ffff;

template<unsigned A> inline uint32_t step(uint32_t s) {
    auto x=uint64_t(s)*A;
    uint32_t y=(x&P)+(x>>31);
    return y>=P ? y-P : y;
}
inline unsigned indexOf(uint64_t x) {
    // x=q*2^31+r = q*P+(q+r) with 0<=q<=82.
    unsigned q=x>>31;
    return q+((x&P)+q>=P);
}
template<unsigned A>
void emit(uint32_t seed,int i,int nearest,unsigned history){
    bool forward=(history&mask)==2*pat;
    cout<<"hit "<<A<<' '<<nearest<<' '<<forward<<' '<<(forward?P-seed:seed)<<' '<<(forward?74-i:i)<<'\n';
}
template<unsigned A> void scan(uint32_t lo,uint32_t hi){
    auto start=chrono::steady_clock::now();
    Board flags{};
    for(int x:wanted){
        assert(!flags[x] && !flags[82-x]);
        flags[x]=1;flags[82-x]=2;
    }
    for(uint32_t seed=lo;seed<hi;++seed) {
        Board a=flags,b=flags;
        uint32_t s=seed;
        unsigned ha=0,hb=0;
        for(int i=82;i>0;--i) {
            s=step<A>(s);
            uint64_t x=uint64_t(i)*s;
            unsigned u=indexOf(x+P/2), v=indexOf(x+s);
            // Emit the retiring label's flags then fill its hole.
            ha=(ha<<2)|a[u]; hb=(hb<<2)|b[v];
            a[u]=a[i]; b[v]=b[i];
            if(__builtin_expect((ha&mask)==pat || (ha&mask)==2*pat,0)) emit<A>(seed,i,1,ha);
            if(__builtin_expect((hb&mask)==pat || (hb&mask)==2*pat,0)) emit<A>(seed,i,0,hb);
        }
        ha=(ha<<2)|a[0];hb=(hb<<2)|b[0];
        if((ha&mask)==pat || (ha&mask)==2*pat) emit<A>(seed,0,1,ha);
        if((hb&mask)==pat || (hb&mask)==2*pat) emit<A>(seed,0,0,hb);
        if((seed&0x3ffffff)==0 || seed==hi-1)
            cout<<"through "<<seed<<' '<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    }
}
int main(int argc,char**argv){
    assert(argc==4);
    unsigned a=stoul(argv[1]),lo=stoul(argv[2]),hi=stoul(argv[3]);
    assert(lo>=1 && hi>lo && hi<=P);
    if(a==16807) scan<16807>(lo,hi);
    else {assert(a==48271);scan<48271>(lo,hi);}
}
