// Single-panel join. Two independent counts of admissible relative affine maps.
// Each support has size <=37. A larger/equal support is held fixed.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdio>
#include <ctime>
#include <cstdint>
#include <numeric>
#include <vector>
using namespace std;
using Mask=__uint128_t;
using Hist=array<long long,38>;
const Mask ALL=(Mask(1)<<82)-1;
constexpr int K=37;

struct Row {
    int a,b,size;
    Mask bits;
    vector<int> xs;
};
inline int countbits(Mask x){
    return __builtin_popcountll(x)+__builtin_popcountll(x>>64);
}
inline Mask spin(Mask x,int r) {
    return ((x<<r)&ALL)|(x>>(82-r));
}
inline bool legal(const Row &a,const Row &b){
    int d=a.a*b.b-a.b*b.a;
    return (d&1) && d%41!=0;
}

// A. First 14 bits give a necessary condition on fixed supports. The whole
// mask then gives the exact union. Process rows in nonincreasing size.
Hist partial(const vector<Row>& rows){
    Hist out{};
    constexpr int n=1<<14;
    vector<vector<int>> idx(n);
    for(int p=0;p<n;p++){
        auto &v=idx[p];
        for(int i=0;i<int(rows.size());i++)
            if(__builtin_popcount(p&~uint32_t(rows[i].bits))<=K-rows[i].size)
                v.push_back(i);
    }
    for(int j=0;j<int(rows.size());j++){
        auto &src=rows[j];
        for(int u=1;u<82;u+=2) if(u!=41) {
            Mask bits=0;
            for(int x:src.xs) bits|=Mask(1)<<(u*x%82);
            for(int delta=0;delta<82;delta++){
                for(int i:idx[int(bits)&(n-1)]){
                    if(i>=j) break;
                    auto &dst=rows[i];
                    int weight=countbits(dst.bits|bits);
                    if(weight<=K && legal(dst,src)) ++out[weight];
                }
                bits=spin(bits,1);
            }
        }
    }
    return out;
}

// B. For fixed A and scale u on B, the shifts for which ux+s lies in A
// are the mask A rotated by -ux. Keep shifts with <=h misses so far.
Hist offsets(const vector<Row>& rows){
    Hist out{};
    vector<array<unsigned char,37>> delta(rows.size()*40);
    for(int j=0;j<int(rows.size());j++){
        int id=j*40;
        for(int u=1;u<82;u++) if(gcd(u,82)==1){
            auto &w=delta[id++];
            int k=0;
            for(int v:rows[j].xs) w[k++]=(82-u)*v%82;
        }
    }
    for(int i=0;i<int(rows.size());i++){
        auto &a=rows[i];
        Mask good[82];
        for(int d=0;d<82;d++) good[d]=spin(a.bits,d);
        int h=K-a.size;
        for(int j=i+1;j<int(rows.size());j++){
            auto &b=rows[j];
            if(gcd(a.a*b.b-a.b*b.a,82)!=1) continue;
            for(int r=j*40;r<j*40+40;r++){
                auto &w=delta[r];
                if(h==0){
                    Mask s=ALL;
                    for(int t=0;t<b.size && s;t++) s&=good[w[t]];
                    if(s) out[K]+=countbits(s);
                }else if(h==1){
                    Mask both=ALL,one=ALL;
                    for(int t=0;t<b.size && one;t++){
                        Mask allow=good[w[t]];
                        one=(one&allow)|both;
                        both&=allow;
                    }
                    if(one) {
                        out[K-1]+=countbits(both);
                        out[K]+=countbits(one^both);
                    }
                }else{
                    Mask upto[38];
                    fill(upto,upto+h+1,ALL);
                    for(int t=0;t<b.size && upto[h];t++){
                        Mask allow=good[w[t]];
                        for(int k=h;k>0;k--) upto[k]=(upto[k]&allow)|upto[k-1];
                        upto[0]&=allow;
                    }
                    if(upto[h]){
                        Mask prev=0;
                        for(int k=0;k<=h;k++){
                            out[a.size+k]+=countbits(upto[k]^prev);
                            prev=upto[k];
                        }
                    }
                }
            }
        }
    }
    return out;
}
int main(){
    int n;
    while(scanf("%d",&n)==1){
        vector<Row> rows(n);
        for(auto &row:rows){
            if(scanf("%d%d%d",&row.a,&row.b,&row.size)!=3) return 1;
            row.xs.resize(row.size);
            row.bits=0;
            for(auto &v:row.xs){
                if(scanf("%d",&v)!=1 || v<0 || v>=82) return 2;
                row.bits|=Mask(1)<<v;
            }
            assert(countbits(row.bits)==row.size && row.size<=K);
        }
        stable_sort(rows.begin(),rows.end(),[](auto &a,auto &b){return a.size>b.size;});
        long long pairs=0;
        for(int i=0;i<n;i++) for(int j=i+1;j<n;j++)
            pairs+=legal(rows[i],rows[j]);
        clock_t t=clock();
        auto a=partial(rows);
        clock_t mid=clock();
        auto b=offsets(rows);
        clock_t end=clock();
        assert(a==b);
        printf("%lld %.8f %.8f",pairs,double(mid-t)/CLOCKS_PER_SEC,double(end-mid)/CLOCKS_PER_SEC);
        for(auto k:a) printf(" %lld",k);
        puts("");
        fflush(stdout);
    }
}
