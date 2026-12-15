// Follow-up 4. Every retained domain belongs to a different card.
#include "reach.cpp"
#include <ctime>

struct EditBound : Reach {
    Byte wire[64], clean[65][83], where[65][83];
    bool first[64];
    EditBound(const Byte *spec,const Byte *w):Reach(spec) {
        Wide seen=0;
        for(int i=0;i<64;++i) {
            wire[i]=w[i];
            first[i]=!(seen&bit(w[i]));
            seen|=bit(w[i]);
        }
        for(int j=0;j<n;++j) clean[0][j]=spec[2+j];
        for(int t=0;t<=64;++t) {
            if(t) for(int j=0;j<n;++j) clean[t][j]=clean[t-1][s[j]];
            for(int j=0;j<n;++j) where[t][clean[t][j]]=j;
        }
    }

    // Independent single-origin reachability from Follow-up 1. Count
    // slot coverage using a bit plane for each positive threshold.
    int planes(const Byte *text) const {
        Wide touched=0, layer[30][64];
        int high[30]{}, missing=0;
        for(int t=0;t<64;++t) {
            int c=text[t];
            if (first[t]) {
                Wide d=rotating(text,t,wire[t],touched);
                int k=0;
                for(; k<high[c] && d; ++k) {
                    Wide overlap=d&layer[c][k];
                    layer[c][k]|=d;
                    d=overlap;
                }
                if (d) layer[c][high[c]++]=d;
                else ++missing;
            }
            touched|=pair[t][c];
        }
        return missing;
    }

    // Name each slot by the glyph it would contain in the no-exchange
    // deck. Gather never changes those names on card paths. At each
    // optional exchange, merge possible occupants at its two names,
    // updating the transpose of the relation just for the new entries.
    int matrix(const Byte *text) const {
        Wide occupants[83], possible[83], seen=0;
        Byte tally[30][83]{}, best[30]{};
        for(int j=0;j<n;++j) occupants[j]=possible[j]=bit(j);
        int reads=0;
        for(int t=0;t<64;++t) {
            int c=text[t], card=wire[t];
            if (!(seen&bit(card))) {
                seen|=bit(card);
                ++reads;
                for(Wide q=possible[card];q;q&=q-1) {
                    int r=where[t][low(q)];
                    best[c]=max(best[c],++tally[c][r]);
                }
            }
            int u=clean[t+1][x[c]], v=clean[t+1][y[c]];
            Wide left=occupants[u],right=occupants[v];
            for(Wide q=left&~right;q;q&=q-1) possible[low(q)]|=bit(v);
            for(Wide q=right&~left;q;q&=q-1) possible[low(q)]|=bit(u);
            occupants[u]=occupants[v]=left|right;
        }
        for(int i=0;i<a;++i) reads-=best[i];
        return reads;
    }
};

extern "C" int edits(const Byte *spec,const Byte *wire,const Byte *text,
                    const int *offsets,int count,int e,Byte *out,double budget) {
    auto before=clock();
    EditBound b(spec,wire);
    for(int i=0;i<count;++i) {
        if(i%8192==0 && double(clock()-before)/CLOCKS_PER_SEC>=budget) return i;
        const Byte *x=text+offsets[i];
        out[i]=e?b.matrix(x):b.planes(x);
    }
    return count;
}
