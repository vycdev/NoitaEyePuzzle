#include "core.hpp"
int main(){
    ios::sync_with_stdio(false);
    string file,tag;
    int count,n;
    double cpu_a=0,cpu_b=0;
    while(cin>>file>>count){
        auto text=readtext(file);
        vector<int> starts(count);
        for(auto &i:starts)cin>>i;
        Library lib(text,starts,64);
        cin>>n;
        map<I,vector<I>> jump_by_start;
        while(n--){
            Model m{};m.n=83;
            cin>>tag>>m.seed>>m.extra;
            for(auto &x:m.deck){int j;cin>>j;x=j;}
            array<Text,2> wire{Text(64),Text(64)};
            for(auto &w:wire)for(auto &x:w){int j;cin>>j;x=j;}
            assert(cin);
            auto &states=jump_by_start[m.seed];
            if(states.empty())states=jump_table(m.seed,83,64);
            Budget a,b;
            Times t;
            auto z=test(lib,m,wire,24,20,a,b,states,t);
            int best[2]={},num[2]={};
            for(int j:{0,1}){
                set<int> offsets;
                for(auto &x:z.hits[j])offsets.insert(x.off);
                num[j]=offsets.size();
                best[j]=z.log[j].tally.last;
                if(!num[j])continue;
                t.start=clock();
                Forward f{m,lib,wire[j],a};
                auto direct=[](int,const Forward &){};
                f.dfs(m.deck,m.seed,0,0,64,direct);
                t.add(t.a);
                Backward g{m,lib,wire[j],b,states};
                auto reverse=[](int,int,const Backward &){};
                g.dfs(Inverse(m.deck),0,lib.first.size(),0,64,0,reverse);
                t.add(t.b);
                assert(f.log==g.log);
                best[j]=f.log.tally.last;
            }
            size_t p=z.pairs.size(),q=0,r=0;
            if(p)q=test(lib,m,wire,40,40,a,b,states,t).pairs.size();
            if(q)r=test(lib,m,wire,64,64,a,b,states,t).pairs.size();
            assert(a.visits==b.visits);
            cout<<tag<<" "<<num[0]<<" "<<num[1]<<" "<<best[0]<<" "<<best[1]<<" "
                <<p<<" "<<q<<" "<<r<<" "<<a.visits<<" "<<a.joins<<"\n";
            cpu_a+=t.a;cpu_b+=t.b;
            if(n%120==0) {
                cerr<<tag<<" "<<cpu_a<<" "<<cpu_b<<endl;
                cout.flush();
                if(max(cpu_a,cpu_b)>589)return 1;
            }
        }
    }
}
