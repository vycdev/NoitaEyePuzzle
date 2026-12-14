#include "partition_fast.cpp"
// Test the two-stage reductions against single-row, unblocked arithmetic.
extern "C" int compare_blocks(int d,const uint8_t* src,const int* ids) {
    Fast a(82,8,d,src,1);
    using F=V<3>;
    Space<3> outer((U(1)<<d)-1);
    for(int k=0;k<3;k++)for(int j=1;j<=8;j++)outer.add(a.row[ids[k]][j]);
    a.project(outer,a.row,a.mid);
    Space<3> inner(outer.live);
    for(int j=1;j<=8;j++)inner.add(a.mid[ids[3]][j]);
    F total;
    for(int k=0;k<4;k++)total=total+a.mid[ids[k]][0];
    inner.add(total);
    a.project(inner,a.mid,a.old);
    for(int i=0;i<82;i++)for(int j=0;j<=8;j++){
        F x=outer.reduce(a.row[i][j]);
        assert(!(x-a.mid[i][j]).nz());
        F y=inner.reduce(x);
        assert(!(y-a.old[i][j]).nz());
    }
    return __builtin_popcountll(inner.live);
}
