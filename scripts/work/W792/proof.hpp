// Online proof consumer for W792. No Gaussian elimination here.
// Check coefficients directly against the input, plus an exact dyadic interval tiling.
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>

#ifdef PERIODS
#include "words.hpp"
#endif

struct Event { int t,a,s,o,g; };
struct Packet {
    int m, ne, nt, k;
    double limit;
    std::vector<int> digits, seq, index;
    std::vector<Event> ev;
#ifdef PERIODS
    WordChecks words;
#endif
    std::string supplied;
    double start;
    Packet(){
        start=double(clock())/CLOCKS_PER_SEC;
        std::cin >> m >> ne >> nt >> k >> limit >> supplied;
        assert(m>=4 && m<=82 && (m-1)%3==0 && ne>=1 && ne<=1088 && k>=1 && k<=m);
        digits.resize(nt); seq.resize(k); index.assign(m,-1); ev.resize(ne);
        for(int& v:digits){std::cin>>v; assert(v>=0 && v<3);}
        for(int i=0;i<k;++i){
            int &v=seq[i]; std::cin>>v; assert(v>=0 && v<m && index[v]==-1); index[v]=i;
        }
        for(auto& e:ev){
            std::cin>>e.t>>e.a>>e.s>>e.o>>e.g;
            assert(e.t>=2 && e.t<nt && e.g>=0 && e.g<=m);
            for(int v:{e.a,e.s,e.o}) assert(v>=0 && v<m && index[v]>=0);
        }
#ifdef PERIODS
        words.read(nt);
#endif
        assert(std::cin && (supplied=="-" || int(supplied.size())==k));
        assert(supplied=="-" || supplied[0]=='0');
    }
    double elapsed() const { return double(clock())/CLOCKS_PER_SEC-start; }
};

struct Proof {
    using U=unsigned __int128;
    const Packet &p;
    U cursor=0;
    uint64_t paths=1469598103934665603ULL, sums=0;
    long long closed=0, leaves=0, nodesSeen=0, terms=0;
    int shortest=2000, longest=0, mindepth=100, depth=0;
    std::vector<int> bits;
    bool stop=false, positive=false, timeout=false, unclear=false;
    std::string sample;
    explicit Proof(const Packet& x): p(x), bits(p.k,-1) {}
    bool enter(int i,int b) {
        if(stop || (p.supplied=="-" ? (i==0 && b) : b!=p.supplied[i]-'0')) return false;
        if((nodesSeen&255)==0 && p.elapsed()>=p.limit){
            stop=timeout=true; return false;
        }
        ++nodesSeen; bits[i]=b; depth=std::max(depth,i+1);
        return true;
    }
    void interval(int len,int kind) {
        assert(len>=1 && len<=p.k && !bits[0]);
        U start=0;
        for(int i=0;i<len;++i){
            assert(bits[i]==0 || bits[i]==1);
            start=2*start+bits[i];
            paths=(paths^uint64_t(bits[i]+1))*1099511628211ULL;
            if(p.supplied!="-") assert(p.supplied[i]=='0'+bits[i]);
        }
        paths=(paths^uint64_t(kind))*1099511628211ULL;
        if(p.supplied!="-"){assert(!cursor); cursor=1;}
        else {
            assert(cursor==(start<<(p.k-len))); // sorted, gap-free, prefix-free
            cursor+=U(1)<<(p.k-len);
        }
    }
    // Signed one-based event numbers. Each must be decided, with no duplicates.
    void reject(int len, const int* ids, int count, int anchor=-1) {
        interval(len,3);
        int rhs=0, coeff[330]={}, slope[83]={};
#ifdef PERIODS
        WordChecks::Pair extra{};
#endif
        uint64_t used[17]={};
        assert(count>0 && count<=p.ne);
        for(int i=0;i<count;++i) {
            int idx=std::abs(ids[i])-1, sign=ids[i]>0?1:-1;
            assert(idx>=0 && idx<p.ne);
            uint64_t flag=uint64_t(1)<<(idx%64);
            assert(!(used[idx/64]&flag)); used[idx/64]|=flag;
            auto e=p.ev[idx];
            int pos=p.index[e.s]; assert(pos>=0 && pos<len);
            coeff[e.a]+=sign;
            coeff[p.m*(1+bits[pos])+e.o]-=sign;
            coeff[3*p.m+e.g]-=sign;
            rhs+=sign*p.digits[e.t];
            if(anchor>=0) slope[e.g]+=sign*p.digits[e.t];
#ifdef PERIODS
            p.words.accumulate(extra,e.t,sign);
#endif
            sums=(sums^uint64_t(2000+ids[i]))*1099511628211ULL;
        }
        for(int i=0;i<4*p.m+1;++i) assert(coeff[i]%3==0);
#ifdef PERIODS
        assert(!extra[0] && !extra[1]);
#endif
        assert(rhs%3!=0);
        if(anchor>=0){
            assert(anchor<=p.m);
            for(int i=0;i<=p.m;++i) assert((slope[i]%3!=0)==(i==anchor));
        }
        if(count<shortest){
            sample="";
            for(int i=0;i<len;++i) sample+=char('0'+bits[i]);
            for(int i=0;i<count;++i) sample+=" "+std::to_string(ids[i]);
        }
        ++closed; shortest=std::min(shortest,count); longest=std::max(longest,count);
        terms+=count; mindepth=std::min(mindepth,len);
    }
    // Grouping is checked outside both traversals. Do not treat a linear leaf as empty.
    void full(){
        interval(p.k,4); ++leaves;
        std::cout<<"L ";
        for(int v:bits) std::cout<<v;
        std::cout<<std::endl;
        char reply; std::cin>>reply; assert(std::cin);
        if(reply=='Y') stop=positive=true;
        else if(reply=='A') positive=true; // enumerate further practice leaves
        else if(reply=='?') stop=unclear=true;
        else assert(reply=='N');
    }
    void finish(){
        bool covered=cursor==(p.supplied=="-" ? U(1)<<(p.k-1) : U(1));
        double cpu=p.elapsed();
        timeout|=cpu>=p.limit;
        assert(covered || stop);
        const char* status=timeout ? "TIME" : unclear ? "UNKNOWN" :
            positive ? "FEASIBLE" : covered && p.supplied=="-" ? "EMPTY" : "FAIL";
        std::cout<<"{\"status\":\""<<status<<"\",\"nodes\":"<<nodesSeen<<",\"closed\":"<<closed
                 <<",\"leaves\":"<<leaves<<",\"covered\":"<<covered<<",\"cpu\":"<<cpu
                 <<",\"depth\":"<<depth<<",\"min_depth\":"<<(closed?mindepth:0)
                 <<",\"terms\":"<<terms<<",\"min_terms\":"<<(closed?shortest:0)
                 <<",\"max_terms\":"<<longest<<",\"paths\":\""<<std::hex<<paths
                 <<"\",\"sums\":\""<<sums<<std::dec<<"\",\"sample\":\""<<sample<<"\"}"<<std::endl;
    }
};
