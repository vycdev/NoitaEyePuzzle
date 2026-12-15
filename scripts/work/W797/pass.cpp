// Reuse W783's exact span loader and the two independent matches() tests.
// Only load() and sweep() are called by the new driver. Wider blocks share
// more clock rows. In addition to prefix counts we save phase sums and
// the union of the two long-stretch passes for the sensitivity check.
#include "../W783/fresh.cpp"
using Word = uint64_t;
constexpr int capacity=81*1024, pad=81*(halo+1);
static int stream[capacity+pad];
static Row rows[2][1024+halo];
static I jump(I h) {
    I v=origin;
    for(I g=16807;h;h>>=1,g=g*g%P) if(h&1)v=v*g%P;
    return v;
}

extern "C" int sweep(I lo,int n,Word *counts,Word *hits) {
    assert(num==2 && n>=1 && n<=capacity);
    int end=n-1+pad;
#ifdef VERIFY
    I s=jump(lo+end);
    for(int k=end;k>=0;--k){stream[k]=int(s); s=s*1407677000%P;}
    assert(stream[0]==jump(lo));
#else
    I s=jump(lo);
    for(int k=0;k<=end;++k){stream[k]=int(s);s=s*16807%P;}
    assert(stream[end]==jump(lo+end));
#endif
    Row id;
    iota(id.begin(),id.end(),0);
    int nh=0;
    for(int it=0;it<min(n,81);++it) {
#ifdef VERIFY
        int lane=min(n,81)-1-it;
#else
        int lane=it;
#endif
        int len=(n-1-lane)/81+1;
        for(int j=0;j<len+halo;++j) {
            auto &q=rows[1][j],&inv=rows[0][j];
            auto st=stream+lane+81*j;
#ifdef VERIFY
            inv=id;
            for(int i=1;i<=81;++i){
                I v=I(i)*st[82-i];
                int x=int(v/P)+(2*(v%P)>P);
                swap(inv[i],inv[x]);
            }
            for(int i=0;i<82;++i)q[inv[i]]=i;
#else
            q=id;
            for(int i=81;i;--i) {
                int x=int((I(i)*st[82-i]+P/2)/P);
                swap(q[i],q[x]);
            }
            for(int i=0;i<82;++i)inv[q[i]]=i;
#endif
        }
        for(int cell=0;cell<4;++cell) {
#ifndef VERIFY
            memset(a,0,sizeof a);memset(b,0,sizeof b);
#endif
            const auto rs=sets[cell/2];
            auto c=counts+cell*32;
            for(int u=0;u<len;++u) {
#ifdef VERIFY
                int j=len-u-1;
#else
                int j=u;
#endif
                const Row *d=rows[cell%2]+j;
                Word phase=(lo+lane+81*j)%(P-1);
                ++c[0]; c[16]+=phase;
                // W783 stamp grows with visit order, not phase value.
                int base=1+u*15*32;
                bool first=matches(d,rs[0],base);
                if(first){++c[1]; c[17]+=phase;}
                bool second=matches(d,rs[1],base+32);
                if(!first && !second)continue;
                bool third=matches(d,rs[2],base+64);
                hits[nh++]=(phase<<5)|(cell<<3)|(4*third+2*second+first);
                if(!(first && second))continue;
                ++c[2]; c[18]+=phase;
                if(!third)continue;
                ++c[3]; c[19]+=phase;
                for(int i=3;i<15 && matches(d,rs[i],base+i*32);++i){
                    ++c[i+1];c[i+17]+=phase;
                }
            }
        }
    }
    return nh;
}
