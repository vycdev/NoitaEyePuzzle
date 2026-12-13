#include <algorithm>
#include <cassert>
#include <cstdint>
#include <vector>
#include <array>
using namespace std;
struct Row {
    uint8_t x[5],d;
    int16_t score;
};
vector<Row> pool;
extern "C" int prepare(const uint64_t* raw,int n,const int* w){
    pool.clear();
    pool.reserve(n);
    int d=0;
    for(int i=0;i<n;++i){
        auto t=raw[i];
        if(!t){d++;continue;}
        Row r{};
        r.d=d;
        for(int j=0;t;++j,t>>=7){
            int x=t&127;
            assert(j<5 && x>=1 && x<=83);
            r.x[j]=x;
            for(int k=0;k<j;k++)r.score+=w[84*x+r.x[k]];
        }
        pool.push_back(r);
    }
    return pool.size();
}
extern "C" long long price(const long long* val,int scale,int* best,int* selected,long long* gaps){
    long long mx=-1000000000000LL;
    int k=0;
    const int block=30000;
    for(int i=0;i<(int)pool.size();i+=block){
        int end=min(i+block,(int)pool.size()),pos=i;
        long long peak=-1000000000000LL;
        for(int j=i;j<end;++j){
            auto& r=pool[j];
            auto x=r.x;
            long long gap=scale*(long long)r.score-val[84]-val[85]*r.d
                -val[x[0]]-val[x[1]]-val[x[2]]-val[x[3]]-val[x[4]];
            if(gaps)gaps[j]=-gap;
            if(gap>peak){peak=gap;pos=j;}
        }
        if(peak>0)selected[k++]=pos;
        mx=max(mx,peak);
    }
    *best=k;
    return mx;
}
extern "C" void getrows(int n,const int* ids,int* out){
    for(int i=0;i<n;i++){
        auto r=pool[ids[i]];
        for(int x:r.x)*out++=x;
        *out++=r.d;
        *out++=r.score;
    }
}
