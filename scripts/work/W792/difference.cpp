// Traversal B. No G columns. Reverse the order of events within each selector.
// For each predecessor retain the first decided event as a reference. Roll back
// both references and pivots. Highest H columns precede lower T columns.
#include "proof.hpp"

namespace {
using Word=uint64_t;
struct Equation {
    // columns 0..245, followed at offset 256 by original event coefficients
    Word plus[21]={}, minus[21]={};
    int rhs=0;
    void put(int col,bool positive){
        (positive ? plus : minus)[col/64]|=Word(1)<<(col%64);
    }
    void add(const Equation &other,bool subtract){
        for(int w=0;w<21;w++){
            Word x=plus[w], y=minus[w];
            Word u=subtract?other.minus[w]:other.plus[w];
            Word v=subtract?other.plus[w]:other.minus[w];
            Word a=~(x|y), b=~(u|v);
            plus[w]=(x&b)|(u&a)|(y&v);
            minus[w]=(y&b)|(v&a)|(x&u);
        }
        rhs=(rhs+(subtract?3-other.rhs:other.rhs))%3;
    }
    int highest() const {
        for(int i=3;i>=0;i--){
            Word z=plus[i]|minus[i];
            if(z) return 64*i+63-__builtin_clzll(z);
        }
        return -1;
    }
    bool pos(int col) const {return plus[col/64]>>(col%64)&1;}
};
class Walk {
    const Packet &p;
    Proof &proof;
    std::vector<std::vector<int>> events;
    std::vector<Equation> matrix;
    std::vector<int> reference, trail, selected;
    std::array<bool,246> active{};
    Equation raw(int idx) const {
        Event e=p.ev[idx];
        Equation z;
        z.put(e.a,true);
        z.put((1+selected[e.s])*p.m+e.o,false);
        z.put(256+idx,true); z.rhs=p.digits[e.t];
        return z;
    }
    bool insert(int idx, int ref, int len){
        Equation z=raw(idx);
        z.add(raw(ref),true);
        while(true){
            int c=z.highest();
            if(c<0) break;
            if(!active[c]){
                matrix[c]=z; active[c]=true; trail.push_back(c); return true;
            }
            z.add(matrix[c], z.pos(c)==matrix[c].pos(c));
        }
        if(!z.rhs) return true;
        int ids[1088], count=0;
        for(int w=20;w>=4;--w){
            Word flags=z.plus[w]|z.minus[w];
            while(flags){
                int j=__builtin_ctzll(flags);
                int ix=64*w+j;
                ids[count++]=(z.pos(ix)?1:-1)*(ix-255);
                flags&=flags-1;
            }
        }
        proof.reject(len,ids,count);
        return false;
    }
public:
    Walk(const Packet &x,Proof &c): p(x), proof(c), events(p.k),matrix(3*p.m),
                                  reference(p.m+1,-1), selected(p.m,-1){
        for(int j=p.ne-1;j>=0;--j) events[p.index[p.ev[j].s]].push_back(j);
    }
    void run(int depth){
        if(depth==p.k){proof.full();return;}
        int rank=p.seq[depth];
        for(int value=0;value<=1;++value){
            if(!proof.enter(depth,value)) continue;
            selected[rank]=value;
            size_t mark=trail.size();
            bool ok=true;
            for(int idx:events[depth]){
                int glyph=p.ev[idx].g;
                if(reference[glyph]<0){
                    reference[glyph]=idx; trail.push_back(~glyph);
                } else if(!insert(idx,reference[glyph],depth+1)){
                    ok=false;break;
                }
            }
            if(ok) run(depth+1);
            while(trail.size()>mark){
                int item=trail.back(); trail.pop_back();
                if(item<0) reference[~item]=-1;
                else active[item]=false;
            }
        }
        selected[rank]=-1;
    }
};
}
int main(){
    Packet p; Proof check(p); Walk w(p,check);
    w.run(0); check.finish();
}
