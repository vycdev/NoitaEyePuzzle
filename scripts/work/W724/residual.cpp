#include "physical.hpp"
using namespace physical;
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Machine fw(1),bw(-1);
    auto wires=input(fw);
    auto list=settings();
    long long audited=0;
    ifstream f("generated/work_W724/replay.log");
    string line;
    int n=0,id;
    while(f>>id){
        int l,h,empty,pairs;
        f>>l>>h>>empty>>pairs;
        getline(f,line);
        if(pairs) continue;
        auto& s=list.at(id);
        const Machine& m=s.dr==1?fw:bw;
        auto bank=s.bank();
        Tree tree(m,s.id,wires);
        tree.back(bank);
        assert(tree.roots()==s.times);
        for(int t=l;t<=h;t++){
            if(seconds()>deadline) return 2;
            Proof p(tree,t,t);
            array<U,83> domain;
            domain.fill(fill83);
            int kind=0,rBad=0,a=0,b=0;
            auto check=[&](int i){
                auto& e=tree.a[i];
                auto& arrival=p.arrival[e.parent];
                arrival.each([&](int u){audited+=tree.audit(i,u,m.warm[u][e.y],bank);});
            };
            for(int r=1;r<=82;r++){
                auto& occ=p.forced[r];
                for(auto x:occ){
                    domain[r]&=x.counts;
                    for(auto y:occ) if(!(x.counts&y.counts)){
                        int type=last(x.counts)<first(y.counts)?4:3;
                        if(type>kind){kind=type;a=x.v;b=y.v;rBad=r;}
                    }
                }
                if(!domain[r] && kind<2){kind=2;rBad=r;}
            }
            if(kind>=3){check(a);check(b);}
            else if(kind==2){for(auto x:p.forced[rBad]) check(x.v);}
            else{
                for(int v=1;v<int(tree.a.size());v++){
                    auto& e=tree.a[v];
                    if(e.kids.empty()) continue;
                    bool feasible=false;
                    auto& at=p.arrival[e.parent];
                    at.each([&](int u){
                        if(feasible) return;
                        int r=m.warm[u][e.y];
                        int j=u/82,off=u%82;
                        U d=(e.future[j]>>off)|(e.future[(j+1)%turns]<<(82-off));
                        feasible=bool(d&domain[r]);
                    });
                    if(!feasible){
                        kind=1;check(v);
                        Deck used{};
                        at.each([&](int u){used[m.warm[u][e.y]]=1;});
                        for(int r=1;r<=82;r++) if(used[r]) for(auto x:p.forced[r]) check(x.v);
                        break;
                    }
                }
            }
            cout<<id<<' '<<t<<' '<<kind<<' '<<tree.a[a].panels<<' '<<tree.a[a].depth
                <<' '<<tree.a[b].panels<<' '<<tree.a[b].depth<<'\n';
            n++;
        }
    }
    assert(n==384);
    cout<<"cpu "<<seconds()<<" checks "<<audited<<endl;
}
