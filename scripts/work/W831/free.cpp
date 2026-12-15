// Forget every duration earlier than the block covering raw c64. Charge
// each valid pair (first covering start, completed nominal table) once.
#include "../W800/forward.cpp"
namespace loosen {
using namespace front;
struct Free {
    Walker w;
    const U *bin;
    int tab[6]={};
    uint64_t count=0;
    void grow(int s,int mult){
        int k=bin[s],known=tab[k],old=w.depth;
        for(int len=1;len<=(known?known:16);++len){
            int t=s+len-1;
            if(t<=w.high && !w.extend(s,t,0))break;
            if(t<w.low || len<2 || (known && known!=len))continue;
            tab[k]=len;
            int ways=known?mult:mult/15;
            if(t>=w.high)count+=ways;
            else grow(t+1,ways);
        }
        tab[k]=known;
        while(w.depth>old)*w.trail[--w.depth]=0;
    }
};
}
extern "C" uint64_t local(const uint8_t* lens,const uint8_t* g,int stop,int inv,int q,const uint8_t* bin,const uint8_t* spans){
    loosen::Free probe;
    probe.bin=bin;
    probe.w.prepare(9,lens,g,spans,3,83,stop,inv,16,83,2,82);
    int ways=1;for(int i=0;i<q;i++)ways*=15;
    for(int s=probe.w.low-15;s<=probe.w.low;s++)probe.grow(s,ways);
    return probe.count;
}
