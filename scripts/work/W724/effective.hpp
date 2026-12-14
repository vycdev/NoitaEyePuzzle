#pragma once
#include "physical.hpp"
namespace physical{
constexpr int E=79,period=E*turns;
constexpr U all=(U(1)<<E)-1;
struct Effective{
    Machine m;
    List active;
    long long intervals=0;
    explicit Effective(int dr):m(dr){
        for(int i=0;i<82;i++) if(m.image[i][1]!=m.image[i][0]) active.push_back(i);
        assert(active.size()==79);
        auto original=m.warm;
        // The extra 13452 physical storage rows duplicate the start,
        // enough for a complete unrolled longest body after a wrap.
        for(int t=0;t<P;t++) m.warm[t]=original[82*((t/79)%turns)+active[t%79]];
        int rank=0;
        for(int t=0;t<P;t++){
            assert(original[t]==m.warm[rank%period]);
            if(m.image[t%82][1]!=m.image[t%82][0]) rank++;
        }
        assert(rank==period);
        // All charge subsets, origins including idle instructions, and
        // every paid advance. Compare full interval permutations.
        Deck identity=m.image[0][0];
        for(int policy=0;policy<8;policy++){
            List charged;
            int noOp=0;
            for(int k=0;k<82;k++)
                if(m.image[k][1]!=identity || (policy>>noOp++&1)) charged.push_back(k);
            assert(noOp==3);
            int size=charged.size();
            for(int i=0;i<size;i++){
                int off=lower_bound(active.begin(),active.end(),charged[i])-active.begin();
                int elapsed=0;
                Deck d=identity;
                for(int n=0;n<=82;n++){
                    assert(n-elapsed>=0 && n-elapsed<=3);
                    for(int j=0;j<=82;j++) assert(d[m.warm[off][j]]==m.warm[off+elapsed][j]);
                    intervals++;
                    auto& image=m.image[charged[(i+n)%size]][1];
                    for(auto& x:d) x=image[x];
                    elapsed+=image!=identity;
                }
            }
        }
    }
};
using PhysicalMasks=array<Cycle,83>;
inline void allowed(const Effective& ec,const Deck& bank,PhysicalMasks& b){
    U offset[83]{};
    for(int r=1;r<=82;r++) for(int t=0;t<79;t++)
        if(bank[ec.m.warm[t][r]]) offset[r]|=U(1)<<t;
    for(int x=1;x<=82;x++){
        b[x].resize(turns);
        for(int j=0;j<turns;j++) b[x][j]=offset[ec.m.warm[j*79][x]];
    }
}
inline U pre(U a,U b,U c){
    // A window of 83 includes a prefix of the second next
    // 79-slot word when the start is in slots 76, 77 or 78.
    U result=a?(U(2)<<last(a))-1:0;
    if(b) result|=all<<max(0,first(b)-3);
    if(c&7) result|=all<<(76+first(c));
    return result;
}
inline bool advance(Cycle& m,const Cycle& bank){
    U any=0,a=m[0],b=m[1];
    for(int j=0;j<turns;j++){
        U x=m[j],y=j+1<turns?m[j+1]:a,z=j+2<turns?m[j+2]:j+2==turns?a:b;
        m[j]=bank[j]&pre(x,y,z);
        any|=m[j];
    }
    return any;
}
inline int independentPhysical(const Rows& rows,const PhysicalMasks& b){
    Cycle common(turns,all);
    for(int m:{4,2,7,5,3,6,8,1,0}){
        auto& row=rows[m];
        Cycle state=b[row.back()];
        for(int i=int(row.size())-2;i>=0;i--)
            if(!advance(state,b[row[i]])) return 0;
        U any=0;
        for(int j=0;j<turns;j++) any|=(common[j]&=state[j]);
        if(!any) return 0;
    }
    int total=0;for(U v:common) total+=sizeOf(v);
    return total;
}
// Repack the 79-bit turn sets in unrolled 82-bit slices for the checker.
inline List history(Tree& tree,const PhysicalMasks& b,bool unpack){
    for(int i=int(tree.a.size())-1;i>=0;i--){
        auto& e=tree.a[i];
        if(e.kids.empty()) continue;
        e.future.assign(turns,all);
        for(int j:e.kids){
            auto& child=tree.a[j];
            Cycle options=child.future;
            if(options.empty()) options=b[child.y];
            else advance(options,b[child.y]);
            for(int k=0;k<turns;k++) e.future[k]&=options[k];
        }
    }
    List w;
    for(int k=0;k<turns;k++) for(U word=tree.a[0].future[k];word;word&=word-1)
        w.push_back(k*79+first(word));
    if(unpack) for(auto& v:tree.a) if(!v.future.empty()){
        Cycle bits(turns);
        for(int j=0;j<turns;j++){
            int t=j*82,k=t/79,u=t%79;
            U mask=v.future[k%turns]>>u;
            mask|=v.future[(k+1)%turns]<<(79-u);
            if(u>76) mask|=v.future[(k+2)%turns]<<(158-u);
            bits[j]=mask&fill82;
        }
        v.future.swap(bits);
    }
    return w;
}
}
