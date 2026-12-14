// Independent replay by indexing equal 25-cell patterns. No diagonal traversal.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <vector>

using B = uint8_t;
struct Start {
    std::array<B,25> pattern;
    int p,a;
};
extern "C" int seeds(const B *flat,const int *size,int *out,int cap) {
    std::vector<Start> starts;
    const B *row[9];
    for(int p=0;p<9;p++) {
        row[p]=flat;
        for(int i=0;i+25<=size[p];i++){
            Start s;
            s.p=p;
            s.a=i;
            int k=0;
            B seen[83]={};
            for(int j=0;j<25;j++) {
                int g=flat[i+j];
                if(!seen[g]) seen[g]=++k;
                s.pattern[j]=seen[g];
            }
            starts.push_back(s);
        }
        flat+=size[p];
    }
    std::sort(starts.begin(),starts.end(),[](const Start& a,const Start& b){
        return a.pattern<b.pattern;
    });
    int total=0;
    for(size_t i=0;i<starts.size();i++) for(size_t j=i+1;j<starts.size();j++) {
        if(starts[i].pattern!=starts[j].pattern) break;
        int p=starts[i].p, q=starts[j].p, a=starts[i].a, b=starts[j].a;
        if(p==q || a==b) continue;
        if(p>q) {std::swap(p,q); std::swap(a,b);}
        const B *x=row[p]+a,*y=row[q]+b;
        B f[83]={}, g[83]={};
        auto ok=[&](int t) {
            return (!f[x[t]] || f[x[t]]==1+y[t]) && (!g[y[t]] || g[y[t]]==1+x[t]);
        };
        int n=0,repeat=0,different=0;
        while(a+n<size[p] && b+n<size[q] && ok(n)){
            different+=x[n]!=y[n];
            repeat+=f[x[n]]!=0;
            f[x[n]]=1+y[n];
            g[y[n]]=1+x[n];
            n++;
        }
        assert(n>=25);
        if(repeat<3 || !different || (a && b && ok(-1))) continue;
        assert(total<cap);
        for(int v:{p,a+1,q,b+1,n,repeat}) *out++=v;
        total++;
    }
    return total;
}
