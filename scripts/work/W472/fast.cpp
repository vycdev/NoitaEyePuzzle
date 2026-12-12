// C++17 helper for follow-ups. All positions are body clocks.
#include <algorithm>
#include <array>
#include <cstdint>
#include <random>
#include <vector>
#include <cmath>

using byte_t=unsigned char;
using ull=unsigned long long;
struct Random {
    std::mt19937_64 g;
    explicit Random(ull seed):g(seed){}
    // Uniform [0,n) by multiply-high with rejection.
    unsigned operator()(unsigned n){
        ull prod=unsigned(g())*ull(n);
        while(unsigned(prod)<n && unsigned(prod)<unsigned(-n)%n)
            prod=unsigned(g())*ull(n);
        return prod>>32;
    }
};
static constexpr int L[]={98,102,117,101,136,123,118,119,113};
using Counts=std::array<int,83>;
using Panels=std::array<byte_t,1027>;
using Score=std::array<int,10>;
static bool legal(const byte_t *a,int n,int lead) {
    for(int i=0;i<n;++i){
        if(a[i]==lead) return false;
        lead=a[i];
    }
    return true;
}
extern "C" int deal(ull seed, const byte_t* parent, const byte_t *base,
                    const int *factor, byte_t* out){
    Random rng(seed);
    std::vector<int> pools[83];
    for(int i=0;i<83;++i) pools[parent[i]].push_back(i);
    Counts initial{};
    for(int i=0;i<1027;++i) initial[base[i]]++;
    for(int attempt=1;attempt<=256;attempt++){
        Counts counts=initial, last;
        int offset=0;
        for(int n:L){
            last.fill(-10);
            last[66]=-1;
            for(int j=0;j<n;++j){
                auto &pool=pools[parent[base[offset+j]]];
                int total=0;
                Counts cum;
                for(int x:pool){
                    int d=j-last[x];
                    total+=counts[x]*(d==1?0:d>6?20:factor[d-2]);
                    cum[x]=total;
                }
                if(!total) goto retry;
                int u=rng(total);
                for(int x:pool) if(cum[x]>u){
                    counts[x]--;
                    last[x]=j;
                    out[offset+j]=x;
                    break;
                }
            }
            offset+=n;
        }
        return attempt;
        retry:;
    }
    return 0;
}

static void tally(const byte_t *a,int n,int half,Score &first,Score &pairs){
    for(int j=26;j<n;j++){
        bool seen=false;
        for(int d=2;d<=6 && d<=j-24;++d){
            if(a[j-d]==a[j]){
                int k=5*half+d-2;
                pairs[k]++;
                if(!seen) first[k]++;
                seen=true;
            }
        }
    }
}

extern "C" int simulate(ull seed, const byte_t *src, int fixed, int B, int *out){
    Random rng(seed);
    int peak=0;
    for(int t=0;t<=B;++t){
        Score first{},pairs{};
        int offset=0,p=0;
        for(int n:L){
            byte_t tmp[136];
            std::copy(src+offset,src+offset+n,tmp);
            if(t){
                int tries=0;
                do {
                    if(++tries>100000) return -1;
                    for(int i=n-1;i>fixed;--i)
                        std::swap(tmp[i],tmp[fixed+rng(i+1-fixed)]);
                } while(!legal(tmp+fixed,n-fixed,fixed?tmp[fixed-1]:66));
                peak=std::max(peak,tries);
            }
            tally(tmp,n,p>=4,first,pairs);
            offset+=n; p++;
        }
        for(auto &s:{first,pairs})
            for(int x:s) *out++=x;
    }
    return peak;
}

// Mask-aware independent N. Return counts by panel and lag.
extern "C" int conditional(ull seed, const byte_t* src, const byte_t* locked,
                           int masked, int B, int* result) {
    Random rng(seed);
    int peak=0,offset=0;
    for(int p=0;p<9;++p){
        int n=L[p];
        byte_t tmp[136];
        std::copy(src+offset,src+offset+n,tmp);
        std::vector<int> free;
        for(int j=0;j<n;j++)
            if(!locked[offset+j]) free.push_back(j);
        for(int r=0;r<=B;++r){
            if(r){
                int tries=0;
                do {
                    if(++tries>100000) return -1;
                    for(int i=int(free.size())-1;i>0;--i)
                        std::swap(tmp[free[i]],tmp[free[rng(i+1)]]);
                } while(!legal(tmp,n,-1));
                peak=std::max(peak,tries);
            }
            int *x=result+90*r+p*10;
            int blocked=-1;
            std::vector<int> occ[83];
            for(int j=24;j<n;++j){
                if(masked && locked[offset+j]) blocked=j;
                for(int d=2;d<=6 && j-d>=24 && j-d>blocked;d++)
                    if(tmp[j-d]==tmp[j]){
                        x[d+3]++;
                        if(std::find(tmp+j-d+1,tmp+j,tmp[j])==tmp+j)
                            x[d-2]++;
                    }
                occ[tmp[j]].push_back(j);
            }
            int check[10]={};
            for(auto &v:occ){
                for(int a=0;a<int(v.size());a++) for(int b=a+1;b<int(v.size());b++){
                    int d=v[b]-v[a];
                    if(d>6) break;
                    if(d<2) return -2;
                    if(masked && std::count(locked+offset+v[a],locked+offset+v[b]+1,1)) continue;
                    check[3+d]++;
                    if(b==a+1) check[d-2]++;
                }
            }
            if(!std::equal(x,x+10,check)) return -3;
        }
        offset+=n;
    }
    return peak;
}
