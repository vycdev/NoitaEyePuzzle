#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
#define EXCEPTION
using Events=std::vector<std::array<int,3>>;
int witness[83],exceptSize,otherSize=0;
double now(){return double(clock())/CLOCKS_PER_SEC;}
double limit;
struct Cap{};
void checkcap(){if(now()>=limit)throw Cap{};}
#include "edge.hpp"
#include "forward.hpp"

template<class Layout,class Table>
void run(){
    int n,k,count;
    while(std::cin>>n>>k>>count){
        Events ev(count);
        for(auto& e:ev)std::cin>>e[0]>>e[1]>>e[2];
        Layout job(k,ev);
        while(std::cin>>exceptSize && exceptSize){
#ifdef TWO
            otherSize=exceptSize%100;exceptSize/=100;
            assert(exceptSize>1 && otherSize>exceptSize);
#endif
            double budget;char mode;
            std::cin>>mode>>budget;
            std::vector<int> b(n);
            for(auto& c:b)std::cin>>c;
            auto start=now();limit=start+budget;
            Table tab;
            tab.build(b,mode);
            int result;
            try{result=job.solve(tab);}catch(Cap&){result=4;}
            std::cout<<result<<" "<<job.nodes<<" "<<now()-start<<" "<<now();
            if(result==3)for(int j=0;j<k;j++)std::cout<<" "<<witness[j];
            std::cout<<std::endl;
        }
    }
}
int main(int argc,char** argv){
    assert(argc==2);
    std::ios::sync_with_stdio(false);std::cin.tie(nullptr);
    if(std::string(argv[1])=="pair")run<byedge::Graph,byedge::Table>();
    else run<timed::Layout,timed::Table>();
}
