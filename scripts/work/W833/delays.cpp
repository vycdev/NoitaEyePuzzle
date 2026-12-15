// Follow-up 4: a row can point to any earlier adjacent pair. Compare
// all active coefficients in the two charts, not just survivor totals.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <vector>
using namespace std;
using Data=vector<vector<int>>;
using Mask=uint64_t;
struct Test {
    bool early=false;
    vector<unsigned char> accepted;
    bool operator==(const Test& t) const {
        return early==t.early && accepted==t.accepted;
    }
};
using Report=vector<Test>;

inline int size41(Mask m){return __builtin_popcountll(m);}
inline Mask bit(int x){return Mask(1)<<(x%41);}

// A: chronological panel boundaries. t+1 < d is prehistory.
// There is one crossing pair when d is odd. Group the suffix by
// current start clock, and cap support checks at multiples of 16.
Report first(const Data& zs,int horizon){
    Report out(42*horizon);
    vector<int> current,prev,other,base;
    for(int i=0;i<42;i++){
        Mask before=0;
        for(int d=2;d<=horizon;d++){
            if(d%2==0){
                for(auto &z:zs) if(int(z.size())>=d)
                    before|=bit(i==41?z[d-1]:z[d-2]+i*z[d-1]);
            }
            if(size41(before)>37) break;
            auto &t=out[i*horizon+d-1];
            t.early=true;
            current.clear(); prev.clear(); other.clear();
            for(int j=d+(d&1);j<horizon;j+=2){
                for(auto &z:zs) if(j+1<int(z.size())){
                    current.push_back(i==41?z[j+1]:z[j]+i*z[j+1]);
                    prev.push_back(z[j-d]);
                    other.push_back(z[j+1-d]);
                }
            }
            int n=int(prev.size());
            base.resize(n);
            t.accepted.resize(1681);
            for(int a=0;a<41;a++){
                for(int l=0;l<n;l++) base[l]=current[l]+a*prev[l];
                for(int b=0;b<41;b++){
                    Mask seen=0;
                    int l=0;
                    for(;l+15<n;l+=16){
                        for(int k=0;k<16;k++) seen|=bit(base[l+k]+b*other[l+k]);
                        if(size41(seen)>37) break;
                    }
                    if(l+15<n) continue;
                    for(;l<n;l++) seen|=bit(base[l]+b*other[l]);
                    t.accepted[a*41+b]=size41(seen)<=37;
                }
            }
        }
    }
    return out;
}

// B: backwards from the last complete pair of each panel, decide
// availability by the two actual lagged indices. Normalize on the second
// current coefficient. Precompute contributions of the delayed first rank.
Report second(const Data& zs,int horizon){
    Report out(42*horizon);
    Mask lut[123];
    for(int i=0;i<123;i++) lut[i]=bit(i);
    vector<unsigned char> x,y,v,w,term,orig,base;
    array<Mask,42> prefix{};
    for(int d=2;d<=horizon;d++){
        prefix.fill(0);
        x.clear(); y.clear(); v.clear(); w.clear();
        for(auto &z:zs){
            for(int j=(z.size()/2)*2-1;j>=1;j-=2){
                if(j-d<0){
                    for(int i=0;i<41;i++) prefix[i]|=bit(i*z[j-1]+z[j]);
                    prefix[41]|=bit(z[j-1]);
                }else if(j-1-d>=0){
                    x.push_back(z[j-1]%41); y.push_back(z[j]%41);
                    v.push_back(z[j-d-1]%41); w.push_back(z[j-d]%41);
                }
            }
        }
        int n=x.size();
        term.resize(41*n);
        base.resize(n); orig.resize(n);
        for(int a=0;a<41;a++) for(int k=0;k<n;k++) term[a*n+k]=v[k]*a%41;
        for(int p=0;p<42;p++){
            if(size41(prefix[p])>=38) continue;
            int k=1;
            if(p>0 && p<41) while(p*k%41!=1) ++k;
            int line=p==41?0:(p==0?41:k);
            Test &r=out[line*horizon+d-1];
            r.early=true; r.accepted.resize(1681);
            for(int j=0;j<n;j++) orig[j]=p==41?x[j]:(x[j]*p+y[j])%41;
            for(int b=0;b<41;b++){
                for(int j=0;j<n;j++) base[j]=orig[j]+(w[j]*b)%41;
                for(int a=0;a<41;a++){
                    Mask m=0;
                    for(int j=0;j<n;j++){
                        m|=lut[base[j]+term[a*n+j]];
                        if((j&31)==31 && size41(m)>=38) break;
                    }
                    r.accepted[(a*k%41)*41+b*k%41]=size41(m)<38;
                }
            }
        }
    }
    return out;
}

int main(){
    int n;
    while(scanf("%d",&n)==1){
        Data zs(n);
        int h=0;
        for(auto &z:zs){
            int k;
            if(scanf("%d",&k)!=1) return 1;
            z.resize(k);
            for(auto &x:z) if(scanf("%d",&x)!=1 || x<0 || x>=82) return 2;
            h=max(h,k-k%2);
        }
        clock_t t=clock();
        auto a=first(zs,h);
        clock_t mid=clock();
        auto b=second(zs,h);
        clock_t end=clock();
        assert(a==b);
        printf("%.8f %.8f",double(mid-t)/CLOCKS_PER_SEC,double(end-mid)/CLOCKS_PER_SEC);
        for(int d=2;d<=h;d++){
            int passed=0,full=0;
            for(int i=0;i<42;i++){
                auto &r=a[i*h+d-1];
                passed+=r.early;
                full+=count(r.accepted.begin(),r.accepted.end(),1);
            }
            printf(" %d %d",passed,full);
        }
        puts("");
    }
}
