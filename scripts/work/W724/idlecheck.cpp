#include "effective.hpp"
#define main propagate_main
#include "propagate.cpp"
#undef main
#include <functional>
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Effective fw(1),bw(-1);
    auto wires=input(fw.m);
    ifstream input("generated/work_W724/compress.log"),proof("generated/work_W724/idle.log");
    string key,tail; int id=0,proven=0,unknown=0,leaves=0;
    while(input>>key){
        if(key!="shared"){getline(input,tail);continue;}
        if(seconds()>deadline) return 2;
        Setting s;int n;input>>s.dr>>s.step>>s.lo>>s.id>>n;
        s.times.resize(n);
        for(int& v:s.times) input>>v;
        auto& m=s.dr==1?fw:bw;
        auto bank=s.bank();
        PhysicalMasks b;
        allowed(m,bank,b);
        Tree tree(m.m,s.id,wires);
        assert(history(tree,b,true)==s.times);
        int no,length;double elapsed;
        proof>>key>>no>>length>>elapsed;
        assert(proof && key=="block" && no==id && n==length);
        for(int k=0;k<n;){
            if(seconds()>deadline) return 2;
            int a,c,cuts;
            proof>>a>>c>>cuts;
            assert(proof && a<=c);
            for(int t=a;t<=c;t++) assert(s.times.at(k++)==t);
            if(cuts<0){unknown+=c-a+1;continue;}
            Proof reach(tree,a,c);
            function<void(Times&)> check=[&](Times& times){
                int i,t;proof>>i>>t;assert(proof);
                if(i){
                    Times right=times;
                    auto& node=times.at(i);
                    for(int j=0;j<int(node.bits.size());j++){
                        int k=t-(j+node.lo)*82;
                        U mask=k<0?0:k>=81?fill82:(U(2)<<k)-1;
                        node.bits[j]&=mask;
                        right[i].bits[j]&=~mask;
                    }
                    check(times);check(right);
                }else{
                    Allowed d;d.fill((U(1)<<80)-1);
                    int fail=0;
                    while(!fail){
                        auto prev=d;
                        if(!narrow(tree,bank,d,times,fail,3,fill83,true) || d==prev) break;
                    }
                    assert(fail);
                    leaves++;
                }
            };
            check(reach.arrival);
            proven+=c-a+1;
        }
        id++;
    }
    cout<<"cpu "<<seconds()<<" blocks "<<id<<" proven "<<proven<<" unknown "<<unknown<<" leaves "<<leaves<<endl;
}
