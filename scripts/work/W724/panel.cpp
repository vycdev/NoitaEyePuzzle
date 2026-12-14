#include "domain.hpp"
#define main split_main
#include "split.cpp"
#undef main
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    ifstream input("generated/work_W724/independent.log");
    int dr,step,lo,id,len,n=0;
    for(;input>>dr>>step>>lo>>id>>len;n++){
        if(cpu()>deadline) return 2;
        Wire phases(len);
        for(int& v:phases) input>>v;
        auto& o=dr==1?fw:bw;
        auto bank=(dr==1?pos:neg).membership(lo,37,step);
        auto pkt=requests(rec,id,rec.lines);
        vector<unique_ptr<Problem>> q(9);
        for(int m=0;m<9;m++){
            Packet part;
            part[0]=pkt[m];
            q[m]=make_unique<Problem>(o,part,bank);
        }
        cout<<"block "<<n<<' '<<len<<' '<<cpu()<<'\n';
        function<void(int,int)> prove=[&](int a,int b){
            if(cpu()>deadline) exit(2);
            int attempts=0;
            for(int m:{4,2,7,5,3,6,8,1,0}){
                Bound s(*q[m],a,b);
                attempts++;
                if(!s.prune()){
                    cout<<a<<' '<<b<<' '<<m<<' '<<attempts<<" 0 0 0\n";
                    return;
                }
            }
            if(a<b){
                int mid=(a+b)/2;
                prove(a,mid);prove(mid+1,b);
                return;
            }
            int spent=0;
            for(int m:{4,2,7,5,3,6,8,1,0}){
                Bound s(*q[m],a,b);
                Cuts cuts{64,deadline,{}};
                bool failed=cuts.reject(s);
                spent+=64-cuts.left;
                if(failed){
                    cout<<a<<' '<<b<<' '<<m<<' '<<attempts<<' '<<spent;
                    for(auto [v,t]:cuts.proof) cout<<' '<<v<<' '<<t;
                    cout<<'\n';
                    return;
                }
            }
            cout<<a<<' '<<b<<" -1 "<<attempts<<' '<<spent<<'\n';
        };
        for(auto [a,b]:clusters(phases)) prove(a,b);
        if(n%100==0) cerr<<"blocks "<<n<<' '<<cpu()<<endl;
    }
    assert(n==1192);
    cout<<"cpu "<<cpu()<<endl;
}
