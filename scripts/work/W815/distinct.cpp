#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <vector>
#include <unordered_set>
using namespace std;

using Mask=uint64_t;
struct Site {int p,c; Mask opts;};

static Mask options(const unsigned char* r,int n,int p) {
    int pos[83]={},lo=0,hi=n-1,repeats=0;
    Mask repeated=0;
    for(int j=0;j<n;j++) {
        int& i=pos[r[j]];
        if(i){
            if(++repeats>3) return 0;
            lo=max(lo,i-1); hi=min(hi,j);
            repeated|=(Mask(1)<<j)|(Mask(1)<<(i-1));
        }
        i=j+1;
    }
    if(!repeats) return Mask(1)<<(n+p); // private no-cut option
    if(lo>hi) return 0;
    Mask span=(Mask(2)<<hi)-(Mask(1)<<lo);
    return repeats<3?span:span&repeated;
}

static bool hall(Mask a,Mask b,Mask c,Mask d) {
    auto bits=[](Mask m){return __builtin_popcountll(m);};
    if(bits(a|b|c|d)<4) return false;
    if((a==b||a==c||a==d) && bits(a)==1) return false;
    if((b==c||b==d)&&bits(b)==1) return false;
    if(c==d && bits(c)==1) return false;
    return bits(a|b|c)>=3 && bits(b|c|d)>=3 && bits(a|b|d)>=3 && bits(a|c|d)>=3;
}

extern "C" int distinct(const unsigned char* in,const int* lengths,int n,int* out,int* witness,Mask* masks){
    assert(n==35 || n==39);
    vector<Site> v[9];
    for(int p=0;p<9;p++){
        for(int i=50;i+n<=lengths[p];i++){
            Mask m=options(in+i,n,p);
            *masks++=m;
            if(m) {v[p].push_back({p,i,m});out[0]++;}
        }
        in+=lengths[p];
    }
    int eligible=0;
    for(int p=0;p<6;p++) for(int q=p+1;q<7;q++)
    for(int r=q+1;r<8;r++) for(int s=r+1;s<9;s++) {
        if(v[p].empty()||v[q].empty()||v[r].empty()||v[s].empty()) continue;
        unordered_set<int> align;
        for(auto a:v[p]) for(auto b:v[q]) if(a.c!=b.c)
        for(auto c:v[r]) if(c.c!=b.c && c.c!=a.c)
        for(auto d:v[s]) if(d.c!=a.c && d.c!=b.c && d.c!=c.c) {
            eligible++;
            if(!hall(a.opts,b.opts,c.opts,d.opts)) continue;
            if(!out[1]++){
                for(auto site:{a,b,c,d}) {*witness++=site.p; *witness++=site.c;}
            }
            align.insert(((b.c-a.c+64)*128+c.c-a.c+64)*128+d.c-a.c+64);
        }
        out[2]+=align.size();
    }
    return eligible;
}
