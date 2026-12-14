#pragma once
#pragma push_macro("main")
#undef main
#define main propagate_main
#include "propagate.cpp"
#undef main
#pragma pop_macro("main")
#include <functional>
// Recompute the W700 shared masks directly in turns. A failed
// subtree kills its whole packet, even when it belongs to one panel.
bool back(Tree& tree,const Deck& bank){
    const auto& m=tree.m;
    U block[83]{};
    for(int x=1;x<=82;x++) for(int t=0;t<82;t++)
        if(bank[m.warm[t][x]]) block[x]|=U(1)<<t;
    array<Cycle,83> possible;
    for(int x=1;x<=82;x++){
        int y=x;
        auto& row=possible[x];
        row.resize(turns);
        for(auto& u:row){
            u=block[y];
            y=m.image[0][82][y];
        }
    }
    for(int v=tree.a.size()-1;v>=0;v--){
        auto& node=tree.a[v];
        if(node.kids.empty()) continue;
        auto& d=node.future;
        d.assign(turns,fill82);
        for(int i:node.kids){
            auto& e=tree.a[i];
            auto& mask=possible[e.y];
            U any=0;
            if(e.kids.empty()){
                for(int j=0;j<turns;j++) any|=(d[j]&=mask[j]);
            }else{
                for(int j=0;j<turns;j++){
                    U u=e.future[j],w=e.future[(j+1)%turns];
                    U pre=u?(U(2)<<last(u))-1:0;
                    if(w) pre|=fill82<<first(w);
                    any|=(d[j]&=pre&mask[j]);
                }
            }
            if(!any) return false;
        }
    }
    return true;
}
