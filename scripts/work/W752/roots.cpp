#include "graphs.hpp"
int four(const Graph& d){
    int fail=0;
    for(int a=0;a<B;a++)for(int b=0;b<a;b++){
        vector<Wide> options;
        for(int i=1;i<B;i++){
            Wide x=d[a*B+i],y=d[b*B+i];
            if(x==physical::fill83 || y==physical::fill83)continue;
            Wide support=0;
            while(y){
                int j=lowbit(y);
                support|=(x>>j)|(x<<(83-j)&physical::fill83);
                y&=y-1;
            }
            for(Wide z:options)fail+=!(z&support);
            options.push_back(support);
        }
    }
    return fail;
}
int main(int argc,char** argv){
    physical::Machine fw(1),bw(-1);
    auto wires=physical::input(fw);
    auto blocks=physical::settings();
    ifstream f("generated/work_W752/priority");
    ifstream old(argc==2?argv[1]:"results/work/W752/pass0.csv");
    string s;
    getline(old,s);
    int id,l,h,last=-1,groups=0,phases=0;
    unique_ptr<physical::Tree> tr;
    map<string,pair<int,int>> total;
    int bad4=0,longer=0,caps=0,walks=0;
    while(f>>id>>l>>h){
        if(cpu()>89.5)break;
        auto& b=blocks[id];
        auto bank=b.bank();
        if(id!=last){
            tr=make_unique<physical::Tree>(b.dr==1?fw:bw,b.id,wires);
            tr->back(bank);assert(tr->roots()==b.times);
            last=id;
        }
        assert(getline(old,s));
        std::replace(s.begin(),s.end(),',',' ');
        istringstream input(s);
        int a,u,v;string tag;
        input>>a>>u>>v>>tag;
        assert(a==id && u==l && v==h);
        audit752::Audit c(82,l,h,90);
        c.physicalTree(*tr,l,h,bank);
        string reason;
        if(!c.stable())reason="joint_pair";
        else{
            int empty=four(c.counts);
            auto z=scan(c.counts,true,false,100000,89.5);
            walks+=z.walks;
            bool failed=rejects(c.counts);
            assert(!empty || z.cap || z.shortest==4);
            assert(z.cap || (z.shortest==4)==bool(empty));
            assert(!z.bad || failed);
            caps+=z.cap;
            bad4+=empty;
            longer+=z.bad-empty;
            bool rejectsAll=!c.possible();
            assert(!failed || rejectsAll);
            if(empty)reason="four";
            else if(z.bad)reason="longer";
            else if(failed)reason=z.cap?"matrix_scan_capped":"matrix_joint";
            else if(rejectsAll)reason="feedback";
            else reason="open";
        }
        assert((tag=="cap")== (reason=="open"));
        total[reason].first++;
        total[reason].second+=h-l+1;
        groups++;
        phases+=h-l+1;
    }
    for(auto& [key,v]:total)
        cout<<key<<" intervals "<<v.first<<" starts "<<v.second<<endl;
    cout<<"total intervals "<<groups<<" starts "<<phases<<" four_failures "<<bad4
        <<" longer_failures "<<longer<<" scans_capped "<<caps<<" walks "<<walks
        <<" cpu "<<cpu()<<endl;
}
