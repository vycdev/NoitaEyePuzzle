// Necessary test for independently switchable visits. A slot in a domain
// means there exists one path for this particular emitted card.
#include "banks.hpp"
#include <cstring>
using namespace std;

struct Reach {
    int n, a;
    const Byte *s,*x,*y;
    Byte init[83], back[83], undo[65][83], step[65][83];
    Wide pair[64][30], projected[64][83];
    Reach(const Byte *b) : n(b[0]),a(b[1]),s(b+2+n),x(s+n),y(x+a) {
        for (int j=0; j<n; ++j) {
            init[b[2+j]]=j;
            back[s[j]]=j;
            undo[0][j]=step[0][j]=j;
        }
        for (int t=0; t<64; ++t) {
            for (int j=0; j<n; ++j) {
                step[t+1][j]=s[step[t][j]];
                undo[t+1][j]=back[undo[t][j]];
                projected[t][j]=bit(undo[t][j]);
            }
            for (int c=0; c<a; ++c)
                pair[t][c]=bit(step[t+1][x[c]])|bit(step[t+1][y[c]]);
        }
    }

    static int low(Wide v) {
        return uint64_t(v) ? __builtin_ctzll(uint64_t(v)) : 64+__builtin_ctzll(uint64_t(v>>64));
    }
    // A reference slot is S^t(r_t). Without a swap it stays put.
    Wide rotating(const Byte *text, int t, int card, Wide touched) const {
        int start=init[card];
        Wide z=bit(start);
        if (!(z&touched)) return projected[t][start];
        for (int j=0; j<t; ++j) {
            Wide p=pair[j][text[j]];
            if (z&p) z|=p;
        }
        Wide d=0;
        for (; z; z&=z-1) d |= projected[t][low(z)];
        return d;
    }
    // Start from the card's literal position and perform each update.
    // The branch that skips every swap is always present. Track the
    // extra reachable positions in a short list, deduplicating each step.
    Wide paths(const Byte *text, int t, int card) const {
        Byte r[83];
        int size=1;
        r[0]=init[card];
        for (int j=0; j<t; ++j) {
            int c=text[j];
            bool left=false,right=false;
            for (int k=0; k<size; ++k) {
                r[k]=back[r[k]];
                left |= r[k]==x[c];
                right |= r[k]==y[c];
            }
            if (left!=right) r[size++]=left?y[c]:x[c];
        }
        Wide d=0;
        for (int k=0;k<size;++k) d|=bit(r[k]);
        return d;
    }

    template<bool second> int prefix(const Byte *text, const Byte *wire, int nread) const {
        Wide domain[30], taken=0, touched=0;
        unsigned bound=0;
        for (int t=0; t<nread; ++t) {
            int c=text[t];
            Wide set=second ? paths(text,t,wire[t]) : rotating(text,t,wire[t],touched);
            bool seen=bound & (1u<<c);
            Wide old=seen?domain[c]:~Wide(0);
            Wide d=old&set;
            if (!d) return t;
            if (d!=old && !(d&(d-1))) {
                if (d&taken) return t;
                taken |= d;
            }
            domain[c]=d;
            bound |= 1u<<c;
            if (!second) touched|=pair[t][c];
        }
        return nread;
    }
};

extern "C" void reach(const Byte *spec, const Byte *book, int total, int nread,
                      const Byte *wire, int second, Byte *out) {
    Reach r(spec);
    for (int i=0;i<total;++i)
        out[i]=second?r.prefix<true>(book+i,wire,nread):r.prefix<false>(book+i,wire,nread);
}

extern "C" uint64_t reachable(const Byte *spec,const Byte *text,int t,int card) {
    Reach r(spec);
    assert(r.n<=64 && t<64);
    Wide q=r.rotating(text,t,card,~Wide(0));
    assert(q==r.paths(text,t,card));
    return q;
}
