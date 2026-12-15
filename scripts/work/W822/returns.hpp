#pragma once
#include "model.hpp"

using Window=array<U,8>;
using Matches=array<uint32_t,4>;
struct Item {
    Window x;
    int start;
    bool operator<(const Item &b) const {return x<b.x;}
};
struct Book {
    Text text;
    vector<Item> sorted;
    vector<int> first;
    explicit Book(Text t):text(std::move(t)) {
        for(int start=0;start+64<=(int)text.size();start++) {
            Item sample;
            sample.start=start;
            copy_n(text.begin()+start+20,8,sample.x.begin());
            sorted.push_back(sample);
        }
        sort(sorted.begin(),sorted.end());
        for(int i=0;i<(int)sorted.size();i++)
            if(!i || sorted[i-1].x!=sorted[i].x) first.push_back(i);
        first.push_back(sorted.size());
    }
};
struct Hits {
    array<I,4> count{};
    I contexts=0;
    int nonempty=0;
    void print() const {for(I n:count) cout<<" "<<n;cout<<" "<<contexts<<" "<<nonempty;}
};

// A: after changing the first letter, a common suffix can only relabel
// positions, independently of the cards. Pull each later read back to
// the post-edit list, then intersect matching alternate-letter bit sets.
struct Pull {
    State action[30];
    unsigned eq[30][83]{};
    const Text &slots;
    Pull(const Table &table,int rev,Bits word,const Text &s):slots(s) {
        for(int i=0;i<(int)s.size();i++) {
            int r=s[i];
            auto &q=table[rev?82-r:r-1];
            auto &op=action[i];
            op.v[0]=r;
            for(int j=1;j<=82;j++) {
                int a=j,b=q[j-1]+1;
                if(word(r)) swap(a,b);
                op.v[a]=(b==r?0:b);
            }
        }
        for(int i=0;i<(int)s.size();i++) for(int j=0;j<(int)s.size();j++) if(i!=j)
            for(int k=0;k<83;k++) if(action[i].v[k]==action[j].v[k]) eq[i][k]|=1u<<j;
    }
    Matches test(const Window &p) const {
        unsigned y[7];
        for(int i=1;i<=7;i++) {
            int r=slots[p[i]];
            for(int j=i-1;j>0;j--) r=action[p[j]].v[r];
            y[i-1]=eq[p[0]][r];
        }
        unsigned mid=y[3],seen=0;
        Matches result{};
        for(int k=0;k<4;k++) {
            unsigned mask=y[k]&y[k+1]&y[k+2]&y[k+3]&mid;
            result[k]=mask&~seen;
            seen|=mask;
        }
        return result;
    }
};

// B: scatter each identity card after the edit, comparing its destinations.
// Then walk a physical ordinal list forward for the common suffix. The first
// four real reads are shared across adjacent windows with the same prefix.
// Precompute the last three reads by spelling triples on a fresh identity.
struct Push {
    unsigned eq[83][30]{};
    State move[30],identity;
    struct Triple {U x,y,z;};
    Triple suffix[30][30][30];
    const Text &slots;
    Push(const Table &table,int rev,Bits word,const Text &s):slots(s) {
        for(int i=0;i<83;i++) identity.v[i]=i;
        State where[30];
        int n=s.size();
        for(int i=0;i<n;i++) {
            int r=s[i];
            int k=r-1;
            const auto &q=table[rev?81-k:k];
            int bit=word.word>>(k%word.length)&1;
            for(int old=0;old<=82;old++) {
                int t=old==r?0:old==0?r:old;
                int dest=!t?0:bit?q[t-1]+1:1+(find(q.begin(),q.end(),t-1)-q.begin());
                where[i].v[old]=dest;
                move[i].v[dest]=old;
            }
        }
        for(int old=0;old<83;old++) {
            unsigned group[83]{};
            for(int i=0;i<n;i++) group[where[i].v[old]]|=1u<<i;
            for(int i=0;i<n;i++) {
                int dest=where[i].v[old];
                eq[dest][i]=group[dest]^(1u<<i);
            }
        }
        for(int a=0;a<n;a++) for(int b=0;b<n;b++) {
            State d;
            index_list(d,move[a],move[b]);
            for(int c=0;c<n;c++)
                suffix[a][b][c]={s[a],move[a].v[s[b]],d.v[s[c]]};
        }
    }

    struct Prefix {
        State after;
        unsigned common,first,second,third;
        int original;
    };
    Prefix prefix(const Window &x) const {
        Prefix p{};
        p.original=x[0];
        State d=identity;
        unsigned mask[4];
        for(int t=1;t<=4;t++) {
            int i=x[t];
            mask[t-1]=eq[d.v[slots[i]]][x[0]];
            State z;
            index_list(z,d,move[i]);
            d=z;
        }
        p.after=d;
        // Every possible run of four among positions 1..7 includes 4.
        p.common=mask[3];
        p.third=p.common&mask[2];
        p.second=p.third&mask[1];
        p.first=p.second&mask[0];
        return p;
    }
    Matches finish(const Window &x,const Prefix &p) const {
        if(!p.common) return {};
        auto tail=suffix[x[5]][x[6]][x[7]];
        int r=p.original;
        unsigned u=eq[p.after.v[tail.x]][r]&p.common;
        unsigned v=eq[p.after.v[tail.y]][r]&u;
        unsigned w=eq[p.after.v[tail.z]][r]&v;
        return {p.first,u&p.second&~p.first,v&p.third&~p.second,w&~p.third};
    }
};
