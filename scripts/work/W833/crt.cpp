// Route A. Normalize over the two fields, then scan current + preceding pairs.
// Protocol: one count, then n records x y u v. Output bytes of directions,
// followed by 3 unsigned short indices per row (one-based, zero means fits).
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <vector>
using namespace std;
using Pair = array<int,2>;
using Hit = array<uint16_t,3>;
static vector<Pair> lines(int p) {
    vector<Pair> r{{0,1}};
    for(int q=0;q<p;q++) r.push_back({1,q});
    return r;
}
int main() {
    vector<Pair> dirs;
    for(auto low:lines(2)) for(auto high:lines(41)){
        Pair d{};
        for(int t=0;t<2;t++) d[t]=(41*low[t]+42*high[t])%82;
        dirs.push_back(d);
        putchar(d[0]); putchar(d[1]);
    }
    assert(dirs.size()==126);
    int n;
    while(scanf("%d",&n)==1) {
        assert(0<n && n<65535);
        vector<array<int,4>> events(n);
        for(auto& e:events) for(auto& x:e) {
            if(scanf("%d",&x)!=1 || x<0 || x>=82) return 1;
        }
        array<int,82> seen{};
        int serial=0;
        vector<int> first(n), base(n);
        for(auto d:dirs){
            for(int i=0;i<n;i++)
                first[i]=d[0]*events[i][0]+d[1]*events[i][1];
            vector<Hit> out(82*82);
            for(int a=0;a<82;a++){
                for(int i=0;i<n;i++) base[i]=first[i]+a*events[i][2];
                for(int b=0;b<82;b++){
                    int k=0;
                    ++serial;
                    auto &h=out[82*a+b];
                    for(int i=0;i<n;i++){
                        int x=(base[i]+b*events[i][3])%82;
                        if(seen[x]==serial) continue;
                        seen[x]=serial;
                        ++k;
                        if(k==28) h[0]=i+1;
                        if(k==31) h[1]=i+1;
                        if(k==38){h[2]=i+1; break;}
                    }
                }
            }
            if(fwrite(out.data(),sizeof(Hit),out.size(),stdout)!=out.size()) return 2;
        }
        fflush(stdout);
    }
}
