// Coupled replay via shared starting states and the second hash implementation.
#define TRIPLES
#include "inverse.cpp"
#include <chrono>
#include <array>
#include <string>

constexpr word mod=(1u<<31)-1;
constexpr word salt=0x0e4bc7e0;
word hop(word x){
    wide p=wide(x)*16807;
    word y=(p&mod)+(p>>31);
    return y>mod?y-mod:y;
}
#ifdef COUNTS
#include "counts.h"
#endif
struct Range {
#ifdef COUNTS
    CountFilter filter;
#endif
    int m[3360];
    uint8_t want[65536]={};
    std::unordered_set<word> exact;
    wide attempts=0,calls=0,tested=0;
    template<int K> void item(const word (&ws)[K],int x,int y,int o,int c,bool show){
        calls+=K;tested+=K*((o>=0)+(c>=0));
        word g[K];
        for(int l=0;l<K;l++){
            auto [e,f]=coordinates(x,y,ws[l]);
            g[l]=rotatemix<0>(e,f,ws[l]);
        }
#ifdef COUNTS
        (void)show;
        for(int l=0;l<K;l++) filter.check(g[l],ws[l],x,y,o,c);
#else
        for(int l=0;l<K;l++)
            if(show || (want[g[l]&65535] && exact.count(g[l])))
                std::cout<<"match "<<ws[l]<<" "<<x<<" "<<y<<" "<<o<<" "<<c<<" "<<g[l]<<"\n";
#endif
    }
    template<int K> void deal(word v,const word (&ws)[K],bool show=false){
        word r=hop(v?v:mod);
        int old=0,newer=0,limit0=1000,limit1=1000;
        int n=0;
        while(old<5 || newer<5){
            n++;
            r=hop(r);int i=int((double(r)*4.656612875e-10)*70);
            r=hop(r);int j=int((double(r)*4.656612875e-10)*48);
            int b=m[i+70*j];
            bool a0=(b&1)&&old<5, a1=(b&2)&&newer<5;
            if(a0||a1){
                int o=a0?2*old:-1,c=a1?2*newer:-1;
                item(ws,17968+512*i,512*j-7104,o,c,show);
                if((a0&&old<4)||(a1&&newer<4))
                    item(ws,-53712+512*i,512*j-7104,a0&&old<4?o+1:-1,a1&&newer<4?c+1:-1,show);
            }
            if(a0 || n==limit0){++old;limit0=n+1000;}
            if(a1 || n==limit1){++newer;limit1=n+1000;}
        }
        attempts+=n*K;
    }
};
int main(){
    Range a;
    for(int& b:a.m)std::cin>>b;
#ifdef COUNTS
    a.filter.read();
#else
    word n;std::cin>>n;
    for(word i=0;i<n;++i){word g;std::cin>>g;a.want[g&65535]=1;a.exact.insert(g);}
#endif
    word lo,hi,k;
    while(std::cin>>k>>lo>>hi){
        auto begin=std::chrono::steady_clock::now();
        a.attempts=a.calls=a.tested=0;
        if(k==3){
            for(word v=lo;v<hi;++v){
                word ws[3]={v^salt,(2*v)^salt,(2*v+1)^salt};
                a.deal(v,ws,hi-lo==1);
            }
        } else {
            for(wide w=lo;w<=hi;++w){
                word v=w^salt,ws[1]={word(w)};
                a.deal(v>=mod?v>>1:v,ws,lo==hi);
            }
        }
        auto elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count();
        std::cout<<"end "<<k<<" "<<lo<<" "<<hi<<" "<<a.attempts<<" "<<a.calls<<" "<<a.tested<<" "<<elapsed<<"\n"<<std::flush;
    }
}
