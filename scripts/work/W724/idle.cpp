#include "compress.hpp"
#define main split_main
#include "split.cpp"
#undef main
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    Active pos(rec,1),neg(rec,-1);
    Orbit fw(pos.tape,reducedTicks,82),bw(neg.tape,reducedTicks,82);
    ifstream in("generated/work_W724/compress.log");
    string key,line;
    int dr,step,lo,id,n,i=0;
    while(in>>key){
        if(key!="shared"){getline(in,line);continue;}
        in>>dr>>step>>lo>>id>>n;
        Wire w(n);
        for(int& v:w) in>>v;
        auto& a=dr==1?pos:neg;
        auto& o=dr==1?fw:bw;
        auto bank=a.bank(lo,step);
        Problem q(o,requests(rec,id,rec.lines),bank);
        checkStarts(q,w);
        cout<<"block "<<i++<<' '<<n<<' '<<cpu()<<'\n';
        function<void(int,int)> test=[&](int l,int h){
            if(cpu()>deadline) exit(2);
            Bound s(q,l,h,3);
            if(!s.prune()){
                cout<<l<<' '<<h<<" 0 0 0\n";
                return;
            }
            if(l!=h){
                int mid=(l+h)/2;
                test(l,mid);test(mid+1,h);return;
            }
            Cuts splits{64,deadline,{}};
            bool reject=splits.reject(s);
            cout<<l<<' '<<h<<' '<<(reject?64-splits.left:-1);
            if(reject) for(auto [v,t]:splits.proof) cout<<' '<<v<<' '<<t;
            cout<<'\n';
        };
        for(auto [l,h]:clusters(w)) test(l,h);
    }
    cout<<"cpu "<<cpu()<<endl;
}
