// Literal gap filter. Use only locations of spaces and the glyphs at those locations.
#include <cstdint>
#include <algorithm>
#include <cassert>
#include <array>
#include <vector>
#include <ctime>
using U=unsigned char;
using namespace std;
struct Filter {
    int a,lo,hi,stride;
    const U *wire,*s,*q;
    U pos[83], back[83], scatter[83], trans[1025][83];
    int path[64];
    uint64_t *stats;
    double end;
    struct Timeout{};
    bool search(const U *p,int t,int count,int slot) {
        if(((++stats[0])&65535)==0 && double(clock())/CLOCKS_PER_SEC>end) throw Timeout{};
        int j=t;
        while(j<64 && p[j]!=a-1) ++j;
        if(j==64) return true;
        int r=pos[wire[j]];
        for(int k=0;k<count;k++) r=trans[path[k]][r];
        int l=(j-t)*lo,h=(j-t)*hi;
        for(int step=l;step<=h;step+=stride){
            int next=trans[512+step][r];
            if(slot<0 || next==slot){
                path[count]=512+step;
                if(search(p,j+1,count+1,next)) return true;
            }
        }
        return false;
    }
};
extern "C" int spaces(const U *book,const int *starts,int size,int a,const U *wire,
                      const U *deck,const U *s,const U *q,int low,int high,int stride,
                      U *out,uint64_t *stats,double left) {
    Filter f{};
    f.end=double(clock())/CLOCKS_PER_SEC+left;
    f.a=a; f.lo=low; f.hi=high; f.stride=stride; f.wire=wire; f.stats=stats;
    assert(low>=-8 && high<=8 && low<=high && stride>0);
    for(int j=0;j<83;++j){
        f.pos[deck[j]]=j;
        f.back[s[j]]=j;
        f.scatter[q[j]]=j;
    }
    for(int r=0;r<83;r++){
        int x=r,y=r;
        for(int k=0;k<=512;k++){
            f.trans[512+k][r]=f.scatter[x];
            f.trans[512-k][r]=f.scatter[y];
            x=f.back[x]; y=s[y];
        }
    }
    try {
        for(int j=0;j<size;++j)
            out[j]=f.search(book+starts[j],0,0,-1);
    } catch (Filter::Timeout &) {return 1;}
    return 0;
}
