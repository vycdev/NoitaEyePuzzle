#pragma once
#include "fast.hpp"
#include <set>
#include <limits>

// Periodic feasibility for one traversal direction of the swap log.
// All 82 readable slots, 4484 turns. Bit zero denotes time zero.
using Word=uint64_t;
using Mask=vector<Word>;
using Blocks=array<Mask,83>;
constexpr int turns=4484, ticks=turns*82, words=(ticks+63)/64, tail=ticks%64;
constexpr Word endmask=(Word(1)<<tail)-1;
constexpr Word ones=~Word(0);
using Interval=pair<int,int>; // inclusive

Wire coordinates(const Record& rec,const Wire& w,int f,int h,bool verify){
    Wire out;
    Perm d=rec.deck;
    if(h) swap(d[0],*find(d.v,d.v+83,w[f-1]));
    if(!verify){
        Perm pos=inverse(d);
        int prev=d[0];
        for(int i=f;i<int(w.size());i++){
            int c=w[i];
            out.push_back(pos[c]);
            swap(pos[prev],pos[c]);
            prev=c;
        }
    }else{
        for(int i=f;i<int(w.size());i++){
            int r=find(d.v,d.v+83,w[i])-d.v;
            out.push_back(r);
            swap(d[0],d[r]);
        }
    }
    return out;
}

// At each time at most two coordinates change membership of a slot block.
// Fill whole runs rather than extending a bitset by one bit at a time.
void range(Mask& m,int l,int r){
    if(l>=r) return;
    Word a=ones<<(l%64),b=ones>>(63-(r-1)%64);
    int i=l/64,j=(r-1)/64;
    if(i==j){m[i]|=a&b;return;}
    m[i]|=a;
    fill(m.begin()+i+1,m.begin()+j,ones);
    m[j]|=b;
}
struct Phase {
    const Record& rec;
    int dir;
    vector<pair<int,int>> changes;
    Phase(const Record& input,int dr):rec(input),dir(dr){
        Perm d=identity();
        for(int t=0;t<ticks;t++){
            int k=dir==1?t%82:81-t%82, a=82-k,b=rec.j[k];
            changes.emplace_back(d[a],d[b]);
            if(b) swap(d[a],d[b]);
            if(t%82==81){
                bool same=equal(d.v,d.v+83,identity().v);
                assert(same==(t+1==ticks));
            }
        }
    }
    Blocks membership(int lo,int width,int stride=1){
        Blocks blocks;
        for(auto& m:blocks) m.resize(words+2);
        array<int,83> from;
        from.fill(-1);
        for(int i=0;i<width;i++) from[1+(lo-1+i*stride)%82]=0;
        Wire switches;
        for(int i=0;i<82;i++){
            int k=dir>0?i:81-i;
            int x=82-k,y=rec.j[k];
            if(y && ((from[x]>=0)!=(from[y]>=0))) switches.push_back(i);
        }
        for(int base=0;base<ticks;base+=82) for(int i:switches){
            auto [x,y]=changes[base+i];
            if(from[x]<0) swap(x,y);
            assert(from[x]>=0 && from[y]<0);
            range(blocks[x],from[x],base+i+1);
            from[x]=-1;
            from[y]=base+i+1;
        }
        for(int i=1;i<=82;i++) if(from[i]>=0) range(blocks[i],from[i],ticks);
        return blocks;
    }
};

// For each earlier query, some next time between 0 and 82 ahead (inclusive)
// must pass. Within the current word the last set bit covers its entire
// prefix. The nearest later bit supplies a suffix. Include two cyclic words.
bool reduce(Mask& a,const Mask& good){
    a[words-1]=(a[words-1]&endmask)|(a[0]<<tail);
    a[words]=(a[0]>>(64-tail))|(a[1]<<tail);
    a[words+1]=(a[1]>>(64-tail))|(a[2]<<tail);
    Word any=0;
    for(int j=0;j<words;j++){
        Word u=a[j],v=a[j+1],w=a[j+2];
        Word left=u?ones>>__builtin_clzll(u):0;
        int s=v?__builtin_ctzll(v)-18:(w?46+__builtin_ctzll(w):64);
        Word right=s<=0?ones:s<64?ones<<s:0;
        a[j]=(left|right)&good[j];
        any|=a[j];
    }
    return any;
}
Mask feasible(const Blocks& block,const Wire& coords){
    Mask m=block[coords.back()];
    for(int k=int(coords.size())-2;k>=0;k--) if(!reduce(m,block[coords[k]])) break;
    return m;
}

// Independent whole-turn recurrence. For each coordinate, precompute
// membership of all offsets in one turn, then follow that coordinate's
// new slot at the end of a turn. Within a turn, dilation is the union
// of [0,last feasible here] and [first feasible next,81].
using Wide=__uint128_t;
constexpr Wide full=(Wide(1)<<82)-1;
struct Replay {
    int loc[83][83]{};
    array<Wide,83> allowed{};
    Replay(const Record& rec,int dir,int lo,int width,int stride=1){
        array<bool,83> in{};
        int r=lo;
        for(int i=0;i<width;i++){
            assert(!in[r]);
            in[r]=true;
            r+=stride;
            if(r>82) r-=82;
        }
        for(int x=0;x<83;x++){
            int p=x;
            for(int t=0;t<82;t++){
                loc[x][t]=p;
                if(in[p]) allowed[x]|=Wide(1)<<t;
                int a=dir>0?82-t:t+1,b=rec.j[82-a];
                if(b) p=p==a?b:p==b?a:p;
            }
            loc[x][82]=p;
        }
    }
    void check(const Wire& coords,const Mask& primary){
        vector<Wide> state(turns,full);
        for(int k=int(coords.size())-1;k>=0;k--){
            Wide any=0,wrap=state[0];
            int x=coords[k];
            for(int q=0;q<turns;q++){
                Wide here=state[q],next=q+1==turns?wrap:state[q+1];
                Wide end=0;
                if(here){
                    Word hi=here>>64;
                    int count=hi?128-__builtin_clzll(hi):64-__builtin_clzll(Word(here));
                    end=(Wide(1)<<count)-1;
                }
                Wide begin=next?~((next&-next)-1):0;
                state[q]=allowed[x]&(begin|end);
                any|=state[q];
                x=loc[x][82];
            }
            if(!any) break;
        }
        for(int q=0;q<turns;q++){
            int j=q*82/64,s=q*82%64;
            Wide v=(Wide(primary[j+1])<<64)|primary[j];
            v>>=s;
            if(s>46) v|=Wide(primary[j+2])<<(128-s);
            assert((v&full)==state[q]);
        }
    }
};

struct Totals {Count common=0;int blocks=0,best=0;};
