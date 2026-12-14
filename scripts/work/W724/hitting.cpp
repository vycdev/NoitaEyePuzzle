#include "domain.hpp"
#define main groups_main
#include "groups.cpp"
#undef main
// Find a hitting set of minimum size at most two.
Wide exemptions(const vector<Wide>& groups){
    Wide common=~Wide(0);
    for(auto g:groups) common&=g;
    if(common) return common&-common;
    for(Wide w=groups[0];w;w&=w-1){
        Wide a=w&-w,rest=~Wide(0);
        for(auto g:groups) if(!(g&a)) rest&=g;
        if(rest) return a|(rest&-rest);
    }
    return 0;
}
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    auto list=loadBlocks();
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    ifstream input("generated/work_W724/groups.log");
    int id,l,h,n,attempts,last=-1,spent=0;
    unique_ptr<Problem> q;
    while(input>>id>>l>>h>>attempts>>n){
        auto &b=list.at(id);
        if(cpu()>deadline) return 2;
        if(id!=last && n<3){
            auto& o=b.dr==1?fw:bw;
            auto bank=(b.dr==1?pos:neg).membership(b.lo,37,b.step);
            auto packet=requests(rec,b.id,rec.lines);
            q=make_unique<Problem>(o,packet,bank);
            last=id;
        }
        vector<Wide> root;
        for(int i=0;i<n;i++){
            Word low,hi;input>>low>>hi;
            root.push_back((Wide(hi)<<64)|low);
        }
        Wide active=0;
        for(int i=0;i<37;i++) active|=Wide(1)<<(1+(b.lo-1+i*b.step)%82);
        spent=attempts;
        function<void(int,int,vector<Wide>)> prove=[&](int a,int c,vector<Wide> groups){
            if(cpu()>deadline) exit(2);
            int before=spent;
            if(exemptions(groups)){
                Packing p(*q,a,c);
                while(Wide omit=exemptions(groups)){
                    Wide used=p.conflict(active^omit);
                    if(!used) break;
                    for(Wide left=used;left;left&=left-1){
                        Wide bit=left&-left;
                        if((used&bit) && bit!=used){
                            Wide x=p.conflict(used^bit);
                            if(x) used=x;
                        }
                    }
                    assert(p.conflict(used));
                    groups.push_back(used);
                }
                spent+=p.attempts;
            }
            assert(spent<200000);
            Wide pass=exemptions(groups);
            int bound=pass?bitcount(pass):3;
            bool terminal=!pass || a==c;
            cout<<id<<' '<<a<<' '<<c<<' '<<spent-before<<' '<<bound<<' '<<terminal<<' '<<groups.size();
            for(auto x:groups) cout<<' '<<Word(x)<<' '<<Word(x>>64);
            cout<<endl;
            if(!terminal){
                int mid=(a+c)/2;
                prove(a,mid,groups);
                prove(mid+1,c,groups);
            }
        };
        prove(l,h,root);
    }
    cout<<"cpu "<<cpu()<<endl;
}
