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
using Events=std::vector<std::array<int,3>>;
int witness[83];
double now(){return double(clock())/CLOCKS_PER_SEC;}
double limit;
struct Cap{};
void checkcap(){if(now()>=limit)throw Cap{};}
#include "edge.hpp"
#include "forward.hpp"

template<class Layout,class Table>
void run(){
    int n,k,packets,books;
    char mode;
    while(std::cin>>n>>k>>packets>>books>>mode>>limit){
        double start=now();
        std::vector<Layout> jobs;
        jobs.reserve(packets);
        for(int p=0;p<packets;p++){
            int length;std::cin>>length;
            Events ev(length);
            for(auto& e:ev)std::cin>>e[0]>>e[1]>>e[2];
            jobs.emplace_back(k,ev);
        }
        Table tab;
        int done=0;
        for(int j=0;j<books;j++){
            std::vector<int> b(n);
            for(auto& c:b)std::cin>>c;
            if(now()>limit)continue;
            tab.build(b,mode);
            std::string states;
            for(int p=0;p<packets;p++){
                int outcome;
                try{outcome=jobs[p].solve(tab);}catch(Cap&){break;}
                if(outcome==3){
                    std::cout<<"Y "<<j<<' '<<p;
                    for(int i=0;i<k;i++)std::cout<<' '<<witness[i];
                    std::cout<<'\n';
                }
                states.push_back(char('0'+outcome));
            }
            if(int(states.size())!=packets)continue;
            std::cout<<"C "<<j<<' '<<states<<"\n";
            ++done;
        }
        std::cout<<"end "<<done<<' '<<now()-start<<' '<<now()<<std::endl;
    }
}
int main(int argc,char** argv){
    assert(argc==2);
    std::ios::sync_with_stdio(false);std::cin.tie(nullptr);
    if(std::string(argv[1])=="pair")run<byedge::Graph,byedge::Table>();
    else run<timed::Layout,timed::Table>();
}
