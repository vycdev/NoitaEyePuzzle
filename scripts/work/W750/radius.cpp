// Worst-case arithmetic perturbations. Each draw offers one or two consecutive
// labels. Count exact possible numbers of eligible labels before a new terminal.
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <ctime>
using Bits=unsigned __int128;
using I=int64_t;
constexpr I p=2147483647;
constexpr int limit=4096,horizon=38*limit+83;
constexpr Bits bit(int j){return Bits(1)<<j;}
int pop(Bits v){return __builtin_popcountll(v)+__builtin_popcountll(v>>64);}
int first(Bits v){return uint64_t(v)?__builtin_ctzll(v):64+__builtin_ctzll(v>>64);}
struct Offer {int a,b;};
struct Range {
    Bits forced=0,flex=0,twice=0,choices=0,optional=0;
    bool add(int a,int b,int h,int t){
        if(a==t && b==t)return false;
        if(a==t)a=b;
        if(b==t)b=a;
        if(a==b) {
            if(a!=h) forced|=bit(a);
        } else if(a==h || b==h){
            optional |= bit(a==h?b:a);
        } else {
            twice|=flex&bit(a);
            flex|=bit(a);
        }
        choices|=(bit(a)|bit(b))&~bit(h);
        return true;
    }
    int low()const{
        Bits z=flex&~(forced|(forced>>1));
        int ans=pop(forced);
        while(z){
            int b=first(z);
            z&=~(Bits(3)<<b);
            ++ans;
        }
        return ans;
    }
    int high()const{
        // Give singletons priority, then match the remaining draws
        // in increasing order of their rightmost allowed label.
        Bits marked=forced|optional,edges=flex;
        while(edges){
            int i=first(edges);
            Bits free=(Bits(3)<<i)&~marked;
            if(twice&bit(i))marked|=free;
            else if(free)marked|=free&-free;
            edges&=edges-1;
        }
        return pop(marked);
    }
};
struct End {int e,t;};
using Front=std::vector<End>;
struct Trial {
    std::vector<Offer> seq;
    I D;
    int peak=0,caps=0;
    I requests=0,steps=0;
    explicit Trial(I d):seq(horizon),D(d){}
    void build(int n,int r){
        I x=234899046;
        for(auto& o:seq){
            I v=(n-r)*x+r*(p/2);
            o.a=std::max(0,int((v-D)/p));
            o.b=std::min(n-1,int((v+D)/p));
            assert(o.a<=o.b && o.b<=o.a+1);
            x=x*1407677000%p;
        }
    }
    // A row starting at distance d has terminal at distance e, so the
    // preceding draws are at e+1,...,d-1 in the reverse stream.
    void edges(int e,int t,int h,int q,std::vector<End>& next){
        if(t==h)return;
        ++requests;
        Range w;
        for(int d=e+1;d<=e+limit;d++){
            ++steps;
            peak=std::max(peak,d-e);
            if(pop(w.choices)>=q) {
                if(w.low()>q)return;
                if(w.high()>=q) {
                    if(d>=int(next.size())) next.resize(d+1,{-1,-1});
                    next[d]={e,t};
                }
            }
            auto [a,b]=seq[d];
            if(!w.add(a,b,h,t))return;
        }
        if(w.low()<=q)++caps;
    }
    bool check(int a,int k,int r,int f,int pol,int g,int& depth){
        std::vector<Front> layers;
        Front current(g+1,{-1,-1});
        current[g]={0,0};
        for(int j=k-1;j>=0;j--){
            int h=std::array<int,5>{83,0,82,j,82-j}[pol];
            Front next;
            for(int e=g;e<int(current.size());e++) if(current[e].e>=0){
                auto [a,b]=seq[e];
                for(int t=a;t<=b;t++)edges(e,t,h,81-f,next);
            }
            if(next.empty())return false;
            depth=std::max(depth,k-j);
            layers.push_back(std::move(current));
            current=std::move(next);
        }
        int d=int(current.size())-1;
        printf("route %lld %d %d %d %d %d %d %d",(long long)D,a,k,r,f,pol,g,d);
        while(!layers.empty()){
            auto [e,t]=current[d];
            printf(" %d %d",e,t);
            d=e;
            current=std::move(layers.back());
            layers.pop_back();
        }
        assert(d==g);
        puts("");
        return true;
    }
    int run(){
        int depth=0;
        for(int n:{82,83})for(int r:{1,0}){
            build(n,r);
            for(int a:{27,30,37})for(int k:{a,a+1})for(int f:{1,0})
                for(int pol=n==82?0:1;pol<=(n==82?0:4);pol++)
                    for(int g:{a-1,a,81,82})
                        if(check(a,k,r,f,pol,g,depth))return 1;
        }
        return caps?-1:0;
    }
};
#ifndef RANGE_TEST
int main(){
    clock_t start=clock();
    auto test=[&](I d){
        Trial attempt(d);
        int hit=attempt.run();
        double time=double(clock()-start)/CLOCKS_PER_SEC;
        printf("probe %lld %d %lld %lld %d %d %.6f\n",(long long)d,hit,
            (long long)attempt.requests,(long long)attempt.steps,attempt.peak,attempt.caps,time);
        fflush(stdout);
        if(time>1490 || hit<0)exit(2);
        return hit;
    };
    I left=0,right=(p+16383)/16384;
    while(!test(right)){
        if(right==p/2)return 0;
        left=right;
        right=std::min(right*2,p/2);
    }
    while(right-left>1){
        I mid=(left+right)/2;
        if(test(mid))right=mid;
        else left=mid;
    }
    printf("threshold %lld\n",(long long)right);
}
#endif
