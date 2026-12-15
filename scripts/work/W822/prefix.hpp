#pragma once
#include "model.hpp"

// Slot lists. Entries of gather[r][bit] address the list AFTER the swap.
struct Lists {
    State gather[83][2];
    Lists(const Table &q,int rev,int n=83) {
        for(int r=1;r<n;r++) {
            const auto &row=q[rev?n-1-r:r-1];
            for(int j=1;j<n;j++) {
                int k=row[j-1]+1;
                gather[r][0].v[j]=k;
                gather[r][1].v[k]=j;
            }
        }
    }
    State move(State d,int r,int bit) const {
        swap(d.v[0],d.v[r]);
        State out;
        index_list(out,d,gather[r][bit]);
        return out;
    }
};
State aslist(const Deck &d) {
    State out;
    copy(d.begin(),d.end(),out.v);
    return out;
}
Literal literal_lists(const Lists &m,const Packet &p,int b,int frame,int panel,
                      Bits bits,const Text &slots,Text *prefix=nullptr) {
    State d=aslist(p.start(b,frame,panel));
    const auto &v=p.panels[panel];
    for(int t=frame;t<(int)v.size();t++) {
        int r=find(d.v,d.v+p.n,v[t])-d.v;
        assert(r<p.n);
        auto it=find(slots.begin(),slots.end(),r);
        if(it==slots.end()) return {U(t-frame),U(r)};
        if(prefix) prefix->push_back(it-slots.begin());
        d=m.move(d,r,bits(r));
    }
    return {U(v.size()-frame),255};
}

// Edges in order of first encounter. The whole prefix tree, not just
// the current root-to-leaf path, shares direction assignments and slots.
struct Tree {
    struct Edge { int parent,when; U glyph; };
    vector<Edge> edges{{-1,0,0}};
    vector<State> after;
    int size;
    Tree(const Packet &p,int frame) {
        vector<array<int,83>> children(1);
        int t=0;
        for(auto &v:p.panels) {
            int parent=0;
            assert(frame!=3 || v[2]==p.panels.front()[2]);
            for(int j=frame;j<(int)v.size();j++) {
                ++t;
                U c=v[j];
                if(!children[parent][c]) {
                    children[parent][c]=edges.size();
                    edges.push_back({parent,t,c});
                    children.emplace_back();
                }
                parent=children[parent][c];
            }
        }
        size=edges.size();
        after.resize(size);
    }
};
struct Search {
    const Lists &m;
    Tree &tree;
    int width;
    U seen[83]{},residue[83]{};
    Result *results=nullptr;
    Word full=0;
    I visits=0,splits=0,leaves=0,finished=0;

    void fill(Word assigned,Word word,Result z) {
        Word unused=full & ~assigned;
        ++leaves;
        for(Word bits=unused;;bits=(bits-1)&unused) {
            results[(word|bits)&full]=z;
            ++finished;
            if(!bits) return;
        }
    }
    void visit(int i,int used,Word assigned,Word word,Result z) {
        ++visits;
        auto edge=tree.edges[i];
        const State &d=tree.after[edge.parent];
        int r=(const U*)memchr(d.v,edge.glyph,83)-d.v;
        bool fresh=!seen[r];
        used+=fresh;
        if(!z.over27 && (!r || used>27)) z.over27=edge.when;
        if(!z.over30 && (!r || used>30)) z.over30=edge.when;
        if(!r || used>width) {
            z.end=edge.when;
            z.slot=r;
            return fill(assigned,word,z);
        }
        if(i+1==tree.size) return fill(assigned,word,z);
        seen[r]=1;
        Word bit=1u<<residue[r];
        if(!(assigned&bit)) {
            ++splits;
            tree.after[i]=m.move(d,r,0);
            visit(i+1,used,assigned|bit,word,z);
            tree.after[i]=m.move(d,r,1);
            visit(i+1,used,assigned|bit,word|bit,z);
        } else {
            tree.after[i]=m.move(d,r,(word&bit)!=0);
            visit(i+1,used,assigned,word,z);
        }
        if(fresh) seen[r]=0;
    }
    void run(const Deck &d,int L,Result *out,const Bits *fixed=nullptr) {
        tree.after[0]=aslist(d);
        for(int r=1;r<83;r++) residue[r]=(r-1)%L;
        results=out;
        full=(1u<<L)-1;
        I start=finished;
        if(fixed) {
            // Single supplied long word. Keep output index zero.
            full=0;
            visit(1,0,~0u,fixed->word,{});
        } else visit(1,0,0,0,{});
        assert(finished-start==I(full)+1);
    }
};
