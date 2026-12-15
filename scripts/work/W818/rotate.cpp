// Direct cycle search, independent of enumerating/completing projection sets.
// Branch backwards over the period ending at the last known covering start.
#include "../W800/reverse.cpp"
namespace rotated {
struct Cycle {
    rev::Path base;
    int period,anchor,first;
    int choices[T][16],nc[T];
    uint64_t tries=0,counts[T]={};
    uint64_t lengths[T][16]={};
    int saved=0,cap; U* out;
    clock_t limit;
    void close(){
        // Complete the missing earlier and later copies by exact repetition.
        for(int i=first-1;i>=0;i--)base.begin[i]=base.begin[i+period]-period;
        for(int t=base.low;t<first;t++)for(auto x:base.when[t]){
            auto g=[&](int p,int i){return base.z[p][i][base.begin[i]];};
            if((g(x.p,x.a)==g(x.p,x.b))!=(g(x.q,x.c)==g(x.q,x.d)))return;
        }
        counts[period]++;
        int mask=0;
        for(int i=anchor;i>first;){
            int s=base.begin[i-1];
            assert(i-s>=2 && i-s<=16);
            mask|=1<<(i-s-2);
            i=s;
        }
        lengths[period][__builtin_popcount(mask)]++;
        if(cap){
            assert(saved<cap);
            for(int i=anchor;i<base.h;i++)base.begin[i]=base.begin[i-period]+period;
            assert(base.begin[base.high]==anchor);
            *out++=period;
            copy_n(base.begin,base.h,out);
            out+=base.h;
            saved++;
        }
    }
    void visit(int e){
        if((++tries & 8191)==0 && clock()>limit)throw 1;
        if(e==first){close();return;}
        for(int i=0;i<nc[e];i++){
            int s=choices[e][i];
            if(s<first || (s==first && e+period<=base.high))continue;
            if(base.check(s,e))visit(s);
        }
    }
    void solve(int k){
        assert(k<=base.high-15);
        for(period=2;period<=k;period++){
            // Each legal edge occurs with the same length at all congruent
            // positions. It cannot cover a mandatory origin in its interior.
            for(int e=0;e<=base.high;e++){
                nc[e]=0;
                for(int s=max(0,e-16);s<=e-2;s++){
                    int d=e-s;
                    if(s%period+d>period)continue;
                    bool ok=true;
                    for(int j=s%period;j<base.h;j+=period)
                        if(!base.good[j][min(base.h,j+d)]){ok=false;break;}
                    if(ok)choices[e][nc[e]++]=s;
                }
            }
            for(anchor=base.high-15;anchor<=base.high;anchor++){
                first=anchor-period;
                if(first+2>anchor || base.high-anchor>=period)continue;
                if(base.check(anchor,base.high+1))visit(anchor);
            }
        }
    }
};
}
extern "C" int cycles(const U* lens,const U* g,int nr,const U* spans,int stop,int inv,int bar,
                      int maxperiod,int capacity,double seconds,U* paths,uint64_t* out){
    rotated::Cycle x;
    x.limit=clock()+seconds*CLOCKS_PER_SEC;
    x.cap=capacity;x.out=paths;
    x.base.load(9,lens,g,spans,nr,83,stop,inv,16,bar,2,82);
    try{x.solve(maxperiod);}catch(int){return -1;}
    copy_n(x.counts,maxperiod+1,out);
    out[maxperiod+1]=x.tries;
    return x.saved;
}
extern "C" int sizes(const U* lens,const U* g,int nr,const U* spans,int stop,int inv,int bar,
                     int maxperiod,double seconds,uint64_t* out){
    rotated::Cycle x;
    x.limit=clock()+seconds*CLOCKS_PER_SEC;
    x.cap=0;x.out=nullptr;
    x.base.load(9,lens,g,spans,nr,83,stop,inv,16,bar,2,82);
    try{x.solve(maxperiod);}catch(int){return -1;}
    for(int p=0;p<=maxperiod;p++)copy_n(x.lengths[p],16,out+16*p);
    return 0;
}
