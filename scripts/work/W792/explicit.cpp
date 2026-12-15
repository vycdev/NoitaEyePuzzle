// Traversal A. Reuse W762's ternary rows with proof planes and rollback.
// Its old word/leaf logic and main are unused.
#define main unused_762_driver
#include "../W762/w762.cpp"
#undef main
#include "proof.hpp"

void explore(const Packet& p, Proof& check, int i){
    if(i==p.k){ check.full(); return; }
    for(int b:{0,1}){
        if(!check.enter(i,b)) continue;
        size_t nr=rows.size(), nl=pivlog.size();
        bool consistent=true;
        for(int id:bySel[p.seq[i]]){
            auto e=p.ev[id];
            Row r={}, clash;
            setv(r,e.a,1);
            setv(r,p.m*(1+b)+e.o,2);
            setv(r,3*p.m+e.g,2);
            r.c=p.digits[e.t]; r.e1[id/64]|=1ULL<<(id%64);
            if(!insertRow(r,clash)){
                int ids[1088], cnt=0;
                for(int w=0;w<NWE;++w){
                    u64 left=clash.e1[w]|clash.e2[w];
                    while(left){
                        int k=__builtin_ctzll(left);
                        ids[cnt++]=(clash.e1[w]>>k&1?1:-1)*(64*w+k+1);
                        left&=left-1;
                    }
                }
                check.reject(i+1,ids,cnt); consistent=false; break;
            }
        }
        if(consistent) explore(p,check,i+1);
        restore(nr,nl);
    }
}
int main(){
    Packet p; Proof check(p);
    pivot.assign(4*p.m+1,-1); bySel.resize(p.m); rows.reserve(pivot.size());
    for(int i=0;i<p.ne;++i) bySel[p.ev[i].s].push_back(i);
    explore(p,check,0); check.finish();
}
