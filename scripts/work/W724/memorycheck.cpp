#include "domain.hpp"
#define main memory_main
#include "memory.cpp"
#undef main
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    physical::Machine fw(1),bw(-1);
    auto wires=physical::input(fw);
    auto settings=physical::settings();
    ifstream input("generated/work_W724/memory.log");
    string key,tail;
    unique_ptr<physical::Tree> tree;
    int i=-1,id,l,h,n=0;
    while(input>>key){
        if(key!="run"){getline(input,tail);continue;}
        if(physical::seconds()>deadline) return 2;
        input>>id>>l>>h;
        if(i!=id){
            auto& s=settings.at(id);
            auto& m=s.dr==1?fw:bw;
            tree=make_unique<physical::Tree>(m,s.id,wires);
            tree->back(s.bank());
            assert(tree->roots()==s.times);
            i=id;
        }
        physical::Proof proof(*tree,l,h);
        Wire r(tree->a.size());
        vector<Wide> counts(tree->a.size());
        for(int j=1;j<=82;j++) for(auto e:proof.forced[j]){
            r[e.v]=j;counts[e.v]=e.counts;
        }
        for(int k=1;k<=4;k++){
            map<Wire,Wide> grouped;
            for(int j=1;j<int(r.size());j++) if(r[j]){
                int v=j;
                Wire suffix;
                while(v && r[v] && int(suffix.size())<k){
                    suffix.push_back(r[v]);
                    v=tree->a[v].parent;
                }
                if(v && int(suffix.size())<k) continue;
                auto [it,newWord]=grouped.emplace(suffix,counts[j]);
                if(!newWord) it->second&=counts[j];
            }
            int expected;input>>expected;
            for(auto& e:grouped) expected-=!e.second;
            assert(!expected);
        }
        n++;
    }
    assert(n==2327);
    cout<<"cpu "<<cpu()<<" runs "<<n<<endl;
}
