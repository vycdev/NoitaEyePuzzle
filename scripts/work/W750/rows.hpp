#pragma once
#include <cstring>
#include <algorithm>
#include <cstdlib>
#include <cstdio>
#include <cassert>
#include <array>
#include <string>
#include <vector>
#include <unordered_map>
#include <sys/resource.h>
namespace rows {
using U=uint32_t;
using L=uint64_t;
int raw[10826];
std::vector<int> times[83];
using Bytes=std::array<unsigned char,82>;
struct Edge {
    Bytes ranks;
    int end;
    U name;
};
using Index=std::unordered_map<std::string,U>;
Index names,tails;
std::unordered_map<L,unsigned> tables;
std::vector<L> separate;
L starts[8]{},work=0,steps=0;
U intern(Index& dict,const void* ptr,int count){
    return dict.try_emplace(std::string((const char*)ptr,count),U(dict.size()+1)).first->second;
}
Edge read(int start,int h) {
    // Forward membership filter.
    Edge out{};
    bool mark[83]{};
    mark[h]=true;
    int left=81,miss=3403-h;
    for(int i=start-1;i>=30 && start-i<=4096;i--){
        int j=raw[i];
        if(mark[j]) continue;
        mark[j]=true;
        miss-=j;
        out.ranks[81-left]=j-int(j>h);
        if(!--left){out.end=i; break;}
    }
    assert(!left && 0<=miss && miss<83 && !mark[miss]);
    out.ranks[81]=miss-int(miss>h);
    // Independent first-arrival lookup, sorted by physical time.
    std::array<std::pair<int,int>,82> arrivals;
    for(int j=0;j<83;j++) if(j!=h) {
        const auto& t=times[j];
        auto pos=std::lower_bound(t.begin(),t.end(),start);
        int e=pos==t.begin()?-1:pos[-1];
        arrivals[j-(j>h)]={e,j-(j>h)};
    }
    std::sort(arrivals.rbegin(),arrivals.rend());
    assert(arrivals[80].first==out.end && arrivals[81].first<out.end);
    for(int i=0;i<82;i++) assert(out.ranks[i]==arrivals[i].second);
    out.name=intern(names,out.ranks.data(),82);
    ++work;
    steps+=start-out.end;
    return out;
}
long memory(){
    rusage data{};
    assert(!getrusage(RUSAGE_SELF,&data));
    return data.ru_maxrss;
}
}
