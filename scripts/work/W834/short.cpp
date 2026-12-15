// Exhaust normalized words. Keep two independent constructions of their
// surviving pair masks. Check every negative tree on direct row lists.
#include <iostream>
#include <tuple>
static int remaining834;
#define QUICK
#include "graph834.hpp"
using namespace std;
struct Visit {
    int t;U z; U choices[30]{};
};
struct Group {
    int g,h;
    vector<Visit> data;
};
struct Trial {
    int m,n,l;
    vector<Group> a,b;
    vector<Edge> first,second;
    Graph search;
    vector<int> phases;
    vector<int> multi,check;
    int legal=0,done=0,arms=0,wordsteps=0;
    long long nodes=0,verified=0;
    double end;
    bool yes=false;
    void read(vector<Group>& groups,vector<Edge>& edges,vector<int>& active){
        int count;cin>>count;
        groups.resize(count);
        int i=0;
        for(auto& line:groups){
            int k;cin>>line.g>>line.h>>k;
            line.data.resize(k);
            edges.push_back({line.g,n+line.h,0});
            for(auto& e:line.data){
                cin>>e.t>>e.z;
                assert(e.z&&e.t>=0&&e.t<l);
                for(int d=0;d<m;d++)for(int x=0;x<m;x++)
                    if(e.z&(1u<<((d+x)%m)))e.choices[d]|=1u<<x;
            }
            if(k>1)active.push_back(i);
            i++;
        }
    }
    U inverse(int index)const{
        U v=(1u<<m)-1;
        for(auto& e:a[index].data){
            int x=phases[e.t];
            v&=(e.z>>x)|(e.z<<(m-x));
        }
        return v;
    }
    U direct(int index)const{
        U v=(1u<<m)-1;
        for(auto& e:b[index].data)v&=e.choices[phases[e.t]];
        return v;
    }
    void test(){
        bool ok=true,ok2=true;
        for(int i:multi)if(!inverse(i)){ok=false;break;}
        for(int i:check)if(!direct(i)){ok2=false;break;}
        assert(ok==ok2);
        if(!ok)return;
        legal++;
        for(int i=0;i<int(a.size());i++) {
            U r=inverse(i);
            first[i].mask=r;
            int j=int(a.size())-1-i;
            second[j].mask=direct(j);
            assert(first[i].u==second[j].u&&first[i].v==second[j].v&&r&&r==second[j].mask);
        }
        int root=search.configure(first);
        Domains seed;seed.fill(search.full);seed[root]=1;
        search.budget.end=end;
        bool found=search.branch(seed,root);
        nodes+=search.budget.nodes;
        if(found){
            for(auto e:second)assert(e.mask&(1u<<((low(search.answer[e.u])+m-low(search.answer[e.v]))%m)));
            yes=true;
            return;
        }
        auto& y=search.checker;
        y.budget={};y.budget.end=end;
        y.prepare(m,2*n,second,search.proof);
        y.read(seed,root);
        assert(y.cursor==search.proof.size()&&search.budget.nodes==y.budget.nodes);
        arms+=y.budget.nodes>1;verified+=y.budget.nodes;done++;
    }
    void visit(int i){
        if(i==l){test();return;}
        if(!remaining834||now()>=end)throw Cap{};
        remaining834--;wordsteps++;
        for(int x=0;x<m;x++){
            phases[i]=x;
            visit(i+1);
            if(yes)return;
        }
    }
    void run(double seconds){
        phases.resize(l);
        read(a,first,multi);
        read(b,second,check);
        double start=now();end=start+seconds;
        search.init(m,n*2,first);search.order=1;
        int original=remaining834;
        int status=-1;
        try{
            visit(1);
            if(now()<=end)status=yes;
        }catch(Cap&){}
        cout<<status<<" "<<legal<<" "<<done<<" "<<arms<<" "<<nodes<<" "<<verified<<" "
            <<wordsteps<<" "<<original-remaining834<<" "<<now()-start;
        if(status==1){
            for(int x:phases)cout<<" "<<x;
            for(int j=0;j<2*n;j++)cout<<" "<<low(search.answer[j]);
        }
        cout<<endl;
    }
};

#ifndef W834_CATALOGUE
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int m,n,l;
    double seconds;
    while(cin>>m>>n>>l>>seconds>>remaining834){
        assert(m>=2&&m<=30&&n>=1&&2*n<=N&&l>=2&&l<=5);
        Trial run{};run.m=m;run.n=n;run.l=l;run.run(seconds);
    }
}
#endif
