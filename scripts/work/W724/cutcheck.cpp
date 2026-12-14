#define main propagate_main
#include "propagate.cpp"
#undef main
#include <functional>
#include <set>
#include <tuple>
using Case=tuple<int,int,int,int>;
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Machine fw(1),bw(-1);
    auto wires=input(fw);
    auto list=settings();
    ifstream records("generated/work_W724/hitting.log");
    set<Case> expected;
    int id,l,h,cost,bound,terminal,len;
    while(records>>id>>l>>h>>cost>>bound>>terminal>>len){
        vector<U> groups;
        for(int i=0;i<len;i++){
            uint64_t x,y;records>>x>>y;
            groups.push_back((U(y)<<64)|x);
        }
        if(!terminal || bound==3) continue;
        auto bank=list[id].bank();
        for(int r=1;r<=82;r++) if(bank[r]) for(int j=r+1;j<=82;j++) if(bank[j]){
            bool ok=true;
            for(U mask:groups) if(!(mask>>r&1) && !(mask>>j&1)) ok=false;
            if(ok) expected.emplace(id,l,r,j);
        }
    }
    ifstream in("generated/work_W724/split.log");
    int t,x,y,done,cuts,n=0,leaves=0;
    double elapsed;
    while(in>>id>>t>>x>>y>>done>>cuts>>elapsed){
        assert(expected.erase({id,t,x,y})==1);
        if(!done) continue;
        auto& s=list.at(id);
        const Machine& m=s.dr==1?fw:bw;
        auto bank=s.bank();
        Tree tree(m,s.id,wires);
        tree.back(bank);
        assert(tree.roots()==s.times);
        Proof p(tree,t,t);
        U enabled=fill83^(U(1)<<x)^(U(1)<<y);
        int count=0;
        function<void(Times&)> check=[&](Times& times){
            if(seconds()>deadline) exit(2);
            int i,c;in>>i>>c;assert(in);
            if(i){
                count++;
                Times right=times;
                auto& node=times.at(i);
                for(int j=0;j<int(node.bits.size());j++){
                    int k=c-(j+node.lo)*82;
                    U mask=k<0?0:k>=81?fill82:(U(2)<<k)-1;
                    node.bits[j]&=mask;
                    right[i].bits[j]&=~mask;
                }
                check(times);check(right);
            }else{
                Allowed d;d.fill(fill83);
                int conflict=0;
                while(!conflict){
                    auto prev=d;
                    if(!narrow(tree,bank,d,times,conflict,0,enabled) || d==prev) break;
                }
                assert(conflict);
                leaves++;
            }
        };
        check(p.arrival);
        assert(cuts==count);n++;
    }
    assert(expected.empty());
    cout<<"cpu "<<seconds()<<" checks "<<auditCount<<" pairs "<<n<<" leaves "<<leaves<<endl;
}
