// W674. Position arithmetic per TwoAbove noita-tools nolla_prng.zig
// d9d6137d22d6970a685e797bcb585bfd875fc017. Compile without FP contraction.
// Loops take integer coordinates within +/-100000. No downloaded code executed.
#include <cstdint>
#include <iostream>
#include <vector>
#include <unordered_map>
#include <string>
#include <cassert>
#include <chrono>
using U = uint32_t;
using W = uint64_t;
constexpr U P=2147483647;
U advance(U a) { return W(a)*16807%P; }
U hashxy(U ws, int x, int y) {
    U salt=ws^0x93262e6fu;
    int X=x+int(salt & 4095), Y=y+int((salt>>12)&4095);
    U a=U(X)*134217727u;
    U b=(Y<=-102400 || Y>=102400 || (X>=-1 && X<=1)) ?
        U(Y)*134217727u : U(int64_t(double(Y)*(double(Y)*3483.328+double(a))));
    U c=ws;
    a=(a-b-c)^(c>>13);
    b=(b-a-c)^(a<<8);
    c=(c-b-a)^(b>>13);
    a=(a-b-c)^(c>>12);
    b=(b-a-c)^(a<<16);
    c=(c-b-a)^(b>>5);
    a=(a-b-c)^(c>>3);
    b=(b-c-a)^(a<<10);
    return (c-a-b)^(b>>15);
}
U mapped(U g){
    constexpr U t[18]={0,4,6,25,12,39,52,9,21,64,78,92,104,118,18,32,44,0};
    U q=g/252645135u, r=g%252645135u;
    U h=g+U(g<0x80000000u)+U(g==0)-q;
    if(r<t[q] && (g<0xc3c3c3c7u || g>=0xc3c3c401u)) ++h;
    h+=U(g>0x80000000u);
    return (h>>1)+U(g==UINT32_MAX);
}
U state(U g,U w) {
    U s=mapped(g);
    for(U k=0;k<= (w&3);++k) s=advance(s);
    return s;
}
#ifndef COUPLED
struct Query { int id, d; };
template<int B> struct Search {
    std::unordered_multimap<U, Query> desired;
    std::vector<uint8_t> filter=std::vector<uint8_t>(1<<B);
    void add(U target,int id,int length) {
        U s=target;
        for(int i=0;i<length+4;++i){
            if(i<length) desired.emplace(s,Query{id,i});
            s=W(s)*1407677000u%P;
            // "mapped" adjusts by -17..3 before right shift, then adds <=1.
            // Include both shift parities and possible final increment.
            for(int j=-6;j<=19;++j) filter[(s*2+j)>>(32-B)]=1;
        }
    }
    void check(U w,int x,int y,U g,int tag){
        U s=state(g,w);
        auto r=desired.equal_range(s);
        for(auto it=r.first;it!=r.second;++it){
            auto q=it->second;
            std::cout<<"hit "<<tag<<" "<<q.id<<" "<<w<<" "<<x<<" "<<y<<" "<<s<<" "<<q.d<<"\n";
        }
    }
    void run(){
        int n, length; std::cin>>n>>length;
        for(int id=0;id<n;++id){U t;std::cin>>t;add(t,id,length);}
        int tag, x, y; W lo, hi;
        while(std::cin>>tag>>x>>y>>lo>>hi){
            assert(hi<=(W(1)<<32) && lo<=hi);
            W checksum=0;
            for(W w=lo;w<hi;w++){
                U g=hashxy(U(w),x,y);
                checksum+=g;
                if(filter[g>>(32-B)]) check(U(w),x,y,g,tag);
            }
            std::cout<<"row "<<tag<<" "<<x<<" "<<y<<" "<<lo<<" "<<hi<<" "<<checksum<<"\n";
            if(hi-lo >= (1<<24)) std::cout.flush();
        }
    }
};
int main(int argc,char**argv){
    assert(argc==2);
    std::string mode(argv[1]);
    if(mode=="vectors"){
        U ws; int x,y;
        while(std::cin>>ws>>x>>y){
            U g=hashxy(ws,x,y),s=state(g,ws);
            std::cout<<g<<" "<<s;
            for(auto bounds: {std::pair<int,int>{1,100},{1,1000},{0,100000},{0,1000}}){
                s=advance(s);
                std::cout<<" "<<bounds.first+int((bounds.second+1-bounds.first)*(double(s)/P));
            }
            std::cout<<"\n";
        }
    } else if(mode=="large") Search<20>().run();
    else if(mode=="small") Search<14>().run();
    else return 1;
}
#endif
