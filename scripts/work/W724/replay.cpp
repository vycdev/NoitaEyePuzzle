#include "physical.hpp"
using namespace physical;
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Machine forward(1),reverse(-1);
    auto wires=input(forward);
    auto list=settings();
    long long audited=0;
    for(int id=0;id<int(list.size());id++){
        if(seconds()>deadline) return 2;
        auto& s=list[id];
        const Machine& machine=s.dr==1?forward:reverse;
        auto bank=s.bank();
        Tree tree(machine,s.id,wires);
        tree.back(bank);
        assert(tree.roots()==s.times);
        for(int i=0,j;i<int(s.times.size());i=j){
            for(j=i+1;j<int(s.times.size()) && s.times[j]==s.times[j-1]+1;j++){}
            int l=s.times[i],h=s.times[j-1];
            Proof proof(tree,l,h);
            int empty=0,disjoint=0,within=0,between=0,gap=0,end=1000;
            int a=0,b=0,witness=0;
            for(int r=1;r<=82;r++){
                auto& occ=proof.forced[r];
                U common=fill83;
                bool pair=false,same=false,diff=false;
                for(auto x:occ){
                    common&=x.counts;
                    for(auto y:occ){
                        int delta=first(y.counts)-last(x.counts);
                        if(delta<=0) continue;
                        const auto& u=tree.a[x.v];const auto& v=tree.a[y.v];
                        pair=true;
                        if(u.panels&v.panels) same=true;
                        else diff=true;
                        int latest=max(u.depth,v.depth);
                        gap=max(gap,delta);
                        if(latest<end){
                            end=latest;
                            a=x.v;b=y.v;witness=r;
                        }
                    }
                }
                empty+=!common;disjoint+=pair;within+=same;between+=diff;
            }
            long long old=audited;
            if(witness) for(int v:{a,b}){
                const auto& times=proof.arrival[tree.a[v].parent];
                times.each([&](int t){audited+=tree.audit(v,t,witness,bank);});
            }
            cout<<id<<' '<<l<<' '<<h<<' '<<empty<<' '<<disjoint<<' '<<within<<' '<<between
                <<' '<<gap<<' '<<tree.a[a].panels<<' '<<tree.a[a].depth<<' '<<tree.a[b].panels
                <<' '<<tree.a[b].depth<<' '<<audited-old<<'\n';
        }
    }
    cout<<"cpu "<<seconds()<<" checks "<<audited<<endl;
}
