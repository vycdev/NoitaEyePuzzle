#define LIBRARY_ONLY
#include "shared.cpp"
using Byte=unsigned char;

extern "C" int checkDraw(const Byte* deck, const Byte* lines, int n, int t,
                         int keep,int size,int spread, int a,int b,float l,float h,
                         float u) {
    Query q;
    q.deck.assign(deck,deck+83);
    q.keep=keep;
    for(int x=0;x<size;x++) q.origins.push_back(spread?83*x/size:x);
    for(int m=0;m<n;m++) {
        q.lines.emplace_back(lines,lines+t+2);
        lines+=t+2;
    }
    Box box{a,b,l,h};
    if(u>=0) {
        for(auto& row:q.lines) {
            bool found=false;
            for(auto [x,y]:backward(q,row,t,box)) if(x<=u && u<=y) found=true;
            if(!found) return -1;
        }
    }
    return screen(q,t,box)+2*conflict(q,t,box);
}
