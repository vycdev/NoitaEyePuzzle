#pragma once
#include "domain.hpp"
struct Active{
    vector<Interval> tape;
    Wire reduced;
    vector<Interval> moved;
    Active(const Record& rec,int dr){
        for(auto [a,b]:tapeOf(rec,dr)){
            reduced.push_back(tape.size());
            if(b && b!=a) tape.emplace_back(a,b);
        }
        assert(tape.size()==79);
        auto d=identity();
        for(int t=0;t<reducedTicks;t++){
            auto [a,b]=tape[t%79];
            moved.emplace_back(d[a],d[b]);
            swap(d[a],d[b]);
            if(t%79==78) assert(equal(d.v,d.v+83,identity().v)==(t+1==reducedTicks));
        }
    }
    int effective(int t)const{return (79*(t/82)+reduced[t%82])%reducedTicks;}
    Blocks bank(int lo,int step,int width=37)const{
        Blocks b;
        for(auto& mask:b) mask.resize(reducedWords+2);
        array<int,83> from;
        from.fill(-1);
        for(int j=0;j<width;j++) from[1+(lo-1+j*step)%82]=0;
        Wire switches;
        for(int i=0;i<79;i++){
            auto [x,y]=tape[i];
            if((from[x]>=0)!=(from[y]>=0)) switches.push_back(i);
        }
        for(int base=0;base<reducedTicks;base+=79) for(int off:switches){
            int t=base+off;
            auto [x,y]=moved[t];
            if(from[x]<0) swap(x,y);
            assert(from[x]>=0 && from[y]<0);
            range(b[x],from[x],t+1);
            from[x]=-1;from[y]=t+1;
        }
        for(int i=1;i<=82;i++) if(from[i]>=0) range(b[i],from[i],reducedTicks);
        return b;
    }
};
inline Wire maskTimes(const Mask& m){
    Wire w;
    for(int i=0;i<reducedWords;i++) for(Word x=m[i];x;x&=x-1)
        w.push_back(i*64+__builtin_ctzll(x));
    return w;
}
inline int independentStarts(const Packet& p,const Blocks& b){
    Mask common(reducedWords,ones);
    for(int m:{4,2,7,5,3,6,8,1,0}){
        auto& coords=p[m];
        Mask good=b[coords.back()];
        for(int j=int(coords.size())-2;j>=0;j--)
            if(!compressedReduce(good,b[coords[j]])) return 0;
        Word any=0;
        for(int k=0;k<reducedWords;k++) any|=(common[k]&=good[k]);
        if(!any) return 0;
    }
    int n=0;for(auto u:common) n+=__builtin_popcountll(u);
    return n;
}
