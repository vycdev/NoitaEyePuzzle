#define LIBRARY_ONLY
#include "proof.cpp"
using Byte=unsigned char;

extern "C" int checkBox(const Byte* deck, const Byte* past, int length, int prev,
                        int target, int state, bool keep, int a, int b, float kl, float kh,
                        Byte* enclosed) {
    Trial t;
    t.deck.assign(deck,deck+83);
    t.keep=keep;
    Event e{state,prev,target,Cards(past,past+length)};
    auto x=enclose(t,e,{a,b,kl,kh});
    auto y=propose(t,e,{a,b,kl,kh});
    for(int r=0;r<83;r++)
        enclosed[r]=((x>>r)&1)+2*((y>>r)&1);
    return bits(x);
}
