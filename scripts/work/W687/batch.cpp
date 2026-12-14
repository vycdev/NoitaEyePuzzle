#include <algorithm>
#include <numeric>
#include <cstdint>
using byte=uint8_t;
struct Turns {
    byte pos[82][32][83];
    Turns() {
        for(int d=1;d<83;d++) {
            byte order[83];
            std::iota(order,order+83,0);
            for (int t=0;t<32;t++) {
                for (int j=0;j<83;j++) pos[d-1][t][order[j]]=j;
                std::rotate(order,order+d,order+83);
            }
        }
    }
};

extern "C" void batch(const byte *obs,const int *stop,int clocks,
                      const byte *decks,int rows,int *out) {
    static const Turns lists;
    for(int r=0;r<rows;r++) {
        byte lookup[83];
        for(int i=0;i<83;i++) lookup[decks[83*r+i]]=i;
        int best=0;
        for(auto &positions:lists.pos) {
            byte count[83]={};
            int k=0;
            for(int t=0;t<clocks;t++)
                while(k<stop[t]) ++count[positions[t][lookup[obs[k++]]]];
            // Counting sort with equal frequencies kept as a group.
            byte multiplicity[180]={};
            int top=0;
            for(int n:count) {++multiplicity[n];top=std::max(top,n);}
            int left=27,mass=0;
            for(int n=top;n>0 && left;n--) {
                int take=std::min<int>(left,multiplicity[n]);
                left-=take;
                mass+=take*n;
            }
            best=std::max(best,mass);
        }
        out[r]=best;
    }
}
