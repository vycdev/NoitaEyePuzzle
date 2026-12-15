// Any permutation of 0,1,2 equals ax+c (a nonzero). Normalize the chosen
// predecessor's slope to one. All other slopes are allowed even to vanish.
// Write H_b[o] = H_0[o] + b*Z[o]. Eliminate all but Z once, in selector
// order. Every residual equation only uses decisions at or above its level.
#include "proof.hpp"
#include <numeric>
#include <memory>

namespace {
using U=uint64_t;
struct Mask {
    U x[2]={},y[2]={};
    void add(const Mask &v){
        for(int i=0;i<2;++i){
            U t=(x[i]|v.y[i])^(y[i]|v.x[i]);
            U z=(y[i]|v.y[i])^t;
            y[i]=(x[i]|v.x[i])^t; x[i]=z;
        }
    }
    void increment(int c, bool plus){
        U b=U(1)<<(c%64);
        U &f=plus?x[c/64]:y[c/64], &h=plus?y[c/64]:x[c/64];
        if(f&b){f^=b;h|=b;}
        else if(h&b) h^=b;
        else f|=b;
    }
};

template<int W> struct Ternary {
    U x[W]={},y[W]={};
    void set(int c,int v){
        assert(c/64<W);
        if(v==1) x[c/64]|=U(1)<<(c%64);
        if(v==2) y[c/64]|=U(1)<<(c%64);
    }
    template<bool sub> inline void add(const Ternary &v){
        for(int k=0;k<W;++k){
            U a=sub?v.y[k]:v.x[k], b=sub?v.x[k]:v.y[k];
            U t=(x[k]|b)^(y[k]|a);
            U z=(y[k]|b)^t;
            y[k]=(x[k]|a)^t; x[k]=z;
        }
    }
    int pivot()const {
        for(int k=0;k<W;++k) if(U a=x[k]|y[k]) return 64*k+__builtin_ctzll(a);
        return -1;
    }
    bool pos(int c)const{return (x[c/64]>>(c%64))&1;}
    template<class F> void each(F f)const{
        for(int k=0;k<W;++k){
            U z=x[k]|y[k];
            while(z){
                int j=__builtin_ctzll(z);
                f(k*64+j,(x[k]>>j)&1);
                z&=z-1;
            }
        }
    }
};
constexpr int BLOCK=5;
constexpr int WIDTH=1<<BLOCK;
constexpr int GROUPS=(82+BLOCK-1)/BLOCK;

template<int P> struct Reduced {
    Ternary<P> evidence;
    // The dynamic part is Z and column 82 for the right side.
    std::vector<std::array<Mask,WIDTH>> lookup;
    Reduced(const Packet &p, const Ternary<P> &r, int depth, int anchor, bool diff):evidence(r){
        Mask linear[82];
        int rhs=0;
        r.each([&](int i,bool plus){
            Event e=p.ev[i];
            assert(p.index[e.s]<=depth);
            linear[p.index[e.s]].increment(diff?p.m-1-e.o:e.o,plus);
            if(anchor<0 || e.g==anchor) rhs+=(plus?1:2)*p.digits[e.t];
        });
        lookup.resize(depth/BLOCK+1);
        for(int group=0;group<int(lookup.size());++group){
            auto& tab=lookup[group];
            if(!group && rhs%3) tab[0].increment(82,rhs%3==1);
            for(int i=1;i<WIDTH;++i){
                int j=group*BLOCK+__builtin_ctz(i);
                tab[i]=tab[i&(i-1)];
                if(j<=depth) tab[i].add(linear[j]);
            }
        }
    }
};

template<int P> struct Prepared {
    const Packet &p;
    const int anchor, levels;
    const bool diff;
    std::vector<std::vector<Reduced<P>>> reduced;
    Prepared(const Packet &data,int a,int end,bool b):p(data),anchor(a),levels(end),diff(b),reduced(end){
        // A uses all explicit G columns. B differences with the earliest
        // decided reference per g, then uses a different nuisance column order.
        std::vector<std::vector<int>> by(p.k);
        for(int i=0;i<p.ne;++i) by[p.index[p.ev[i].s]].push_back(i);
        struct Base {
            Ternary<6> raw;
            Ternary<P> evidence;
            void subtract(const Base& prev){
                raw.template add<true>(prev.raw);
                evidence.template add<true>(prev.evidence);
            }
        };
        std::vector<Base> pivot(330),reference(83);
        bool has[330]={},taken[83]={};
        for(int depth=0;depth<end;++depth){
            auto& at=by[depth];
            if(diff) std::reverse(at.begin(),at.end());
            for(int id:at){
                Event e=p.ev[id];
                Base z;
                z.evidence.set(id,1);
                z.raw.set(diff?81-e.o:e.a,diff?2:1);
                z.raw.set(diff?82+81-e.a:82+e.o,diff?1:2);
#ifdef PERIODS
                auto mask=p.words.byTime[e.t];
                for(int j=0;j<59;++j)
                    z.raw.set(164+j,((mask[0]>>j)&1)?2:((mask[1]>>j)&1));
#else
                if(e.g!=anchor) z.raw.set(164+e.g,(3-p.digits[e.t])%3);
#endif
                if(!diff) z.raw.set(247+e.g,2);
                else{
                    if(!taken[e.g]){
                        taken[e.g]=true;reference[e.g]=z;continue;
                    }
                    z.subtract(reference[e.g]);
                }
                while(true){
                    int c=z.raw.pivot();
                    if(c<0){
                        reduced[depth].emplace_back(p,z.evidence,depth,anchor,diff);
                        break;
                    }
                    if(!has[c]){pivot[c]=z;has[c]=true;break;}
                    if(pivot[c].raw.pos(c)==z.raw.pos(c)) z.subtract(pivot[c]);
                    else{
                        z.raw.template add<false>(pivot[c].raw);
                        z.evidence.template add<false>(pivot[c].evidence);
                    }
                }
            }
        }
    }
};

template<int P> struct Solver {
    // Words 0,1 carry dynamic columns and 2..P+1 carry original events.
    using Row=Ternary<P+2>;
    const Prepared<P>& prep;
    Proof &proof;
    Row pivots[82];
    bool live[82]={};
    int changes[82]={},active=0,code[GROUPS]={};
    Solver(const Prepared<P>& r,Proof& b):prep(r),proof(b){}
    bool insert(const Reduced<P>& basis,int len){
        Mask m=basis.lookup[0][code[0]];
        for(int i=1;i<int(basis.lookup.size());++i) m.add(basis.lookup[i][code[i]]);
        Row r;
        for(int j=0;j<2;++j){r.x[j]=m.x[j];r.y[j]=m.y[j];}
        for(int j=0;j<P;++j){r.x[j+2]=basis.evidence.x[j];r.y[j+2]=basis.evidence.y[j];}
        while(true){
            U lo=r.x[0]|r.y[0], hi=r.x[1]|r.y[1];
            if(!(lo|hi)) return true;
            int c=lo?__builtin_ctzll(lo):64+__builtin_ctzll(hi);
            if(c==82){
                int ids[1088],count=0;
                for(int w=2;w<P+2;++w){
                    U left=r.x[w]|r.y[w];
                    while(left){
                        int j=__builtin_ctzll(left);
                        ids[count++]=(r.x[w]>>j&1?1:-1)*((w-2)*64+j+1);
                        left&=left-1;
                    }
                }
                proof.reject(len,ids,count,prep.anchor);
                return false;
            }
            if(!live[c]){
                live[c]=true; changes[active++]=c; pivots[c]=r; return true;
            }
            if(pivots[c].pos(c)==r.pos(c)) r.template add<true>(pivots[c]);
            else r.template add<false>(pivots[c]);
        }
    }
    void visit(int i){
        if(i==prep.levels){
            // Deliberately only test linear necessity in this extension.
            proof.unclear=proof.stop=true; ++proof.leaves;
            return;
        }
        for(int b:{0,1}){
            if(!proof.enter(i,b)) continue;
            int old=active;
            int &v=code[i/BLOCK];
            v=(v&~(1<<(i%BLOCK)))|(b<<(i%BLOCK));
            bool ok=true;
            for(const auto& row:prep.reduced[i]){
                if(!insert(row,i+1)){ok=false;break;}
            }
            if(ok) visit(i+1);
            while(active>old) live[changes[--active]]=false;
        }
    }
};
template<int P> void solve(const Packet &p,Proof& check,int anchor,int levels,bool diff){
    Prepared<P> prep(p,anchor,levels,diff);
    Solver<P> solver(prep,check);
    solver.visit(0);
}
}
int main(int argc,char** argv){
    assert(argc==4);
    int anchor=std::stoi(argv[1]), levels=std::stoi(argv[2]);
    bool diff=std::stoi(argv[3]);
    Packet p;
    assert(levels<=p.k);
#ifdef PERIODS
    assert(anchor==-1);
#else
    assert(anchor>=0 && anchor<=p.m);
#endif
    Proof check(p);
    if(p.ne<=512) solve<8>(p,check,anchor,levels,diff);
    else solve<17>(p,check,anchor,levels,diff);
    check.finish();
}
