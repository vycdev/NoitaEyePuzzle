// Simultaneous prefix scores. Never return the d or the sites.
#include <cstdint>
#include <algorithm>
#include <numeric>
#include <functional>
using byte = uint8_t;
using word = uint16_t;

// At height k, exactly min(27, #counts >= k) cells are covered.
// Adding to one bin adds one cell exactly while that level is unsaturated.
extern "C" void levels(const byte *obs, const int *stop, int width,
                       const byte *decks, int rows, word *output) {
    byte shift[83][136];
    for (int d=1;d<83;d++)
        for(int t=0;t<width;t++) shift[d][t]=(-d*t+136*83)%83;
    for(int r=0;r<rows;r++) {
        byte pos[83];
        for(int i=0;i<83;i++) pos[decks[83*r+i]]=i;
        byte slots[1027];
        for(int i=0;i<stop[width-1];i++) slots[i]=pos[obs[i]];
        for(int d=1;d<83;d++) {
            word freq[83]={};
            byte height[1028]={};
            int mass=0,k=0;
            for(int t=0;t<width;t++) {
                int add=shift[d][t];
                for(;k<stop[t];k++) {
                    int bin=slots[k]+add;
                    bin-=83*(bin>=83);
                    mass += (height[++freq[bin]]++ < 27);
                }
                output[t]=std::max(output[t],word(mass));
            }
        }
        output+=width;
    }
}

// Second route for full packets. Physically move a list of cards and
// recompute each prefix from scratch by sorting the whole count vector.
extern "C" void rotation(const byte *obs, const int *stop, int width,
                         const byte *decks, int rows, word *output) {
    for(int r=0;r<rows;r++) {
        for(int d=1;d<=82;d++) {
            byte deck[83];
            std::copy_n(decks+r*83,83,deck);
            int bins[83]={}, k=0;
            for(int t=0;t<width;t++) {
                if(t) std::rotate(deck,deck+d,deck+83);
                while(k<stop[t]) {
                    auto slot=std::find(deck,deck+83,obs[k++]);
                    if(slot==deck+83) {output[t]=65535;return;}
                    ++bins[slot-deck];
                }
                int tmp[83];
                std::copy_n(bins,83,tmp);
                std::sort(tmp,tmp+83);
                int score=std::accumulate(tmp+56,tmp+83,0);
                output[t]=std::max(output[t],word(score));
            }
        }
        output+=width;
    }
}
