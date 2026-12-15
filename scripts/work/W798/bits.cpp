// Practice only. Conditional feasibility for one specified switch.
// Use the original engines unchanged, pre-binding the tested letter.
// A required-on bit also needs its landing excluded before any other read.
#include "search.cpp"
#include "reach.cpp"

extern "C" bool possible(const Byte *spec, const Byte *left, const Byte *right,
                         int u, int v, int engine, int c, int on) {
    Problem p(spec);
    Job j{p,{left,right},{u,v}};
    unsigned flag=1u<<c;
    if(!on) {
        if (engine) {
            Inverse::State st;
            st.no=flag;
            return Inverse(j).walk(0,0,0,st);
        }
        Forward::Table t;
        t.bound=flag;
        return Forward(j).start(0,t);
    }
    // Any feasible reader must be reachable on its first appearance.
    int h=0;
    while (h<2 && !memchr(j.text[h],c,j.len[h])) ++h;
    assert(h<2);
    int t=find(j.text[h],j.text[h]+j.len[h],c)-j.text[h];
    Reach reach(spec);
    Wide allowed=engine ? reach.paths(j.text[h],t,p.w[h][t]) :
                          reach.rotating(j.text[h],t,p.w[h][t],~Wide(0));
    for (int r=0;r<p.n;++r) if ((allowed&bit(r)) && p.s[r]!=r) {
        int land=p.exchange(c,p.dest[r]);
        if (land==r) continue;
        if (engine) {
            Inverse::State st;
            st.who[r]=c;
            st.read[c]=r;
            st.yes=flag;
            if (Inverse(j).walk(0,0,0,st)) return true;
        } else {
            Forward::Table table;
            table.slot[c]=r;
            table.bound=table.on=flag;
            table.readers=bit(r);
            table.forbidden=bit(land);
            if (Forward(j).start(0,table)) return true;
        }
    }
    return false;
}
