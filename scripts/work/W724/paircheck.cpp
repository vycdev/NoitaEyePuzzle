#define main propagate_main
#include "propagate.cpp"
#undef main
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Machine fw(1),bw(-1);
    auto wires=input(fw);
    auto list=settings();
    ifstream f("generated/work_W724/pair.log");
    int id,l,h,sweeps,prev=-1,n=0,total=0,calls=0;
    string tag;double elapsed;
    unique_ptr<Tree> tree;
    while(f>>id>>l>>h>>tag>>sweeps>>elapsed){
        if(seconds()>deadline) return 2;
        auto& s=list.at(id);
        const Machine& m=s.dr==1?fw:bw;
        auto bank=s.bank();
        if(id!=prev){
            tree=make_unique<Tree>(m,s.id,wires);
            tree->back(bank);
            assert(tree->roots()==s.times);
            prev=id;
        }
        auto verify=[&](int a,int b,bool group){
            Proof u(*tree,a,b);
            Allowed zero;zero.fill(fill83);
            vector<Allowed> d(83,zero);
            int conflict=0;
            List previous(tree->a.size());
            bool stable=false;
            while(!conflict){
                List context(tree->a.size());
                for(int v=1;v<int(tree->a.size());v++){
                    int p=tree->a[v].parent;
                    if(!p || tree->a[v].kids.empty()) continue;
                    auto& e=tree->a[p];
                    int r=u.arrival[e.parent].forced(m,e.y);
                    context[v]=r?r:-1;
                }
                auto prior=d;
                calls++;
                if(!narrow(*tree,bank,zero,u.arrival,conflict,0,fill83,true,&d,&context)) break;
                // A just-applied row reduction can force the preceding
                // reader without changing another row on this sweep.
                bool same=d==prior && context==previous;
                if(stable && same) break;
                stable=same;
                previous.swap(context);
            }
            for(int t=a;t<=b;t++) if(tag[t-l]==(group?'G':'S')){
                bool alive=false;
                u.arrival[0].each([&](int j){if(j==t) alive=true;});
                assert(conflict || !alive);
                n++;
            }
        };
        if(tag.find('G')!=string::npos) verify(l,h,true);
        for(int t=l;t<=h;t++) if(tag[t-l]=='S') verify(t,t,false);
        total+=h-l+1;
    }
    assert(total==95382);
    cout<<"cpu "<<seconds()<<" rejected "<<n<<" sweeps "<<calls<<endl;
}
