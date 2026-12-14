#define main propagate_main
#include "propagate.cpp"
#undef main
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Machine fw(1),bw(-1);
    auto wires=input(fw);
    auto list=settings();
    ifstream f("generated/work_W724/hitting.log");
    int id,l,h,cost,bound,terminal,len,last=-1,from=0,isolated=0,sweeps=0;
    unique_ptr<Tree> tree;
    for(int count=0;f>>id>>l>>h>>cost>>bound>>terminal>>len;count++){
        if(seconds()>deadline) return 2;
        auto& s=list.at(id);
        const Machine& m=s.dr==1?fw:bw;
        auto bank=s.bank();
        if(id!=last){
            if(last>=0) assert(from==int(list[last].times.size()));
            assert(id==last+1);
            from=0;
            tree=make_unique<Tree>(m,s.id,wires);
            tree->back(bank);
            assert(tree->roots()==s.times);
            last=id;
        }
        if(terminal) for(int j=l;j<=h;j++) assert(s.times.at(from++)==j);
        vector<U> groups;
        U bankMask=0;
        for(int r=1;r<=82;r++) if(bank[r]) bankMask|=U(1)<<r;
        Proof p(*tree,l,h);
        for(int i=0;i<len;i++){
            uint64_t low,hi;f>>low>>hi;
            U mask=low|(U(hi)<<64);
            assert(mask && !(mask&~bankMask));
            groups.push_back(mask);
            Allowed d;d.fill(fill83);
            bool fail=false;
            for(U w=mask;w;w&=w-1){
                int r=first(w);
                for(auto& x:p.forced[r]) d[r]&=x.counts;
                if(!d[r]) fail=true;
            }
            if(fail){isolated++;continue;}
            Times times=p.arrival;
            int conflict=0;
            while(!conflict){
                sweeps++;
                auto prev=d;
                if(!narrow(*tree,bank,d,times,conflict,0,mask) || d==prev) break;
            }
            assert(conflict);
        }
        int lower=3;
        for(int r=1;r<=82;r++) if(bank[r]) for(int j=r;j<=82;j++) if(bank[j]){
            bool ok=true;
            U candidate=(U(1)<<r)|(U(1)<<j);
            for(auto g:groups) if(!(candidate&g)){ok=false;break;}
            if(ok) lower=min(lower,r==j?1:2);
        }
        assert(lower==bound);
        if(count%100==0) cout<<count<<' '<<id<<' '<<sweeps<<' '<<seconds()<<endl;
    }
    assert(last==197 && from==int(list[last].times.size()));
    cout<<"cpu "<<seconds()<<" checks "<<auditCount<<" simple "<<isolated<<" sweeps "<<sweeps<<endl;
}
