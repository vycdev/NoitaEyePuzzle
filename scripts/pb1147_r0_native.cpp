// Finite known-bank puzzle search. All observations constrain the same paid
// dials across bodies. Forward propagation never assumes omitted source text.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <vector>
using Bits=__uint128_t;
using Clock=std::chrono::steady_clock;
struct CellRow {std::vector<int> z;};
int n,A,P,opening,mode,nb;
std::vector<int>B,inv;
std::vector<CellRow>rows;
Clock::time_point deadline;
uint64_t nodes=0;
bool timed=false;
std::vector<int> solution;
Bits masks[83];
int pop(Bits x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
int first(Bits x){return (uint64_t)x?__builtin_ctzll((uint64_t)x):64+__builtin_ctzll((uint64_t)(x>>64));}
int phase(int x,int y){return (mode==1?(x+2*y):(x^y))%P;}
int dfs(std::vector<Bits> dom){
    ++nodes;
    if((nodes&255)==0 && Clock::now()>=deadline){timed=true;return -1;}
    std::vector<int> hits(P,0);
    bool changed=true;
    while(changed){
        changed=false;std::fill(hits.begin(),hits.end(),0);
        for(auto &row:rows){
            int x=0,y=0;
            for(int t=opening;t<(int)row.z.size();++t){
                int p=t<opening+2?0:phase(x,y);
                Bits next=dom[p]&masks[row.z[t]];
                if(!next)return 0;
                if(next!=dom[p]){dom[p]=next;changed=true;}
                if(pop(next)>1){hits[p]++;break;}
                int k=first(next),a=inv[(row.z[t]-k+n)%n];
                if(a<0)return 0;
                y=x;x=a;
            }
        }
    }
    int choice=-1,best=999999;
    for(int p=0;p<P;++p)if(hits[p]){
        int score=100*pop(dom[p])-hits[p];
        if(score<best){best=score;choice=p;}
    }
    if(choice<0){solution.resize(P);for(int p=0;p<P;++p)solution[p]=first(dom[p]);return 1;}
    Bits choices=dom[choice];
    while(choices){
        int k=first(choices);choices&=~(Bits(1)<<k);
        auto child=dom;child[choice]=Bits(1)<<k;
        int r=dfs(std::move(child));if(r!=0)return r;
    }
    return 0;
}
int main(){
    double seconds;
    if(!(std::cin>>n>>A>>P>>opening>>mode>>nb>>seconds))return 2;
    B.resize(A);inv.assign(n,-1);for(int a=0;a<A;++a){std::cin>>B[a];inv[B[a]]=a;}
    for(int z=0;z<n;++z){masks[z]=0;for(int a=0;a<A;++a)masks[z]|=Bits(1)<<((z-B[a]+n)%n);}
    Bits all=(Bits(1)<<n)-1;std::vector<Bits>dom(P,all);
    rows.resize(nb);
    for(int b=0;b<nb;++b){int l;std::cin>>l;rows[b].z.resize(l);for(int t=0;t<l;++t){std::cin>>rows[b].z[t];if(t<opening)dom[t%P]&=masks[rows[b].z[t]];}}
    for(auto x:dom)if(!x){std::cout<<"UNSAT 0\n";return 0;}
    deadline=Clock::now()+std::chrono::duration_cast<Clock::duration>(std::chrono::duration<double>(seconds));
    int r=dfs(dom);
    std::cout<<(r>0?"SAT":r==0?"UNSAT":"WALL")<<" "<<nodes<<"\n";
    if(r>0){for(int x:solution)std::cout<<x<<" ";std::cout<<"\n";}
}
