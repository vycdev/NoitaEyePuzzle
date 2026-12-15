#include <algorithm>
#include <cassert>
#include <cstdint>
#include <array>
#include <vector>
namespace {
using B=uint8_t;
constexpr int K=83,W=34,N=150;
struct Scorer {
    int count[K*K]={};
    int pos[K*K]={};
    int clock=1;
    // Slide cardinalities on each diagonal and empty the counter at end.
    int best(const B*x,const B*y,int a,int b) {
        int result=0;
        for(int d=W-a;d<=b-W;d++) if(d) {
            int l=std::max(0,-d),end=std::min(a,b-d);
            int r=0;
            auto id=[&](int i){return x[i]*K+y[i+d];};
            int i=l;
            for(;i<l+W;i++) r+=count[id(i)]++>0;
            result=std::max(result,r);
            for(;i<end;i++){
                r-=--count[id(i-W)]>0;
                r+=count[id(i)]++>0;
                result=std::max(result,r);
            }
            for(int j=end-W;j<end;j++) count[id(j)]=0;
        }
        return result;
    }
    // Independent sweep backwards. When a pair repeats in the next 33
    // positions it contributes once to every window covering that interval.
    int by_next(const B*x,const B*y,int a,int b) {
        int result=0;
        for(int d=b-W;d>=W-a;d--) if(d){
            int l=std::max(-d,0),last=std::min(a,b-d)-1;
            int delta[N]={};
            for(int j=last;j>=l;j--){
                int k=x[j]*K+y[j+d];
                int lag=clock-pos[k];
                if(pos[k] && lag<W){
                    int first=std::max(l,j+lag-W+1),end=std::min(j,last-W+1);
                    delta[first]++;
                    delta[end+1]--;
                }
                pos[k]=clock++;
            }
            clock+=W;
            int now=0;
            for(int j=l;j<=last-W+1;j++){
                now+=delta[j];
                result=std::max(result,now);
            }
        }
        return result;
    }
};
}
extern "C" int short_score(const B* flat,const B* lens,const B* all,B* weights,int first){
    Scorer s;
    const B *row[9];
    for(int p=0;p<9;p++){
        row[p]=flat+first-1;
        flat+=lens[p];
    }
    int t=0;
    for(int p=0;p<9;p++)for(int q=p+1;q<9;q++){
        int a=lens[p]-first+1,b=lens[q]-first+1;
        int n=s.best(row[p],row[q],a,b);
        assert(n==s.by_next(row[p],row[q],a,b));
        weights[t++]=n;
    }
    int high=0;
    for(int i=0;i<945;i++,all+=4)
        high=std::max(high,weights[all[0]]+weights[all[1]]+weights[all[2]]+weights[all[3]]);
    return high;
}
