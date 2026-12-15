// Inputs include a header at c0, then raw clocks c1..len. Valid starts c>=21.
#include <algorithm>
#include <cassert>
#include <cstdint>
using namespace std;
namespace {
int len[9], ct[9][160];
#include "../W780/overlap.hpp"
}

// Emit every qualified maximal interval as five integers, in diagonal order.
// Precompute the previous equal clock just once per panel. If the two backward
// distances disagree, the nearer previous occurrence forbids all starts at
// or before it. Identical distances impose no new restriction on a valid suffix.
extern "C" int scan(const unsigned char* input, const int* lengths,
                    int* out, int capacity, int audit) {
    int prev[9][160] = {};
    for(int p=0; p<9; ++p) {
        len[p]=lengths[p]-1;
        assert(len[p]<159);
        int last[83]={};
        for(int i=0; i<=len[p]; ++i) {
            ct[p][i]=*input++;
            if(i<21) continue;
            int x=ct[p][i];
            assert(x<83);
            prev[p][i]=last[x];
            last[x]=i;
        }
    }
    int total=0;
    for(int p=0;p<9;p++) for(int q=p+1;q<9;q++)
    for(int d=44-len[p];d<=len[q]-44;d++) {
        if(!d) continue;
        int a=max(21,21-d), end=min(len[p],len[q]-d);
        int group=0,last=0,peak=0;
        for(int i=a;i<=end+1;i++) {
            int stop=i;
            if(i<=end) {
                int x=prev[p][i], y=prev[q][i+d]-d;
                if(x==y) continue;
                // prev==0 is before either panel's first usable position,
                // even after shifting back a negative offset.
                stop=max(x,y)+1;
                if(stop<=a) continue;
            }
            if(i-a>=24) {
                int reps=0, lit=0;
                for(int j=a;j<i && reps<3;j++) reps+=prev[p][j]>=a;
                if(reps>=3) {
                    for(int j=a;j<i;j++) lit+=ct[p][j]==ct[q][j+d];
                    if(lit*4<=i-a) {
                        if(total==capacity) return -1;
                        *out++=p; *out++=q; *out++=d; *out++=a; *out++=i;
                        total++;
                        group=a<last ? group+1 : 1;
                        last=i;
                        peak=max(peak,group);
                    }
                }
            }
            a=stop;
        }
        if(audit) assert(excess(p,q,d)==max(0,peak-1));
    }
    return total;
}
