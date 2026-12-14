#define main propagate_main
#include "propagate.cpp"
#undef main
#include <functional>
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Machine fw(1),bw(-1);
    auto wires=input(fw);
    ifstream input("generated/work_W724/independent.log"),proof("generated/work_W724/panel.log");
    int dr,step,lo,id,len,n=0,joined=0,sweeps=0,leaves=0,unknown=0;
    for(;input>>dr>>step>>lo>>id>>len;n++){
        if(seconds()>deadline) return 2;
        List phases(len);
        for(int& v:phases) input>>v;
        auto& m=dr==1?fw:bw;
        auto bank=Setting{dr,step,lo,id,{}}.bank();
        vector<Tree> panels;
        Cycle common(turns,fill82);
        for(auto& line:wires){
            panels.emplace_back(m,id,Rows{line});
            auto& t=panels.back();
            t.back(bank);
            for(int j=0;j<turns;j++) common[j]&=t.a[0].future[j];
        }
        List roots;
        for(int j=0;j<turns;j++) for(U x=common[j];x;x&=x-1)
            roots.push_back(j*82+first(x));
        assert(roots==phases);
        int no,length;double elapsed;string key;
        proof>>key>>no>>length>>elapsed;
        assert(proof && key=="block" && no==n && len==length);
        for(int k=0;k<len;){
            if(seconds()>deadline) return 2;
            int a,b,p,attempts,spent;
            proof>>a>>b>>p>>attempts>>spent;
            assert(proof && a<=b);
            for(int t=a;t<=b;t++) assert(phases.at(k++)==t);
            if(p<0){unknown+=b-a+1;continue;}
            auto& tree=panels[p];
            Proof reach(tree,a,b);
            bool conflict=false;
            for(int r=1;r<=82;r++){
                U choices=fill83;
                for(auto& x:reach.forced[r]) choices&=x.counts;
                if(!choices) conflict=true;
            }
            if(conflict && !spent){
                int v,h;proof>>v>>h;assert(!v && !h);
                joined+=b-a+1;
                continue;
            }
            function<void(Times&)> check=[&](Times& times){
                int i,c;proof>>i>>c;assert(proof);
                if(i){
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
                    int fail=0;
                    while(!fail){
                        sweeps++;
                        auto prev=d;
                        if(!narrow(tree,bank,d,times,fail,0,fill83,true) || d==prev) break;
                    }
                    assert(fail);
                    leaves++;
                }
            };
            check(reach.arrival);
        }
        if(n%20==0) cout<<n<<' '<<joined<<' '<<leaves<<' '<<sweeps<<' '<<unknown<<' '<<seconds()<<endl;
    }
    assert(n==1192);
    cout<<"cpu "<<seconds()<<" checks "<<auditCount<<" simple "<<joined<<" leaves "<<leaves<<" sweeps "<<sweeps<<" unknown "<<unknown<<endl;
}
