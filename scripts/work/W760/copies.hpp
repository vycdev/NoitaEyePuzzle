#pragma once
// W760 copy premise. Raw indices include c0. Panels: E1 W1 E2 W2 E3 W3 E4 W4 E5.
#include <vector>
#include <utility>
#include <cassert>
namespace w760 {
struct Run{int a,b,lo,hi;};
// Tier 1: E1/W1 c29..32 and c37..49. Tier 2 adds E4/E5 c25..27, c29..31, c38..40.
inline std::vector<Run> runs(int tier){
    std::vector<Run> r={{0,1,29,32},{0,1,37,49}};
    if(tier==2){r.push_back({6,8,25,27});r.push_back({6,8,29,31});r.push_back({6,8,38,40});}
    // Post-hoc diagnostic tiers (W760 diag mode only): E4/E5 runs without E1/W1.
    if(tier==3) r={{6,8,25,27},{6,8,29,31},{6,8,38,40}};
    if(tier==4) r={{6,8,25,27}};
    if(tier==5) r={{6,8,29,31}};
    if(tier==6) r={{6,8,38,40}};
    if(tier==7) r={{0,1,29,32}};
    if(tier==8) r={{0,1,37,49}};
    // Post-hoc "false copy" diagnostics at positions whose glyphs differ.
    if(tier==9) r={{6,7,38,40}};   // E4/W4
    if(tier==10) r={{7,8,38,40}};  // W4/E5
    if(tier==11) r={{0,2,37,49}};  // E1/E2
    if(tier==12) r={{1,2,37,49}};  // W1/E2
    return r;
}
// (panel, depth) list: copy pair c is entries 2c and 2c+1. depth = raw-f.
inline std::vector<std::pair<int,int>> places(const std::vector<Run>& rs,int f,int skipFirst=0){
    std::vector<std::pair<int,int>> out;
    for(auto r:rs) for(int k=r.lo+skipFirst;k<=r.hi;k++){
        assert(k-f>=0);
        out.push_back({r.a,k-f});
        out.push_back({r.b,k-f});
    }
    return out;
}
}
