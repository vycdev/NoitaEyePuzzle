#include "unlimited.cpp"
extern "C" void feasible(const U *y,int n,int mode,int post,int alphabet,uint64_t *result){
    Open z{};
    z.n=n;z.mode=mode;z.suffix=post;z.cap=300000000;
    z.stop=alphabet;z.best=alphabet+1;
    z.init(y);z.search();
    result[0]=z.nodes;result[1]=z.best;result[2]=z.chosen;
    result[3]=z.chosen>>64;result[4]=z.bestK;
}
