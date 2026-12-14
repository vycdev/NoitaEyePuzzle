#define main dual_app
#include "dual.cpp"
#undef main
#include <fstream>
#include <memory>

template<class T> bool dfs(T *steps,int depth,Node v,int &used){
    if(depth==49)return true;
    vector<Node> next;
    steps[depth].expand(v,next,LIMIT-used);
    if((used+=int(next.size()))>LIMIT)return false;
    for(auto &child:next) {
        if(dfs(steps,depth+1,child,used))return true;
        if(used>LIMIT)return false;
    }
    return false;
}
template<class T> void positive(Case &c, int anchor, int x[50][9]){
    auto steps=make_unique<T[]>(49);
    int edges=0;
    for(int t=0;t<49;t++){
        steps[t].prepare(c,t,4);
        auto state=[&](int i){
            int p[9];
            for(int j=0;j<9;j++)p[j]=(x[i][j]+c.A-x[i][anchor])%c.A;
            return Node{i<=4?rankbit(p[0]):join3(p[0],p[1],p[2]),rankbit(p[3]),rankbit(p[4]),rankbit(p[5]),
                        join3(p[6],p[7],p[8])};
        };
        vector<Node> out;
        steps[t].expand(state(t),out,LIMIT-edges);
        assert(find(out.begin(),out.end(),state(t+1))!=out.end());
        edges+=int(out.size());
        assert(edges<=LIMIT);
    }
    int used=0;
    Set a=rankbit(c.A)-1;
    auto ok=dfs(steps.get(),0,Node{a,a,a,a,0},used);
    assert(ok || used>LIMIT);
    cout<<c.id<<' '<<anchor<<" planted edges "<<edges<<" free "<<(ok?"+":"?")<<" edges "<<min(used,LIMIT)<<endl;
}
int main(int argc,char **argv){
    assert(argc==2);
    ifstream f(argv[1]);
    Case c; int id,x[50][9];
    while(c.read()){
        f>>id; assert(id==c.id);
        for(auto &row:x)for(int &v:row)f>>v;
        assert(f);
        positive<Relative>(c,6,x);
        positive<Absolute>(c,8,x);
    }
}
