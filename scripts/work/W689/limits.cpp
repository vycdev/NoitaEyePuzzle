#define TEST_TIGHT
#include "tight.cpp"
using Byte=unsigned char;

extern "C" int checkExact(const Byte* deck, const Byte* lines, int n, int t,
                         int keep,int size,int spread, int a,int b,float l,float h,
                         float u) {
    Query q;
    q.deck.assign(deck,deck+83);
    q.keep=keep;
    for(int x=0;x<size;x++) q.origins.push_back(spread?83*x/size:x);
    vector<exact::Physical> cells;
    for(int m=0;m<n;m++) {
        q.lines.emplace_back(lines,lines+t+2);
        lines+=t+2;
        cells.emplace_back(q,m,t);
    }
    Box box{a,b,l,h};
    if(u>=0) {
        for(auto& cell:cells) {
            bool found=false;
            for(auto [x,y]:cell.choices(box))
                if(x<=exact::code(u) && exact::code(u)<=y) found=true;
            if(!found) return -1;
        }
    }
    return exact::contradiction(cells,box)?3:0;
}

extern "C" int cutoff(const float* w,int n) {
    return exact::limit(w,n);
}
